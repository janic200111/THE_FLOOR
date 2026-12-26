"""
Tworzy nowe kategorie: zdjęcia z Wikimedia Commons (tylko wolne licencje) i slajdy z emoji.
Nazwa pliku = odpowiedź. Autorzy i licencje trafiają do ZRODLA_ZDJEC.csv.

    python fetch_slides.py                      wszystkie kategorie
    python fetch_slides.py --only "Rasy psów"   wybrane
Pliki, które już istnieją, są pomijane.
"""
import argparse
import csv
import html
import io
import json
import re
import textwrap
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from new_categories import EMOJI, FILES, SILHOUETTES, WIKI, YEARS

BASE = Path(__file__).resolve().parent
SLIDES = BASE / "static" / "slides"
CREDITS = BASE / "ZRODLA_ZDJEC.csv"
AGENT = "TheFloorQuizSlides/1.0 (private party game; python-urllib)"
# Standardowe szerokości miniatur Wikimedia. O inne (i o oryginały) serwer prosi nie pytać.
WIDTHS = (1280, 960, 500)


def get(url: str) -> bytes:
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt == 4:
                raise
            wait = int(e.headers.get("Retry-After") or 5 * (attempt + 1))
            if wait > 60:
                raise       # serwer prosi o długą przerwę: ten plik pomijamy
            time.sleep(wait)
    raise RuntimeError("nieosiągalne")


def api(site: str, **params) -> dict:
    params |= {"action": "query", "format": "json", "formatversion": 2}
    return json.loads(get(f"https://{site}/w/api.php?" + urllib.parse.urlencode(params)))["query"]


def resolve(titles: list, q: dict) -> dict:
    """tytuł z zapytania -> strona, z uwzględnieniem przekierowań"""
    step = {r["from"]: r["to"] for key in ("normalized", "redirects") for r in q.get(key, [])}
    pages = {p["title"]: p for p in q.get("pages", [])}
    out = {}
    for t in titles:
        end = t
        for _ in range(4):
            end = step.get(end, end)
        out[t] = pages.get(end, {})
    return out


def article_images(titles: list) -> dict:
    """tytuł artykułu w angielskiej Wikipedii (albo pl:tytuł w polskiej) -> nazwa jego głównego zdjęcia"""
    out = {}
    for lang in ("en", "pl"):
        group = [t for t in titles if t.startswith("pl:") == (lang == "pl")]
        for i in range(0, len(group), 50):
            part = [t.removeprefix("pl:") for t in group[i:i + 50]]
            q = api(f"{lang}.wikipedia.org", titles="|".join(part), prop="pageimages", piprop="name",
                    pilicense="free", pilimit=50, redirects=1)
            pages = resolve(part, q)
            out |= {t: pages[t.removeprefix("pl:")].get("pageimage") for t in group[i:i + 50]}
    return out


def file_info(names: list, width: int = WIDTHS[0], widths: tuple = WIDTHS) -> dict:
    """nazwa pliku -> dane z adresem miniatury w standardowym rozmiarze"""
    out = {}
    for i in range(0, len(names), 50):
        part = ["File:" + n.replace("_", " ") for n in names[i:i + 50]]
        q = api("commons.wikimedia.org", titles="|".join(part), prop="imageinfo", redirects=1,
                iiprop="url|size|extmetadata", iiurlwidth=width, iiextmetadatafilter="Artist|LicenseShortName")
        pages = resolve(part, q)        # ten sam plik może mieć kilka odpowiedzi, więc nie parujemy po kolejności
        for name, title in zip(names[i:i + 50], part):
            out[name] = (pages[title].get("imageinfo") or [None])[0]
    # Zdjęcia węższe niż miniatura: pytamy o następny, mniejszy rozmiar
    small = [n for n, m in out.items() if m and m["width"] <= width and not n.lower().endswith(".svg")]
    smaller = [w for w in widths if w < width]
    if small:
        out |= file_info(small, smaller[0], widths) if smaller else dict.fromkeys(small)
    return out


def save(raw: bytes, dst: Path):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("RGB")
    im.thumbnail((1600, 1200))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=88, optimize=True, progressive=True)


