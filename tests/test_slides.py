"""Kontrola prawdziwych slajdów w projekcie."""
import csv
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

import main
from conftest import Clock
from game import Rules
from new_categories import EMOJI, FILES, SILHOUETTES, WIKI

GAME = main.Game(main.STATIC_DIR / "slides")


@pytest.mark.parametrize("category", GAME.categories())
def test_category_has_readable_slides(category):
    files = GAME.slides(category)
    assert len(files) >= 10
    for name in files:
        with Image.open(GAME.slides_dir / category / name) as im:
            assert min(im.size) > 0


def test_slide_url_with_polish_characters(monkeypatch):
    from urllib.parse import quote
    c = TestClient(main.app)
    for category in GAME.categories():
        name = GAME.slides(category)[0]
        assert c.get(quote(f"/static/slides/{category}/{name}")).status_code == 200


# ---------- kategorie z new_categories.py ----------
NEW = ["Zabawki i gry", "Fast food i dania świata", "Makarony i pieczywo", "Zamki i pałace w Polsce", "Stolice", "Mitologia",
       "Zagraniczni muzycy", "PRL", "Narządy (kształty)", "Emoji - książki"]
PHOTOS = NEW[:9]
if (GAME.slides_dir / "Seriale").exists():      # kadry nie są w repozytorium
    NEW.append("Seriale")


def answers(category):
    return {**WIKI.get(category, {}), **FILES.get(category, {}), **SILHOUETTES.get(category, {}), **EMOJI.get(category, {})}


@pytest.mark.parametrize("category", NEW[:10])
def test_every_answer_has_a_slide(category):
    assert {Path(n).stem for n in GAME.slides(category)} == set(answers(category))


@pytest.mark.parametrize("category", NEW)
def test_new_slides_are_big_and_unique(category):
    seen = {}
    for name in GAME.slides(category):
        path = GAME.slides_dir / category / name
        with Image.open(path) as im:
            assert max(im.size) >= 400, name
            lo, hi = im.convert("L").resize((64, 64)).getextrema()
            assert hi - lo > 40, f"pusty obrazek: {name}"
        assert seen.setdefault(path.read_bytes(), name) == name


@pytest.mark.parametrize("category", PHOTOS)
def test_new_photos_have_credits(category):
    with (main.BASE_DIR / "ZRODLA_ZDJEC.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f, delimiter=";") if r and r[0] == category]
    assert sorted(r[1] for r in rows) == sorted(answers(category))
    assert all(r[3] and r[4].startswith("https://commons.wikimedia.org/") for r in rows)


def test_books_have_authors():
    assert all(re.fullmatch(r".+ \([^()]+\)", a) for a in EMOJI["Emoji - książki"])


@pytest.mark.parametrize("category", NEW)
def test_new_category_is_playable(category, monkeypatch):
    """Pojedynek przez HTTP na prawdziwych slajdach, aż do ostatniego."""
    clock = Clock()
    g = main.Game(GAME.slides_dir, rules=Rules(offer=1000), clock=clock)
    monkeypatch.setattr(main, "game", g)
    host = TestClient(main.app, client=("127.0.0.1", 1))
    a, b = g.join("A"), g.join("B")
    g.start()
    assert host.post("/api/host/do/choose", data={"category": category}).status_code == 200
    clock.t += 3
    st, shown = host.get("/api/host/state").json(), set()
    while st["phase"] == "PLAY":
        assert host.get(st["slide"]).headers["content-type"].startswith("image/")
        assert st["answer"], st["slide"]
        shown.add(st["slide"])
        g.answer(g.players[st["turn"]])
        st = host.post("/api/host/do/accept").json()
    assert st["phase"] == "DUEL_OVER" and len(shown) == len(g.slides(category))
