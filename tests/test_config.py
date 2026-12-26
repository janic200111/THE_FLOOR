import cv2
import numpy as np
import pytest

import config

WIFI = {"wifi_ssid": "Dom;Gości", "wifi_password": 'a:b"c\\d,e', "wifi_open": False, "address": ""}


def test_wifi_payload_escapes_special_characters():
    assert config.wifi_payload(WIFI) == r'WIFI:T:WPA;S:Dom\;Gości;P:a\:b\"c\\d\,e;;'
    assert config.wifi_payload({**WIFI, "wifi_open": True}) == r"WIFI:T:nopass;S:Dom\;Gości;;"


def test_qr_is_readable():
    url = "http://192.168.1.6:8000/join"
    image = cv2.imdecode(np.frombuffer(config.qr_png(url), np.uint8), cv2.IMREAD_COLOR)
    assert cv2.QRCodeDetector().detectAndDecode(image)[0] == url


@pytest.mark.parametrize("ssid,password,address,message", [
    ("Dom", "krotkie", "", "od 8 do 63"),
    ("ż" * 17, "12345678", "", "32 bajty"),
    ("Dom", "12345678", "http://1.2.3.4", "Adres serwera"),
])
def test_validation_errors(ssid, password, address, message):
    with pytest.raises(ValueError, match=message):
        config.validate_settings(ssid, password, False, address)


def test_open_network_drops_password():
    assert config.validate_settings("Dom", "x", True, " 10.0.0.5 ")["wifi_password"] == ""


def test_settings_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SETTINGS_FILE", tmp_path / "s.json")
    assert config.load_settings() == config.DEFAULTS
    config.save_settings(WIFI)
    assert config.load_settings() == WIFI
    (tmp_path / "s.json").write_text("{zepsute")
    assert config.load_settings() == config.DEFAULTS


def test_manual_address_wins():
    assert config.server_address({**WIFI, "address": "gra.local"}) == "gra.local"
