import pytest
from fastapi.testclient import TestClient

import config
import main


@pytest.fixture
def client(game, tmp_path, monkeypatch):
    """Fabryka klientów. Gra i ustawienia są tymczasowe, nie z projektu."""
    monkeypatch.setattr(main, "game", game)
    monkeypatch.setattr(main, "SETTINGS", dict(config.DEFAULTS))
    monkeypatch.setattr(config, "SETTINGS_FILE", tmp_path / "settings.json")
    return lambda ip="192.168.77.5": TestClient(main.app, client=(ip, 1), follow_redirects=False)


@pytest.fixture
def host(client):
    return client("127.0.0.1")


def join(client, name):
    c = client()
    assert c.post("/join", data={"name": name}).status_code == 303
    return c


def test_join_with_polish_name(client):
    c = join(client, "Paweł Żółć")
    page = c.get("/play")
    assert page.status_code == 200 and "Paweł Żółć" in page.text
    assert c.get("/join").headers["location"] == "/play"


def test_name_is_escaped(client):
    page = join(client, "<b>Ola</b>").get("/play").text
    assert "<b>Ola" not in page


def test_taken_name_shows_message(client):
    join(client, "Ola")
    r = client().post("/join", data={"name": "ola"})
    assert r.status_code == 409 and "zajęty" in r.text


def test_return_from_another_browser_during_tournament(client, host):
    old = join(client, "Ola & Jan")
    join(client, "Ewa")
    assert host.post("/api/host/do/start").status_code == 200
    old.post("/api/me", data={"away": "true"})
    new = client()
    assert 'value="Ola &amp; Jan"' in new.get("/join").text
    assert new.post("/join", data={"name": "Ola & Jan"}).headers["location"] == "/play"
    st = new.post("/api/me", data={"away": "false"}).json()
    assert st["me"] in st["seats"] and len(st["ranking"]) == 2
    assert old.post("/api/me").status_code == 403


def test_player_without_session(client):
    assert client().get("/play").headers["location"] == "/join"
    assert client().post("/api/me").status_code == 403


@pytest.mark.parametrize("method,path", [
    ("GET", "/host"), ("GET", "/api/host/state"), ("GET", "/api/host/settings"), ("GET", "/api/host/qr/wifi"),
    ("POST", "/api/host/settings"), ("POST", "/api/host/do/accept"), ("POST", "/api/host/do/reset"),
])
def test_host_area_is_closed_to_players(client, method, path):
    assert join(client, "Ola").request(method, path).status_code == 403


def test_host_key_opens_panel(client):
    c = client()
    assert c.get("/host?key=zly").status_code == 403
    assert c.get("/host?key=" + main.HOST_KEY).status_code == 303
    assert c.get("/host").status_code == 200


def test_full_duel_over_http(client, host, clock):
    phones = {}
    for name in ("Ala", "Olek"):
        c = join(client, name)
        phones[c.post("/api/me").json()["me"]] = c

    st = host.post("/api/host/do/start").json()
    chooser, rival = st["seats"]
    assert phones[rival].post("/api/me/choose", data={"category": "Koty"}).status_code == 409
    me = phones[chooser].post("/api/me").json()
    assert me["chooses"] and me["categories"] == ["Koty", "Ptaki", "Sery"]
    assert phones[chooser].post("/api/me/choose", data={"category": "Koty"}).json()["phase"] == "COUNTDOWN"

    clock.t += 3
    st = host.get("/api/host/state").json()
    assert st["phase"] == "PLAY" and st["turn"] == rival
    assert st["slide"].startswith("/static/slides/Koty/")

    assert phones[rival].post("/api/me/answer").json()["pending"]
    st = host.post("/api/host/do/accept").json()
    assert st["turn"] == chooser and st["event"]["kind"] == "correct"
    assert st["ranking"][0]["pid"] == rival and st["ranking"][0]["points"] == 15

    for _ in range(61):
        clock.t += 1
        for p in phones.values():
            p.post("/api/me")
    st = host.get("/api/host/state").json()
    assert st["phase"] == "DUEL_OVER" and st["result"]["winner"] == rival
    assert host.post("/api/host/do/next").json()["seats"] == [rival, chooser]


def test_illegal_host_action_returns_message(host):
    r = host.post("/api/host/do/start")
    assert r.status_code == 409 and "2 połączonych" in r.json()["error"]
    assert host.post("/api/host/do/hack").status_code == 404


def test_player_view_does_not_leak_slide(client):
    assert "slide" not in join(client, "Ola").post("/api/me").json()


def test_settings_update_and_qr(host):
    assert host.get("/api/host/qr/wifi").status_code == 404
    bad = host.post("/api/host/settings", data={"wifi_ssid": "Dom", "wifi_password": "x"})
    assert bad.status_code == 400 and "od 8 do 63" in bad.json()["error"]
    ok = host.post("/api/host/settings", data={"wifi_ssid": "Dom", "wifi_password": "12345678", "address": "10.0.0.5"})
    assert ok.json()["join"].startswith("http://10.0.0.5:")
    assert host.get("/api/host/qr/wifi").headers["content-type"] == "image/png"
    assert config.load_settings()["wifi_ssid"] == "Dom"
