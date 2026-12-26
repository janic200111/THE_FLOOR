"""Cały turniej dla 7 graczy przez HTTP: od dołączenia do podium."""
import random

import pytest
from fastapi.testclient import TestClient

import config
import main
from game import Game, Rules

NAMES = ["KRABIK 🦀", "Magdalena", "Tom", "Małgolina", "Agaś", "Emila", "Szef"]


@pytest.mark.parametrize("seed", range(3))
def test_seven_players_from_join_to_podium(tmp_path, clock, monkeypatch, seed):
    rng = random.Random(seed)
    for c in range(10):
        (tmp_path / "slides" / f"Kategoria {c}").mkdir(parents=True)
        for i in range(25):
            (tmp_path / "slides" / f"Kategoria {c}" / f"hasło {i}.jpg").write_bytes(b"x")
    g = Game(tmp_path / "slides", tmp_path / "session.json", Rules(), clock, random.Random(seed))
    monkeypatch.setattr(main, "game", g)
    monkeypatch.setattr(main, "SETTINGS", dict(config.DEFAULTS))

    def browser(ip):
        return TestClient(main.app, client=(ip, 1), follow_redirects=False)

    host, phones = browser("127.0.0.1"), {}

    def enter(name):
        c = browser("192.168.77.5")
        assert c.post("/join", data={"name": name}).status_code == 303
        phones[c.post("/api/me").json()["me"]] = c

    def do(action, **data):
        r = host.post(f"/api/host/do/{action}", data=data)
        assert r.status_code == 200, r.text
        return r.json()

    def act(pid, action, **data):
        r = phones[pid].post(f"/api/me/{action}", data=data)
        assert r.status_code == 200, r.text

    def wait(seconds):
        while seconds > 0:
            step = min(2, seconds)          # rzadziej niż w grze, ale przed upływem offline_after
            clock.t += step
            seconds -= step
            for p in g.players.values():
                g.heartbeat(p)
        return host.get("/api/host/state").json()

    for n in NAMES:
        enter(n)
    st, played = do("start"), set()
    assert len(st["ranking"]) == 7 and len(st["board"]) == 10

    for duel in range(10):
        assert st["phase"] == "CATEGORY_SELECT"
        chooser, rival = st["seats"]
        played |= {chooser, rival}

        if duel == 3:        # wybierający wychodzi i wraca z innej przeglądarki
            name = g.players[chooser].name
            points = g.players[chooser].points
            phones.pop(chooser).post("/api/me", data={"away": "true"})
            enter(name)
            assert g.players[chooser].points == points and len(g.players) == 7
        if duel == 6:        # restart serwera
            g = Game(tmp_path / "slides", tmp_path / "session.json", Rules(), clock, random.Random(seed))
            monkeypatch.setattr(main, "game", g)
            wait(1)

        free = phones[chooser].post("/api/me").json()["categories"]
        assert len(free) == min(4, 10 - duel)
        assert phones[rival].post("/api/me/choose", data={"category": free[0]}).status_code == 409
        act(chooser, "choose", category=rng.choice(free))
        st = wait(3)
        assert st["phase"] == "PLAY" and st["turn"] == rival

        moves = 0
        while st["phase"] == "PLAY":
            moves += 1
            if duel in (2, 8) and moves == 4:       # serwer ubity w środku pojedynku
                before = st
                g = Game(tmp_path / "slides", tmp_path / "session.json", Rules(), clock, random.Random(seed))
                monkeypatch.setattr(main, "game", g)
                clock.t += 60
                for c in phones.values():           # telefony łączą się same, bez skanowania
                    assert c.post("/api/me").status_code == 200
                st = host.get("/api/host/state").json()
                same = ("phase", "turn", "slide", "category", "seats", "board", "time_left", "combo", "ranking")
                assert {k: st[k] for k in same} == {k: before[k] for k in same}
            pid, other = st["turn"], next(s for s in st["seats"] if s != st["turn"])
            assert st["answer"].startswith("hasło")
            assert "hasło" not in phones[pid].post("/api/me").text      # telefon nie zdradza odpowiedzi
            assert phones[other].post("/api/me/answer").status_code == 409
            move = rng.random()
            if move < 0.25:
                act(pid, "pass")
            elif move < 0.3 and g.players[pid].boosts:
                act(pid, "boost")
            else:
                st = wait(rng.choice([1, 4, 8]))
                if st["phase"] != "PLAY":
                    break
                act(pid, "answer")
                do("reject" if move > 0.85 else "accept")
            st = host.get("/api/host/state").json()

        assert st["phase"] == "DUEL_OVER"
        winner, loser = st["result"]["winner"], st["result"]["loser"]
        assert {winner, loser} == {chooser, rival} and g.queue[-1] == loser
        assert sum(b["owner"] is not None for b in st["board"]) == duel + 1
        st = do("next")
        if duel < 9:
            assert st["seats"][0] == winner

    assert st["phase"] == "FINISHED" and len(played) == 7
    points = [r["points"] for r in st["ranking"]]
    assert points == sorted(points, reverse=True) and points[0] > 0
    assert sum(r["wins"] for r in st["ranking"]) == sum(r["tiles"] for r in st["ranking"]) == 10
    assert host.get("/host").status_code == 200
    st = do("reset")
    assert st["phase"] == "LOBBY" and not any(r["points"] for r in st["ranking"])
