"""Podpisywanie slajdów na plikach tymczasowych."""
import pytest

import main
from signing import SignError, Signer
from test_api import client, host, join  # noqa: F401


@pytest.fixture
def signer(tmp_path):
    cat = tmp_path / "s/Sery"
    cat.mkdir(parents=True)
    (tmp_path / "slides_original/Sery").mkdir(parents=True)
    for n in ("pobierz (1).jpg", "pobierz (1).jfif", "17.png", "gouda.jpg"):
        (cat / n).write_text(n)
    (tmp_path / "slides_original/Sery/17.png").write_text("orig")
    (tmp_path / "slides_original/upscaled.txt").write_text("Sery/pobierz (1).jpg\nSery/17.png\n", encoding="utf-8")
    (tmp_path / "ZRODLA_ZDJEC.csv").write_text("kategoria;odpowiedź;autor\nSery;gouda;Jan\n", encoding="utf-8-sig")
    return Signer(tmp_path / "s", tmp_path)


def names(s):
    return sorted(p.name for p in (s.slides / "Sery").iterdir())


def test_answer_comes_from_name_unless_generic(signer):
    assert signer.answer("Sery", "gouda.jpg") == "gouda"
    for n in ("pobierz (1).jpg", "17.png", "Zrzut ekranu 2025-12-31 172711.png", "images.jpg"):
        assert signer.answer("Sery", n) == ""


def test_related_files_move_together_and_undo(signer):
    before = names(signer)
    assert signer.sign("Sery", "pobierz (1).jpg", "Żółty ser") == "Żółty ser.jpg"
    assert signer.sign("Sery", "17.png", " żółty/ser? ") == "żółty ser 2.png"
    signer.sign("Sery", "gouda.jpg", "edam")
    assert names(signer) == sorted(["Żółty ser.jpg", "Żółty ser.jfif", "żółty ser 2.png", "edam.jpg"])
    assert (signer.backup / "Sery/żółty ser 2.png").read_text() == "orig"
    assert signer.done.read_text(encoding="utf-8").splitlines() == ["Sery/Żółty ser.jpg", "Sery/żółty ser 2.png"]
    assert "Sery;edam;Jan" in signer.credits.read_text(encoding="utf-8-sig")
    again = Signer(signer.slides, signer.log.parent)
    assert again.answer("Sery", "Żółty ser.jpg") == "Żółty ser"
    assert again.undo() == [] and names(signer) == before


def test_correcting_a_signature(signer):
    signer.sign("Sery", "17.png", "brie")
    assert signer.sign("Sery", "brie.png", "brie") == "brie.png"
    assert signer.sign("Sery", "brie.png", "Brie") == "Brie.png"
    assert signer.sign("Sery", "Brie.png", "1984") == "1984.png"
    assert signer.answer("Sery", "1984.png") == "1984"   # liczba wpisana przez hosta to odpowiedź
    assert len(signer.rows) == 1 and signer.rows[0]["stara"] == "17.png"


def test_undo_skips_files_renamed_by_hand(signer):
    signer.sign("Sery", "17.png", "brie")
    signer.sign("Sery", "gouda.jpg", "edam")
    (signer.slides / "Sery/brie.png").rename(signer.slides / "Sery/camembert.png")
    assert signer.undo() == ["Sery/brie.png"]
    assert "gouda.jpg" in names(signer)


def test_failed_move_leaves_everything_in_place(signer):
    (signer.backup / "Sery/brie.png").write_text("inny plik")
    before = names(signer)
    with pytest.raises(SignError):
        signer.sign("Sery", "17.png", "brie")
    assert names(signer) == before and not signer.rows


@pytest.mark.parametrize("bad", ["", " ?. ", "///"])
def test_empty_answer_is_refused(signer, bad):
    with pytest.raises(SignError):
        signer.sign("Sery", "17.png", bad)


@pytest.fixture
def signed_host(host, game, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setattr(main, "signer", Signer(game.slides_dir, tmp_path))
    return host


def test_sign_current_slide_during_duel(client, signed_host, game, d):  # noqa: F811
    d.join("Ala", "Olek")
    d.begin("Koty")
    st = signed_host.get("/api/host/state").json()
    assert st["answer"] == ""
    name = st["slide"].rsplit("/", 1)[1]
    r = signed_host.post("/api/host/sign", data={"category": "Koty", "name": name, "answer": "Ragdoll"})
    assert r.json()["name"] == "Ragdoll.jpg"
    st = signed_host.get("/api/host/state").json()
    assert st["answer"] == "Ragdoll" and st["slide"].endswith("/Ragdoll.jpg")
    assert any(s["answer"] == "Ragdoll" for s in signed_host.get("/api/host/slides").json())


@pytest.mark.parametrize("category,name", [("..", "x.jpg"), ("Koty", "../Sery/0.jpg"), ("Koty", "brak.jpg")])
def test_sign_rejects_unknown_files(signed_host, category, name):
    r = signed_host.post("/api/host/sign", data={"category": category, "name": name, "answer": "x"})
    assert r.status_code == 409


@pytest.mark.parametrize("method,path", [
    ("GET", "/host/phone"), ("GET", "/host/sign"), ("GET", "/api/host/slides"),
    ("GET", "/api/host/qr/phone"), ("POST", "/api/host/sign"),
])
def test_answers_are_closed_to_players(client, method, path):  # noqa: F811
    assert join(client, "Ola").request(method, path).status_code == 403


def test_player_never_receives_answer(client, game, d):  # noqa: F811
    c = join(client, "Ola")
    d.join("Olek")
    d.begin("Koty")
    me = c.post("/api/me").json()
    assert "answer" not in me and "slide" not in me


def test_phone_key_opens_phone_page(client):  # noqa: F811
    c = client()
    r = c.get("/host/phone?key=" + main.HOST_KEY)
    assert r.status_code == 303 and r.headers["location"] == "/host/phone"
    assert c.get("/host/phone").status_code == 200
