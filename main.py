from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uuid
import time
import os

PORT = 8000
HEARTBEAT_TTL = 8.0

TURN_SECONDS = 60
PASS_PENALTY = 5

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


# -----------------------
# Stan gry w RAM
# -----------------------
STATE = {
    "slots": {
        "QR1": {"token": None, "name": None, "last_seen": 0.0},  # user1
        "QR2": {"token": None, "name": None, "last_seen": 0.0},  # user2
    },

    "phase": "WAITING",          # WAITING / PLAY
    "turn": "QR1",               # QR1 starts always
    "turn_time_left": TURN_SECONDS,
    "turn_running": True,
    "pending_answer": False,     # czy host ma zaakceptować/odrzucić
    "pending_by": None,          # "QR1"/"QR2"
    "last_tick": time.time(),

    "slide_index": 0,
    "logs": []
}


# -----------------------
# Helpers
# -----------------------
def now() -> float:
    return time.time()


def add_log(msg: str):
    STATE["logs"].insert(0, {"ts": time.strftime("%H:%M:%S"), "msg": msg})
    if len(STATE["logs"]) > 250:
        STATE["logs"].pop()


def slot_active(which: str) -> bool:
    s = STATE["slots"][which]
    return bool(s["token"]) and (now() - s["last_seen"] <= HEARTBEAT_TTL)


def free_expired_slots():
    for which in ("QR1", "QR2"):
        if STATE["slots"][which]["token"] and not slot_active(which):
            add_log(f"{which} disconnected (heartbeat timeout)")
            STATE["slots"][which] = {"token": None, "name": None, "last_seen": 0.0}