def save_silhouette(raw: bytes, dst: Path):
    """Czarny kształt na białym tle, z przezroczystości ilustracji."""
    mask = Image.open(io.BytesIO(raw)).convert("RGBA").getchannel("A")
    mask = mask.crop(mask.point(lambda a: 255 if a > 60 else 0).getbbox())
    zoom = 900 / max(mask.size)         # powiększenie przed progowaniem daje gładką krawędź
    mask = mask.resize((round(mask.width * zoom), round(mask.height * zoom)), Image.Resampling.LANCZOS)
    mask = mask.filter(ImageFilter.GaussianBlur(3)).point(lambda a: max(0, min(255, (a - 90) * 6)))
    im = Image.new("RGB", (mask.width + 160, mask.height + 160), "white")
    im.paste("black", (80, 80), mask)
    im.thumbnail((1600, 1200))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=90)


def plain(text: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())[:150]


def fetch(category: str, files: dict, store=save, widths: tuple = WIDTHS):
    """files: odpowiedź -> nazwa pliku w Commons"""
    credited = set()
    if CREDITS.exists():
        with CREDITS.open(encoding="utf-8-sig", newline="") as f:
            credited = {row[1] for row in csv.reader(f, delimiter=";") if row and row[0] == category}
    path = lambda answer: SLIDES / category / f"{answer}.jpg"
    todo = {a: f for a, f in files.items() if f and not (path(a).exists() and a in credited)}
    missing = [a for a, f in files.items() if not f]
    info = file_info(list(todo.values()), widths=widths) if todo else {}
    rows = []
    for answer, name in todo.items():
        meta = info.get(name)
        if not meta:
            missing.append(answer)
            continue
        try:
            if not path(answer).exists():
                store(get(meta["thumburl"]), path(answer))
                time.sleep(0.1)
        except Exception as e:
            missing.append(f"{answer} ({e})")
            continue
        ext = meta.get("extmetadata", {})
        rows.append([category, answer, plain(ext.get("Artist", {}).get("value", "")),
                     ext.get("LicenseShortName", {}).get("value", ""), meta["descriptionurl"]])
    if rows:
        new = not CREDITS.exists()
        with CREDITS.open("a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";")
            if new:
                w.writerow(["kategoria", "odpowiedź", "autor", "licencja", "źródło"])
            w.writerows(rows)
    print(f"{category}: {len(rows)} nowych" + (f", BRAK: {', '.join(missing)}" if missing else ""), flush=True)


def draw_emoji(category: str, items: dict):
    """Czcionka Segoe UI Emoji jest w każdym Windowsie."""
    font = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 230)
    for answer, text in items.items():
        dst = SLIDES / category / f"{answer}.jpg"
        im = Image.new("RGB", (1600, 900), "white")
        d = ImageDraw.Draw(im)
        box = d.textbbox((0, 0), text, font=font, embedded_color=True)
        layer = Image.new("RGB", (box[2] - box[0] + 40, box[3] - box[1] + 40), "white")
        ImageDraw.Draw(layer).text((20 - box[0], 20 - box[1]), text, font=font, embedded_color=True)
        layer.thumbnail((1440, 700))
        im.paste(layer, ((1600 - layer.width) // 2, (900 - layer.height) // 2))
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, quality=90)
    print(f"{category}: {len(items)} slajdów z emoji", flush=True)


def draw_years(category: str, items: dict):
    big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 120)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 60)
    for year, event in items.items():
        dst = SLIDES / category / f"{year} ({event}).jpg"
        im = Image.new("RGB", (1600, 900), "#14213d")
        d = ImageDraw.Draw(im)
        d.text((800, 130), "W którym roku?", font=small, fill="#fca311", anchor="mm")
        text = textwrap.fill(event[0].upper() + event[1:], 22)
        d.multiline_text((800, 480), text, font=big, fill="white", anchor="mm", align="center", spacing=24)
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, quality=92)
    print(f"{category}: {len(items)} slajdów z latami", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Pobieranie nowych kategorii")
    ap.add_argument("--only", nargs="+", metavar="KATEGORIA")
    only = ap.parse_args().only
    wanted = lambda c: not only or c in only

    for category, items in EMOJI.items():
        if wanted(category):
            draw_emoji(category, items)
    if wanted("Rok wydarzenia"):
        draw_years("Rok wydarzenia", YEARS)
    for category in dict.fromkeys([*WIKI, *FILES]):
        if not wanted(category):
            continue
        files = {}
        if category in WIKI:
            images = article_images(list(WIKI[category].values()))
            files = {a: images[t] for a, t in WIKI[category].items()}
        files |= FILES.get(category, {})        # ręczny wybór pliku ma pierwszeństwo
        fetch(category, files)
    for category, files in SILHOUETTES.items():
        if wanted(category):
            fetch(category, files, save_silhouette, (*WIDTHS, 330, 250))


if __name__ == "__main__":
    main()
