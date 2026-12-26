"""Ustawienia zmieniane z panelu hosta (Wi-Fi, adres serwera) oraz kody QR."""
import io
import json
import re
import secrets
import socket
import time
from pathlib import Path

import qrcode

SETTINGS_FILE = Path(__file__).resolve().parent / "settings.json"
HOST_KEY_FILE = SETTINGS_FILE.with_name("host_key.txt")

DEFAULTS = {
    "wifi_ssid": "",
    "wifi_password": "",
    "wifi_open": False,   # sieć bez hasła
    "address": "",        # puste = wykryj automatycznie
}

_ip_cache = {"ts": 0.0, "ips": []}


def load_settings() -> dict:
    settings = dict(DEFAULTS)
    try:
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        settings.update({k: saved[k] for k in DEFAULTS if k in saved})
    except FileNotFoundError:
        pass
    except (OSError, ValueError, TypeError) as e:
        print(f"Nie udało się wczytać {SETTINGS_FILE.name}: {e}. Używam domyślnych ustawień.")
    return settings


def load_host_key() -> str:
    try:
        if key := HOST_KEY_FILE.read_text(encoding="utf-8").strip():
            return key
    except (OSError, ValueError):
        pass
    key = secrets.token_urlsafe(8)
    try:
        HOST_KEY_FILE.write_text(key, encoding="utf-8")
    except OSError as e:
        print(f"Nie udało się zapisać {HOST_KEY_FILE.name}: {e}. Po restarcie zeskanuj kod prowadzącego ponownie.")
    return key


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")


def validate_settings(ssid: str, password: str, is_open: bool, address: str) -> dict:
    """Zwraca gotowe ustawienia albo rzuca ValueError z komunikatem dla hosta."""
    address = address.strip()
    if len(ssid.encode("utf-8")) > 32:
        raise ValueError("Nazwa Wi-Fi może mieć najwyżej 32 bajty.")
    if ssid and not is_open and not 8 <= len(password) <= 63:
        raise ValueError("Hasło Wi-Fi musi mieć od 8 do 63 znaków.")
    if address and not re.fullmatch(r"[A-Za-z0-9.-]+", address):
        raise ValueError("Adres serwera to samo IP lub nazwa, np. 192.168.1.6 (bez http:// i portu).")
    return {
        "wifi_ssid": ssid,
        "wifi_password": "" if is_open else password,
        "wifi_open": is_open,
        "address": address,
    }


def local_ips() -> list[str]:
    """Adresy IPv4 tego komputera, najbardziej prawdopodobny jako pierwszy."""
    if time.time() - _ip_cache["ts"] < 10:
        return _ip_cache["ips"]

    ips = []
    # Adres używany do wyjścia do sieci. connect() na UDP niczego nie wysyła.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.append(s.getsockname()[0])
    except OSError:
        pass

    try:
        others = {i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
    except OSError:
        others = set()
    # 192.168.56.x to zwykle karta VirtualBoxa, więc na koniec
    ips += sorted(others - set(ips), key=lambda ip: (ip.startswith("192.168.56."), ip))
    ips = [ip for ip in ips if not ip.startswith(("127.", "169.254."))]

    _ip_cache.update(ts=time.time(), ips=ips)
    return ips


def server_address(settings: dict) -> str:
    return settings["address"] or next(iter(local_ips()), "127.0.0.1")


def wifi_payload(settings: dict) -> str:
    """Format rozpoznawany przez aparaty w Androidzie i iOS."""
    def esc(text: str) -> str:
        return re.sub(r'([\\;,:"])', r"\\\1", text)

    if settings["wifi_open"]:
        return f"WIFI:T:nopass;S:{esc(settings['wifi_ssid'])};;"
    return f"WIFI:T:WPA;S:{esc(settings['wifi_ssid'])};P:{esc(settings['wifi_password'])};;"


def qr_png(data: str) -> bytes:
    buf = io.BytesIO()
    qrcode.make(data, box_size=12, border=3).save(buf)
    return buf.getvalue()