def slides_list():
    folder = os.path.join("static", "slides")
    if not os.path.isdir(folder):
        return []
    files = [f for f in os.listdir(folder) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif"))]
    files.sort()
    return files


def current_slide_url():
    files = slides_list()
    if not files:
        return None, 0
    idx = max(0, min(STATE["slide_index"], len(files) - 1))
    return f"/static/slides/{files[idx]}", len(files)


def advance_slide():
    files = slides_list()
    if not files:
        return
    STATE["slide_index"] += 1
    if STATE["slide_index"] >= len(files):
        # zapętlenie (jeśli nie chcesz, zmień na len(files)-1)
        STATE["slide_index"] = 0


def start_turn(which: str):
    STATE["turn"] = which
    STATE["turn_time_left"] = TURN_SECONDS
    STATE["turn_running"] = True
    STATE["pending_answer"] = False
    STATE["pending_by"] = None
    STATE["last_tick"] = now()
    add_log(f"TURN -> {which} ({STATE['slots'][which]['name']})")


def ensure_phase_and_tick():
    """
    - zwalnia wygasłe sloty
    - ustala fazę WAITING/PLAY
    - aktualizuje odliczanie czasu (server-side)
    - obsługuje timeout (0s)
    """
    free_expired_slots()

    both = slot_active("QR1") and slot_active("QR2")
    if not both:
        STATE["phase"] = "WAITING"
        # reset minimalny
        STATE["pending_answer"] = False
        STATE["pending_by"] = None
        STATE["turn_running"] = True
        STATE["turn"] = "QR1"
        STATE["turn_time_left"] = TURN_SECONDS
        STATE["last_tick"] = now()
        return

    # mamy dwóch graczy -> PLAY
    if STATE["phase"] != "PLAY":
        STATE["phase"] = "PLAY"
        STATE["slide_index"] = 0
        start_turn("QR1")  # zawsze startuje user1

    # tick timera
    t = now()
    dt = t - STATE["last_tick"]
    STATE["last_tick"] = t

    if STATE["phase"] == "PLAY" and STATE["turn_running"] and not STATE["pending_answer"]:
        STATE["turn_time_left"] -= dt
        if STATE["turn_time_left"] <= 0:
            # timeout: następny slajd + tura na drugiego
            STATE["turn_time_left"] = 0
            add_log(f"TIMEOUT on {STATE['turn']}")
            advance_slide()
            next_turn = "QR2" if STATE["turn"] == "QR1" else "QR1"
            start_turn(next_turn)


def auth_slot_from_cookies(request: Request):
    which = request.cookies.get("slot")
    token = request.cookies.get("token")
    name = request.cookies.get("name", "Unknown")

    if which not in ("QR1", "QR2") or not token:
        raise HTTPException(status_code=403, detail="Brak sesji")

    if STATE["slots"][which]["token"] != token:
        raise HTTPException(status_code=403, detail="Sesja wygasła / zastąpiona")

    return which, token, name


# -----------------------
# Views
# -----------------------
@app.get("/host", response_class=HTMLResponse)
def host_view(request: Request):
    ensure_phase_and_tick()
    # linki pokazujemy (to ma być to, co kodujesz w QR plikach)
    host = request.headers.get("host", f"127.0.0.1:{PORT}")
    join1 = f"http://{host}/join/QR1"
    join2 = f"http://{host}/join/QR2"
    return templates.TemplateResponse("host.html", {"request": request, "host": host, "join1": join1, "join2": join2})


@app.get("/join/{which}", response_class=HTMLResponse)
def join_page(request: Request, which: str):
    ensure_phase_and_tick()
    which = which.upper()
    if which not in ("QR1", "QR2"):
        raise HTTPException(404)

    # blokada: jeśli slot aktywny
    if slot_active(which):
        raise HTTPException(status_code=409, detail=f"{which} zajęty")

    return templates.TemplateResponse("join.html", {"request": request, "which": which})


@app.post("/join/{which}")
def do_join(request: Request, which: str, name: str = Form(...)):
    ensure_phase_and_tick()
    which = which.upper()
    if which not in ("QR1", "QR2"):
        raise HTTPException(404)

    if slot_active(which):
        raise HTTPException(status_code=409, detail=f"{which} zajęty")

    token = str(uuid.uuid4())
    STATE["slots"][which] = {"token": token, "name": name.strip()[:40], "last_seen": now()}
    add_log(f"{which} joined: {STATE['slots'][which]['name']}")
    ensure_phase_and_tick()

    resp = RedirectResponse(url=f"/buttons?which={which}", status_code=303)
    resp.set_cookie("slot", which, httponly=True, samesite="lax")
    resp.set_cookie("token", token, httponly=True, samesite="lax")
    resp.set_cookie("name", STATE["slots"][which]["name"], httponly=True, samesite="lax")
    return resp


@app.get("/buttons", response_class=HTMLResponse)
def buttons_page(request: Request, which: str):
    ensure_phase_and_tick()
    which = which.upper()
    slot, token, name = auth_slot_from_cookies(request)
    if which != slot:
        raise HTTPException(403, detail="Zły slot w URL")

    return templates.TemplateResponse("buttons.html", {"request": request, "which": slot, "name": name})


# -----------------------
# APIs
# -----------------------
@app.get("/api/state", response_class=JSONResponse)
def api_state():
    ensure_phase_and_tick()
    slide_url, total = current_slide_url()

    return JSONResponse({
        "phase": STATE["phase"],
        "turn": STATE["turn"],
        "turn_time_left": max(0, int(STATE["turn_time_left"])),  # sekundy
        "pending_answer": STATE["pending_answer"],
        "pending_by": STATE["pending_by"],

        "slots": {
            "QR1": {"active": slot_active("QR1"), "name": STATE["slots"]["QR1"]["name"]},
            "QR2": {"active": slot_active("QR2"), "name": STATE["slots"]["QR2"]["name"]},
        },

        "slide_url": slide_url,
        "slide_index": STATE["slide_index"],
        "slides_total": total,

        "logs": STATE["logs"][:60],
    })


@app.post("/api/heartbeat")
def heartbeat(request: Request):
    ensure_phase_and_tick()
    which, token, name = auth_slot_from_cookies(request)
    STATE["slots"][which]["last_seen"] = now()
    return {"ok": True}


@app.post("/api/action")
def participant_action(request: Request, action: str = Form(...)):
    ensure_phase_and_tick()
    which, token, name = auth_slot_from_cookies(request)

    action = action.upper()
    if STATE["phase"] != "PLAY":
        return {"ok": True, "ignored": True, "reason": "not in PLAY"}

    # tylko gracz w turze może działać
    if which != STATE["turn"]:
        return {"ok": True, "ignored": True, "reason": "not your turn"}

    # jeśli czeka na decyzję hosta, nic nie rób
    if STATE["pending_answer"]:
        return {"ok": True, "ignored": True, "reason": "pending host decision"}

    if action == "PASS":
        # -5s i next slide
        STATE["turn_time_left"] -= PASS_PENALTY
        if STATE["turn_time_left"] < 0:
            STATE["turn_time_left"] = 0
        add_log(f"{which} PASS (-{PASS_PENALTY}s) by {name}")
        advance_slide()
        # timer dalej leci; jeśli spadł do 0, timeout obsłuży tick przy następnym api/state
        return {"ok": True, "pass": True, "time_left": int(max(0, STATE["turn_time_left"]))}

    if action == "ANSWER":
        # zatrzymaj timer, oczekuj decyzji hosta
        STATE["pending_answer"] = True
        STATE["pending_by"] = which
        STATE["turn_running"] = False
        add_log(f"{which} ANSWER by {name} (waiting host)")
        return {"ok": True, "answer": True}

    return JSONResponse({"ok": False, "error": "unknown action"}, status_code=400)


@app.post("/api/host/accept")
def host_accept():
    ensure_phase_and_tick()
    if STATE["phase"] != "PLAY" or not STATE["pending_answer"]:
        return {"ok": True, "ignored": True}

    who = STATE["pending_by"]
    add_log(f"HOST ACCEPT on {who}")
    # accept: next slide + switch turn
    advance_slide()
    next_turn = "QR2" if who == "QR1" else "QR1"
    start_turn(next_turn)
    return {"ok": True}


@app.post("/api/host/reject")
def host_reject():
    ensure_phase_and_tick()
    if STATE["phase"] != "PLAY" or not STATE["pending_answer"]:
        return {"ok": True, "ignored": True}

    who = STATE["pending_by"]
    add_log(f"HOST REJECT on {who}")
    # reject: next slide for same player, restart timer running (bez zmiany gracza)
    advance_slide()
    STATE["pending_answer"] = False
    STATE["pending_by"] = None
    STATE["turn_running"] = True
    STATE["last_tick"] = now()
    return {"ok": True}


@app.post("/api/host/reset")
def host_reset():
    # reset ręczny (na wypadek)
    STATE["slide_index"] = 0
    STATE["logs"].clear()
    STATE["phase"] = "WAITING"
    STATE["turn"] = "QR1"
    STATE["turn_time_left"] = TURN_SECONDS
    STATE["turn_running"] = True
    STATE["pending_answer"] = False
    STATE["pending_by"] = None
    STATE["last_tick"] = now()
    return {"ok": True}
