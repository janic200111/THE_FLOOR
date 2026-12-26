"""Serwer HTTP gry. Zasady są w game.py, ustawienia sieci w config.py."""
import argparse
import secrets
from pathlib import Path
from urllib.parse import quote

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import config
from game import Game, GameError, Player
from signing import SignError, Signer

PORT = 8000

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# Klucz dla hosta otwierającego panel z innego urządzenia niż serwer.
# Zapisany w pliku, żeby telefon prowadzącego działał też po restarcie.
HOST_KEY = config.load_host_key()

app = FastAPI()
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

SETTINGS = config.load_settings()
game = Game(STATIC_DIR / "slides", save_file=BASE_DIR / "session.json")
signer = Signer(STATIC_DIR / "slides")

# Endpointy są "async", więc wykonują się po kolei w jednym wątku
# i nie zmieniają stanu gry równocześnie.


@app.exception_handler(GameError)
async def game_error(request: Request, exc: GameError):
    return JSONResponse({"error": str(exc)}, status_code=409)


@app.exception_handler(SignError)
async def sign_error(request: Request, exc: SignError):
    return JSONResponse({"error": str(exc)}, status_code=409)


# -----------------------
# Uprawnienia
# -----------------------
def is_host(request: Request) -> bool:
    """Host = przeglądarka na komputerze z serwerem albo urządzenie z kluczem."""
    ip = request.client.host if request.client else ""
    if ip in ("127.0.0.1", "::1") or ip in config.local_ips():
        return True
    return secrets.compare_digest(request.cookies.get("host_key", "").encode(), HOST_KEY.encode())


def require_host(request: Request):
    if not is_host(request):
        raise HTTPException(403, detail="Tylko dla hosta")


HOST_ONLY = [Depends(require_host)]


def current_player(request: Request):
    return game.by_token(request.cookies.get("token"))


def require_player(request: Request) -> Player:
    p = current_player(request)
    if not p:
        raise HTTPException(403, detail="Sesja wygasła")
    return p


# -----------------------
# Widoki
# -----------------------
@app.get("/")
async def root():
    return RedirectResponse("/host")


def host_view(request: Request, key: str, template: str):
    if key and secrets.compare_digest(key.encode(), HOST_KEY.encode()):
        resp = RedirectResponse(request.url.path, status_code=303)
        resp.set_cookie("host_key", key, httponly=True, samesite="lax")
        return resp
    if not is_host(request):
        return HTMLResponse(
            "<meta charset='utf-8'><p>Panel hosta otwórz na komputerze z serwerem "
            "albo użyj linku z kluczem z konsoli serwera.</p>", status_code=403)
    return templates.TemplateResponse(request, template, {"rules": game.rules})


@app.get("/host", response_class=HTMLResponse)
async def host_page(request: Request, key: str = ""):
    return host_view(request, key, "host.html")


@app.get("/host/phone", response_class=HTMLResponse)
async def host_phone_page(request: Request, key: str = ""):
    """Telefon prowadzącego: odpowiedzi, których nie widać na dużym ekranie."""
    return host_view(request, key, "phone.html")


@app.get("/host/sign", response_class=HTMLResponse)
async def sign_page(request: Request, key: str = ""):
    return host_view(request, key, "sign.html")


@app.get("/join", response_class=HTMLResponse)
async def join_page(request: Request):
    if current_player(request):
        return RedirectResponse("/play", status_code=303)
    return templates.TemplateResponse(request, "join.html", {"error": "", "name": "", "returning": game.returning()})


@app.post("/join")
async def do_join(request: Request, name: str = Form("")):
    try:
        p = game.join(name)
    except GameError as e:
        return templates.TemplateResponse(
            request, "join.html", {"error": str(e), "name": name, "returning": game.returning()}, status_code=409)
    resp = RedirectResponse("/play", status_code=303)
    resp.set_cookie("token", p.token, httponly=True, samesite="lax", max_age=7 * 24 * 3600)
    return resp


@app.get("/play", response_class=HTMLResponse)
async def play_page(request: Request):
    p = current_player(request)
    if not p:
        return RedirectResponse("/join", status_code=303)
    return templates.TemplateResponse(request, "play.html", {"player": p, "rules": game.rules})


# -----------------------
# API gracza
# -----------------------
@app.post("/api/me")
async def player_state(p: Player = Depends(require_player), away: bool = Form(False)):
    """Stan gry dla telefonu, jednocześnie sygnał, że gracz jest połączony."""
    game.heartbeat(p, away)
    return game.player_view(p)


