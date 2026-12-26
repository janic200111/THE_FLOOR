"""
Powiększa małe slajdy modelem Real-ESRGAN (realesr-general-x4v3), na zwykłym procesorze.

- Źródłem jest .jfif, jeśli istnieje. Wynik nadpisuje .jpg zrobiony przez convert_slides.py.
- Pozostałe małe obrazki są nadpisywane, a oryginały trafiają do slides_original/.
- Gotowe pliki są zapisane w slides_original/upscaled.txt, więc skrypt można przerwać i wznowić.

    python upscale_slides.py                    wszystko
    python upscale_slides.py --only Sery KOTY   wybrane kategorie
"""
import argparse
import shutil
import time
import urllib.request
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps
from torch import nn
from torch.nn import functional as F

BASE = Path(__file__).resolve().parent
SLIDES = BASE / "static" / "slides"
BACKUP = BASE / "slides_original"
DONE = BACKUP / "upscaled.txt"
MODELS = BASE / "models"
MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/"

SMALL = 640        # powiększamy obrazki, których dłuższy bok jest krótszy
MAX_SIDE = 1600    # większy wynik zmniejszamy: slajd i tak ma ok. 1600x900


class SRVGGNetCompact(nn.Module):
    """Architektura realesr-general-x4v3 (Real-ESRGAN, licencja BSD-3)."""

    def __init__(self, feat=64, convs=32, scale=4):
        super().__init__()
        self.scale = scale
        layers = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(feat)]
        for _ in range(convs):
            layers += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(feat)]
        layers.append(nn.Conv2d(feat, 3 * scale * scale, 3, 1, 1))
        self.body = nn.ModuleList(layers)

    def forward(self, x):
        out = x
        for layer in self.body:
            out = layer(out)
        return F.pixel_shuffle(out, self.scale) + F.interpolate(x, scale_factor=self.scale, mode="nearest")


def load_weights(name: str) -> dict:
    path = MODELS / name
    if not path.exists():
        MODELS.mkdir(exist_ok=True)
        print("Pobieram", name)
        urllib.request.urlretrieve(MODEL_URL + name, path)
    return torch.load(path, map_location="cpu", weights_only=True)["params"]


def load_model(denoise: float) -> nn.Module:
    """denoise 0..1: im więcej, tym mocniej usuwa szum i ślady kompresji JPEG."""
    clean = load_weights("realesr-general-x4v3.pth")
    keep_noise = load_weights("realesr-general-wdn-x4v3.pth")
    model = SRVGGNetCompact()
    model.load_state_dict({k: denoise * clean[k] + (1 - denoise) * keep_noise[k] for k in clean})
    return model.eval()


def flatten(im: Image.Image) -> Image.Image:
    """Przezroczystość -> białe tło."""
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        return Image.alpha_composite(bg, im).convert("RGB")
    return im.convert("RGB")


def upscale(model: nn.Module, im: Image.Image) -> Image.Image:
    x = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)[None].float() / 255
    x = F.pad(x, (8, 8, 8, 8), mode="replicate")   # bez artefaktów na krawędziach
    with torch.inference_mode():
        y = model(x)[0, :, 32:-32, 32:-32].clamp(0, 1)
    out = Image.fromarray((y.permute(1, 2, 0).numpy() * 255).round().astype("uint8"))
    out.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    return out


def find_jobs(only):
    """Pary (źródło, cel)."""
    for cat in sorted(p for p in SLIDES.iterdir() if p.is_dir()):
        if only and cat.name not in only:
            continue
        files = sorted(cat.iterdir())
        jfif = {f.stem for f in files if f.suffix.lower() == ".jfif"}
        for f in files:
            ext = f.suffix.lower()
            if ext == ".jfif":
                yield f, f.with_suffix(".jpg")
            elif ext in (".jpg", ".jpeg", ".png", ".webp") and not (ext == ".jpg" and f.stem in jfif):
                yield f, f


def save(im: Image.Image, dst: Path):
    """Najpierw plik tymczasowy, żeby przerwanie nie zostawiło uszkodzonego slajdu."""
    tmp = dst.with_name(dst.name + ".tmp")
    if dst.suffix.lower() in (".jpg", ".jpeg"):
        im.save(tmp, "JPEG", quality=90, optimize=True, progressive=True)
    else:
        im.save(tmp, dst.suffix[1:].upper())
    tmp.replace(dst)


def main():
    ap = argparse.ArgumentParser(description="Powiększanie slajdów (Real-ESRGAN)")
    ap.add_argument("--only", nargs="+", metavar="KATEGORIA")
    ap.add_argument("--denoise", type=float, default=0.5, help="0-1, domyślnie 0.5")
    args = ap.parse_args()

    BACKUP.mkdir(exist_ok=True)
    done = set(DONE.read_text(encoding="utf-8").splitlines()) if DONE.exists() else set()
    model = load_model(args.denoise)
    start, count, errors = time.time(), 0, 0

    for src, dst in find_jobs(args.only):
        key = dst.relative_to(SLIDES).as_posix()
        if key in done:
            continue
        try:
            with Image.open(src) as raw:
                im = flatten(raw)
            if max(im.size) < SMALL:
                im = upscale(model, im)
            elif src == dst:
                continue            # duży oryginał zostaje bez zmian
            if src == dst:
                copy = BACKUP / src.relative_to(SLIDES)
                copy.parent.mkdir(parents=True, exist_ok=True)
                if not copy.exists():
                    shutil.copy2(src, copy)
            save(im, dst)
            with DONE.open("a", encoding="utf-8") as f:
                f.write(key + "\n")
            count += 1
            if count % 25 == 0:
                print(f"{count} gotowych, {time.time() - start:.0f} s", flush=True)
        except Exception as e:
            errors += 1
            print(f"BŁĄD {key}: {e}", flush=True)

    print(f"Koniec: {count} plików, błędy: {errors}, czas {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
