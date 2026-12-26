"""
Zasady gry, bez HTTP. Turniej złożony z pojedynków:

LOBBY -> CATEGORY_SELECT -> COUNTDOWN -> PLAY -> DUEL_OVER -> CATEGORY_SELECT ... -> FINISHED

Zwycięzca zajmuje pole (kategorię), zostaje na scenie i wybiera następne.
Przegrany wraca na koniec kolejki.
"""
import json
import math
import random
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Optional

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif")

COLORS = ["#3cc8ff", "#ff7a45", "#8ce04a", "#ff7ac8", "#b58bff", "#ffb020",
          "#2fd6a3", "#ff5c6c", "#7c9cff", "#d9b38c", "#c3cfe6", "#5fe0d8"]


@dataclass(frozen=True)
class Rules:
    duel_time: float = 60       # sekundy na gracza w pojedynku
    pass_penalty: float = 5
    countdown: float = 3
    offline_after: float = 8    # tyle sekund bez sygnału = brak połączenia
    max_players: int = 24
    offer: int = 4              # tyle losowych kategorii do wyboru przed pojedynkiem
    save_every: float = 1       # co tyle sekund zapis zegarów w trakcie pojedynku

    correct: int = 10           # punkty za dobrą odpowiedź
    fast: int = 5               # premia za odpowiedź w fast_time
    fast_time: float = 3
    combo: int = 5              # premia od trzeciej dobrej odpowiedzi z rzędu
    combo_from: int = 3
    win: int = 50               # wygrany pojedynek (+ 1 pkt za każdą pozostałą sekundę)
    streak: int = 25            # za każdą kolejną wygraną z rzędu
    dethrone: int = 50          # pokonanie gracza z serią co najmniej 2 wygranych

    boost_time: float = 5       # dogrywka dodaje tyle sekund
    boost_start: int = 1
    boost_every: int = 5        # nowa dogrywka co tyle dobrych odpowiedzi z rzędu
    boost_max: int = 3


class GameError(Exception):
    """Niedozwolony ruch. Treść nadaje się do pokazania użytkownikowi."""


@dataclass
class Player:
    pid: int
    token: str
    name: str
    color: str
    boosts: int
    last_seen: float = 0.0
    points: int = 0
    wins: int = 0
    correct: int = 0
    streak: int = 0
    best_streak: int = 0
    fastest: Optional[float] = None
    away: bool = False           # strona gry zamknięta albo w tle, więc nick można przejąć


@dataclass
class Duel:
    time_left: dict
    turn: int                    # pid gracza, który odpowiada
    offer: list = field(default_factory=list)   # wylosowane kategorie, z których wybiera gracz
    category: Optional[str] = None
    files: list = field(default_factory=list)
    index: int = 0
    countdown: float = 0.0
    pending: bool = False        # odpowiedź czeka na ocenę hosta
    turn_time: float = 0.0       # czas na bieżącym slajdzie
    combo: dict = field(default_factory=dict)