@app.post("/api/me/{action}")
async def player_action(action: str, p: Player = Depends(require_player), category: str = Form("")):
    game.heartbeat(p)
    if action == "answer":
        game.answer(p)
    elif action == "pass":
        game.pass_slide(p)
    elif action == "boost":
        game.boost(p)
    elif action == "choose":
        game.choose(category, by=p)
    else:
        raise HTTPException(404)
    return game.player_view(p)


# -----------------------
# API hosta
# -----------------------
def slide_url(category: str, name: str) -> str:
    return quote(f"/static/slides/{category}/{name}")


def host_state() -> dict:
    game.tick()
    view = game.host_view()
    view["answer"] = ""
    if view["slide"]:
        category, name = view["slide"]
        view["answer"] = signer.answer(category, name)
        view["slide"] = slide_url(category, name)
    return view


@app.get("/api/host/state", dependencies=HOST_ONLY)
async def get_host_state():
    return host_state()


@app.post("/api/host/do/{action}", dependencies=HOST_ONLY)
async def host_action(action: str, category: str = Form(""), pid: int = Form(0)):
    game.tick()
    if action == "start":
        game.start()
    elif action == "choose":
        game.choose(category)
    elif action == "accept":
        game.judge(True)
    elif action == "reject":
        game.judge(False)
    elif action == "walkover":
        game.walkover()
    elif action == "next":
        game.next_duel()
    elif action == "finish":
        game.finish()
    elif action == "reset":
        game.reset()
    elif action == "remove":
        game.remove(pid)
    else:
        raise HTTPException(404)
    return host_state()


def slide_view(category: str, name: str) -> dict:
    return {"category": category, "name": name, "answer": signer.answer(category, name), "url": slide_url(category, name)}


@app.get("/api/host/slides", dependencies=HOST_ONLY)
async def list_slides():
    return [slide_view(c, n) for c in game.categories() for n in game.slides(c)]


@app.post("/api/host/sign", dependencies=HOST_ONLY)
async def sign_slide(category: str = Form(...), name: str = Form(...), answer: str = Form("")):
    if category not in game.categories() or name not in game.slides(category):
        raise SignError("Nie ma już takiego slajdu. Odśwież stronę.")
    new = signer.sign(category, name, answer)
    game.rename_slide(category, name, new)
    return slide_view(category, new)


def server_url(request: Request) -> str:
    port = (request.scope.get("server") or ("", PORT))[1]
    return f"http://{config.server_address(SETTINGS)}:{port}"


def join_url(request: Request) -> str:
    return server_url(request) + "/join"


@app.get("/api/host/settings", dependencies=HOST_ONLY)
async def get_settings(request: Request):
    return {**SETTINGS, "detected_ips": config.local_ips(), "join": join_url(request)}


@app.post("/api/host/settings", dependencies=HOST_ONLY)
async def update_settings(
    request: Request,
    wifi_ssid: str = Form(""),
    wifi_password: str = Form(""),
    wifi_open: bool = Form(False),
    address: str = Form(""),
):
    try:
        new = config.validate_settings(wifi_ssid, wifi_password, wifi_open, address)
        config.save_settings(new)
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except OSError as e:
        return JSONResponse({"error": f"Nie udało się zapisać ustawień: {e}"}, status_code=500)
    SETTINGS.update(new)
    return await get_settings(request)


@app.get("/api/host/qr/{kind}", dependencies=HOST_ONLY)
async def qr_image(request: Request, kind: str):
    if kind == "join":
        data = join_url(request)
    elif kind == "phone":
        data = f"{server_url(request)}/host/phone?key={HOST_KEY}"
    elif kind == "wifi" and SETTINGS["wifi_ssid"]:
        data = config.wifi_payload(SETTINGS)
    else:
        raise HTTPException(404)
    return Response(config.qr_png(data), media_type="image/png", headers={"Cache-Control": "no-store"})


if __name__ == "__main__":
    import uvicorn

    ap = argparse.ArgumentParser(description="Serwer gry The Floor")
    ap.add_argument("--port", type=int, default=PORT)
    args = ap.parse_args()

    print(f"\n  Panel hosta (ten komputer):    http://127.0.0.1:{args.port}/host")
    print(f"  Panel hosta (inne urządzenie): http://{config.server_address(SETTINGS)}:{args.port}/host?key={HOST_KEY}\n")
    uvicorn.run(app, host="0.0.0.0", port=args.port, log_level="warning")