class Game:
    def __init__(self, slides_dir: Path, save_file: Optional[Path] = None, rules: Rules = Rules(),
                 clock: Callable[[], float] = time.time, rng: Optional[random.Random] = None):
        self.slides_dir = Path(slides_dir)
        self.save_file = save_file
        self.rules = rules
        self.clock = clock
        self.rng = rng or random.Random()

        self.players: dict[int, Player] = {}
        self.logs: list[dict] = []
        self.event = {"id": 0, "kind": "", "text": "", "pid": None}
        self.last_tick = self.last_save = clock()
        self._clear_tournament()
        self._load()

    def _clear_tournament(self):
        self.phase = "LOBBY"
        self.seats: list[int] = []           # [wybierający, rywal]
        self.queue: list[int] = []
        self.champion: Optional[int] = None
        self.tiles: dict[str, dict] = {}     # kategoria -> właściciel
        self.duel: Optional[Duel] = None
        self.result: Optional[dict] = None

    # ---------- pomocnicze ----------
    def log(self, msg: str):
        self.logs.insert(0, {"ts": time.strftime("%H:%M:%S"), "msg": msg})
        del self.logs[200:]

    def emit(self, kind: str, text: str, pid: Optional[int] = None):
        """Zdarzenie dla efektów na ekranie hosta."""
        self.event = {"id": self.event["id"] + 1, "kind": kind, "text": text, "pid": pid}
        self.log(f"{self.players[pid].name}: {text}" if pid in self.players else text)

    def online(self, pid: int) -> bool:
        p = self.players.get(pid)
        return p is not None and self.clock() - p.last_seen <= self.rules.offline_after

    def rival(self, pid: int) -> int:
        return self.seats[1] if self.seats[0] == pid else self.seats[0]

    def categories(self) -> list[str]:
        if not self.slides_dir.exists():
            return []
        return sorted((d.name for d in self.slides_dir.iterdir() if d.is_dir()), key=str.casefold)

    def free_categories(self) -> list[str]:
        return [c for c in self.categories() if c not in self.tiles]

    def _draw_offer(self) -> list[str]:
        free = [c for c in self.free_categories() if self.slides(c)]
        return sorted(self.rng.sample(free, min(self.rules.offer, len(free))), key=str.casefold)

    def offered(self) -> list[str]:
        return self.duel.offer if self.phase == "CATEGORY_SELECT" else []

    def slides(self, category: str) -> list[str]:
        return sorted(f.name for f in (self.slides_dir / category).iterdir()
                      if f.is_file() and f.suffix.lower() in IMAGE_EXTS)

    def _require(self, *phases: str):
        if self.phase not in phases:
            raise GameError("Teraz nie można tego zrobić.")

    # ---------- gracze ----------
    def join(self, name: str) -> Player:
        name = " ".join(name.split())[:20]
        if not name:
            raise GameError("Podaj nick.")

        same = next((p for p in self.players.values() if p.name.casefold() == name.casefold()), None)
        if same:
            if not self.can_return(same):
                raise GameError("Ten nick jest już zajęty. Jeśli to Ty, zamknij grę w poprzedniej karcie "
                                "i spróbuj za kilka sekund.")
            # Powrót z innego telefonu lub po wyczyszczeniu przeglądarki
            same.token, same.last_seen, same.away = uuid.uuid4().hex, self.clock(), False
            self.log(f"{same.name} wraca do gry")
            self.save()
            return same

        if len(self.players) >= self.rules.max_players:
            raise GameError("Gra jest pełna.")
        used = {p.color for p in self.players.values()}
        pid = max(self.players, default=0) + 1
        color = next((c for c in COLORS if c not in used), COLORS[pid % len(COLORS)])
        p = Player(pid, uuid.uuid4().hex, name, color, self.rules.boost_start, self.clock())
        self.players[pid] = p
        if self.phase not in ("LOBBY", "FINISHED"):
            self.queue.append(pid)
        self.log(f"{name} dołącza")
        self.save()
        return p

    def by_token(self, token: Optional[str]) -> Optional[Player]:
        return next((p for p in self.players.values() if token and p.token == token), None)

    def can_return(self, p: Player) -> bool:
        return p.away or not self.online(p.pid)

    def returning(self) -> list[str]:
        """Nicki, na które można teraz wrócić z dowolnego telefonu."""
        return sorted((p.name for p in self.players.values() if self.can_return(p)), key=str.casefold)

    def heartbeat(self, p: Player, away: bool = False):
        self.tick()          # czas sprzed powrotu gracza liczy się jeszcze jako pauza
        p.last_seen, p.away = self.clock(), away

    def remove(self, pid: int):
        if pid not in self.players:
            raise GameError("Nie ma takiego gracza.")
        if pid in self.seats:
            raise GameError("Ten gracz jest w pojedynku.")
        self.log(f"{self.players.pop(pid).name} usunięty z gry")
        self.queue = [q for q in self.queue if q != pid]
        self.save()

    def ranking(self) -> list[Player]:
        return sorted(self.players.values(), key=lambda p: (-p.points, -p.wins, p.name.casefold()))

    def next_challenger(self) -> Optional[int]:
        return next((q for q in self.queue if self.online(q) and q != self.champion), None)

    # ---------- przebieg turnieju ----------
    def start(self):
        self._require("LOBBY")
        if sum(self.online(p) for p in self.players) < 2:
            raise GameError("Potrzeba co najmniej 2 połączonych graczy.")
        if not self.free_categories():
            raise GameError("Brak kategorii w static/slides.")
        self.queue = list(self.players)
        self.rng.shuffle(self.queue)
        self.log("Start turnieju")
        self._seat_next()

    def next_duel(self):
        self._require("DUEL_OVER")
        self._seat_next()

    def _seat_next(self):
        if not self.free_categories():
            return self._finish()

        chooser = self.champion
        if chooser is None:
            chooser = self.next_challenger()
        rival = next((q for q in self.queue if self.online(q) and q != chooser), None)
        if chooser is None or rival is None:
            raise GameError("Czekamy na rywala: nikt z kolejki nie jest połączony.")

        self.seats = [chooser, rival]
        self.queue = [q for q in self.queue if q not in self.seats]
        self.duel = Duel(time_left={p: self.rules.duel_time for p in self.seats}, turn=rival,
                         combo={p: 0 for p in self.seats}, offer=self._draw_offer())
        self.result = None
        self.phase = "CATEGORY_SELECT"
        self.last_tick = self.clock()
        self.log(f"Pojedynek: {self.players[chooser].name} i {self.players[rival].name}")
        self.save()

    def choose(self, category: str, by: Optional[Player] = None):
        """by=None oznacza hosta."""
        self._require("CATEGORY_SELECT")
        if by is not None and by.pid != self.seats[0]:
            raise GameError("Kategorię wybiera teraz inny gracz.")
        if category not in self.offered():
            raise GameError("Ta kategoria jest niedostępna.")
        files = self.slides(category)
        if not files:
            raise GameError("Ta kategoria nie ma slajdów.")
        self.rng.shuffle(files)
        self.duel.category, self.duel.files = category, files
        self.duel.countdown = self.rules.countdown
        self.phase = "COUNTDOWN"
        self.last_tick = self.clock()
        self.emit("category", category)
        self.save()

    @property
    def paused(self) -> bool:
        """Czekamy tylko na tego, kto ma teraz ruch. Rywal może mieć wygaszony ekran."""
        return (self.phase in ("COUNTDOWN", "PLAY") and not self.duel.pending
                and not self.online(self.duel.turn))

    def tick(self):
        t = self.clock()
        dt, self.last_tick = t - self.last_tick, t
        if self.phase not in ("COUNTDOWN", "PLAY") or self.paused or self.duel.pending:
            return
        d = self.duel
        if self.phase == "COUNTDOWN":
            d.countdown -= dt
            if d.countdown <= 0:
                self.phase = "PLAY"
            return
        d.time_left[d.turn] -= dt
        d.turn_time += dt
        if d.time_left[d.turn] <= 0:
            self._end_duel(loser=d.turn)
        elif t - self.last_save >= self.rules.save_every:
            self.save()

    # ---------- ruchy gracza ----------
    def _require_turn(self, p: Player):
        self._require("PLAY")
        if p.pid != self.duel.turn or self.duel.pending:
            raise GameError("To nie jest Twój ruch.")

    def answer(self, p: Player):
        self._require_turn(p)
        self.duel.pending = True
        self.emit("answer", "odpowiada", p.pid)
        self.save()

    def pass_slide(self, p: Player):
        self._require_turn(p)
        d = self.duel
        d.time_left[p.pid] -= self.rules.pass_penalty
        d.combo[p.pid] = 0
        self.emit("pass", f"pas, −{self.rules.pass_penalty:g} s", p.pid)
        if d.time_left[p.pid] <= 0:
            self._end_duel(loser=p.pid)
        else:
            self._next_slide()
            self.save()

    def boost(self, p: Player):
        self._require_turn(p)
        if p.boosts <= 0:
            raise GameError("Nie masz już dogrywek.")
        p.boosts -= 1
        self.duel.time_left[p.pid] += self.rules.boost_time
        self.emit("boost", f"dogrywka, +{self.rules.boost_time:g} s", p.pid)
        self.save()

    def _next_slide(self):
        d = self.duel
        d.index += 1
        d.turn_time = 0.0
        if d.index >= len(d.files):
            # Koniec slajdów: wygrywa ten, komu zostało więcej czasu
            self._end_duel(loser=min(self.seats, key=d.time_left.get))

    # ---------- decyzje hosta ----------
    def judge(self, ok: bool):
        self._require("PLAY")
        d, r = self.duel, self.rules
        if not d.pending:
            raise GameError("Nikt jeszcze nie odpowiedział.")
        d.pending = False
        self.last_tick = self.clock()
        p = self.players[d.turn]

        if not ok:
            d.combo[p.pid] = 0
            self.emit("wrong", "źle, próbuje dalej", p.pid)
            self.save()
            return

        d.combo[p.pid] += 1
        combo = d.combo[p.pid]
        points, notes = r.correct, []
        if d.turn_time <= r.fast_time:
            points += r.fast
            notes.append("błyskawica")
        if combo >= r.combo_from:
            points += r.combo
            notes.append(f"seria {combo}")
        if combo % r.boost_every == 0 and p.boosts < r.boost_max:
            p.boosts += 1
            notes.append("nowa dogrywka")
        p.points += points
        p.correct += 1
        p.fastest = d.turn_time if p.fastest is None else min(p.fastest, d.turn_time)
        self.emit("correct", " · ".join([f"+{points}", *notes]), p.pid)

        d.turn = self.rival(p.pid)
        self._next_slide()
        self.save()

    def walkover(self):
        """Usuwa ze sceny graczy bez połączenia."""
        self._require("CATEGORY_SELECT", "COUNTDOWN", "PLAY")
        missing = [s for s in self.seats if not self.online(s)]
        if not missing:
            raise GameError("Obaj gracze są połączeni.")

        if self.phase == "PLAY" and len(missing) == 1:
            return self._end_duel(loser=missing[0], walkover=True)

        # Pojedynek się nie zaczął (albo nikogo nie ma): pole zostaje wolne
        for m in missing:
            self.players[m].streak = 0
            self.queue.append(m)
            self.log(f"{self.players[m].name}: walkower")
        present = [s for s in self.seats if s not in missing]
        self.champion = present[0] if present else None
        self.seats, self.duel, self.result = [], None, None
        self.phase = "DUEL_OVER"
        self.save()

    def _end_duel(self, loser: int, walkover: bool = False):
        r, d = self.rules, self.duel
        w, l = self.players[self.rival(loser)], self.players[loser]
        d.pending = False
        d.time_left[loser] = max(0, d.time_left[loser])

        gains = [("Wygrany pojedynek", r.win)]
        if not walkover:
            if (seconds := int(d.time_left[w.pid])) > 0:
                gains.append(("Pozostały czas", seconds))
            if w.streak >= 1:
                gains.append((f"{w.streak + 1}. wygrana z rzędu", r.streak * w.streak))
            if l.streak >= 2:
                gains.append(("Detronizacja", r.dethrone))

        w.points += sum(g[1] for g in gains)
        w.wins += 1
        w.streak += 1
        w.best_streak = max(w.best_streak, w.streak)
        l.streak = 0
        self.tiles[d.category] = {"pid": w.pid, "name": w.name, "color": w.color}
        self.champion = w.pid
        self.queue.append(l.pid)
        self.result = {"winner": w.pid, "loser": l.pid, "category": d.category,
                       "walkover": walkover, "gains": gains}
        self.phase = "DUEL_OVER"
        self.emit("win", f"zajmuje pole {d.category}", w.pid)
        self.save()

    def finish(self):
        self._require("CATEGORY_SELECT", "COUNTDOWN", "PLAY", "DUEL_OVER")
        self._finish()

    def _finish(self):
        self.phase = "FINISHED"
        self.seats, self.duel, self.result = [], None, None
        self.emit("finish", "Koniec turnieju")
        self.save()

    def reset(self):
        """Nowy turniej z tymi samymi graczami i zerowym rankingiem."""
        for p in list(self.players.values()):
            self.players[p.pid] = Player(p.pid, p.token, p.name, p.color, self.rules.boost_start, p.last_seen)
        self._clear_tournament()
        self.log("Nowy turniej")
        self.save()

    def awards(self) -> list[dict]:
        def best(title, key, fmt, lowest=False):
            pool = [p for p in self.players.values() if key(p)]
            if pool:
                p = (min if lowest else max)(pool, key=key)
                out.append({"title": title, "name": p.name, "color": p.color, "value": fmt(key(p))})
        out: list[dict] = []
        best("Najdłuższa seria wygranych", lambda p: p.best_streak, str)
        best("Najwięcej dobrych odpowiedzi", lambda p: p.correct, str)
        best("Najszybsza odpowiedź", lambda p: p.fastest, lambda v: f"{v:.1f} s".replace(".", ","), lowest=True)
        return out

    # ---------- widoki ----------
    def ranking_view(self) -> list[dict]:
        owned = [t["pid"] for t in self.tiles.values()]
        return [{
            "pid": p.pid, "rank": i, "name": p.name, "color": p.color, "points": p.points,
            "wins": p.wins, "tiles": owned.count(p.pid), "streak": p.streak, "boosts": p.boosts,
            "online": self.online(p.pid), "champion": p.pid == self.champion,
        } for i, p in enumerate(self.ranking(), 1)]

    def common_view(self) -> dict:
        d = self.duel
        return {
            "phase": self.phase,
            "paused": self.paused,
            "ranking": self.ranking_view(),
            "seats": self.seats,
            "turn": d.turn if d else None,
            "pending": bool(d and d.pending),
            "category": d.category if d else None,
            "countdown": max(0, math.ceil(d.countdown)) if d else 0,
            "time_left": {str(p): max(0, math.ceil(t)) for p, t in d.time_left.items()} if d else {},
            "result": self.result,
            "next": self.next_challenger(),
        }

    def host_view(self) -> dict:
        d = self.duel
        playing = self.phase == "PLAY"
        offered = self.offered()
        return {
            **self.common_view(),
            "board": [{"category": c, "owner": self.tiles.get(c), "offered": c in offered} for c in self.categories()],
            "slide": [d.category, d.files[d.index]] if playing else None,
            "slide_index": d.index if d else 0,
            "slides_total": len(d.files) if d else 0,
            "combo": {str(p): n for p, n in d.combo.items()} if d else {},
            "event": self.event,
            "awards": self.awards() if self.phase == "FINISHED" else [],
            "logs": self.logs[:60],
        }

    def player_view(self, p: Player) -> dict:
        chooses = self.phase == "CATEGORY_SELECT" and self.seats[0] == p.pid
        return {
            **self.common_view(),
            "me": p.pid,
            "chooses": chooses,
            "categories": self.offered() if chooses else [],
            "queue_pos": self.queue.index(p.pid) + 1 if p.pid in self.queue else 0,
        }

    def rename_slide(self, category: str, old: str, new: str):
        """Plik zmienił nazwę, być może w trakcie pojedynku w tej kategorii."""
        if self.duel and self.duel.category == category:
            self.duel.files = [new if f == old else f for f in self.duel.files]
            self.save()

    # ---------- zapis ----------
    def save(self):
        if not self.save_file:
            return
        self.last_save = self.clock()
        data = {
            "phase": self.phase, "players": [asdict(p) for p in self.players.values()],
            "queue": self.queue, "seats": self.seats, "champion": self.champion,
            "tiles": self.tiles, "result": self.result,
            "duel": asdict(self.duel) if self.duel else None, "logs": self.logs,
        }
        try:
            tmp = self.save_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.save_file)
        except OSError as e:
            print(f"Nie udało się zapisać gry: {e}")

    def _load_duel(self, saved: Optional[dict]) -> Optional[Duel]:
        if not saved:
            return None
        by_pid = {k: {int(p): v for p, v in saved[k].items()} for k in ("time_left", "combo")}
        d = Duel(**{**saved, **by_pid})      # w JSON klucze słowników są tekstem
        if d.files and not all((self.slides_dir / d.category / f).is_file() for f in d.files):
            d.files = []
        return d

    def _load(self):
        """Po restarcie serwera gra wraca w to samo miejsce, także w środku pojedynku.
        Czas stoi, dopóki telefon gracza, który ma ruch, sam się nie połączy."""
        if not self.save_file or not self.save_file.exists():
            return
        try:
            data = json.loads(self.save_file.read_text(encoding="utf-8"))
            players = {p["pid"]: Player(**{**p, "last_seen": 0.0}) for p in data["players"]}
            phase, seats, champion = data["phase"], data["seats"], data["champion"]
            queue, tiles, result = data["queue"], data["tiles"], data["result"]
            duel, logs = self._load_duel(data.get("duel")), data.get("logs", [])
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"Nie udało się wczytać {self.save_file.name}: {e}. Zaczynam nową grę.")
            return
        self.players, self.queue, self.tiles = players, queue, tiles
        self.phase, self.seats, self.champion, self.result = phase, seats, champion, result
        self.logs = logs
        if duel and (duel.files or phase not in ("COUNTDOWN", "PLAY")):
            self.duel = duel
        elif phase in ("CATEGORY_SELECT", "COUNTDOWN", "PLAY"):
            # Starszy zapis albo zniknęły slajdy: pojedynek od wyboru kategorii
            self.phase = "CATEGORY_SELECT"
            self.duel = Duel(time_left={p: self.rules.duel_time for p in seats}, turn=seats[1],
                             combo={p: 0 for p in seats})
        if self.phase == "CATEGORY_SELECT":
            free = self.free_categories()
            if not self.duel.offer or any(c not in free for c in self.duel.offer):
                self.duel.offer = self._draw_offer()     # starszy zapis albo zniknęła kategoria
