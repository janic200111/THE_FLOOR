from __future__ import annotations
import argparse
from pathlib import Path
from PIL import Image, ImageOps

IMG_EXTS = {".jfif"}


def is_image(path: Path) -> bool:
    return path.is_file() and (path.suffix.lower() in IMG_EXTS)


def to_jpg_path(src: Path) -> Path:
    return src.with_suffix(".jpg")


def fit_contain_letterbox(im: Image.Image, target_w: int, target_h: int, bg: tuple[int, int, int]) -> Image.Image:
    """
    Dopasuj obraz do ramki (contain), bez ucinania, z wypełnieniem tłem (letterbox).
    Wynik ma zawsze dokładnie target_w x target_h.
    """
    im = ImageOps.exif_transpose(im)

    if im.mode != "RGB":
        im = im.convert("RGB")

    w, h = im.size
    scale = min(target_w / w, target_h / h)  # contain => minimalny współczynnik
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))

    im_resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (target_w, target_h), bg)
    x = (target_w - new_w) // 2
    y = (target_h - new_h) // 2
    canvas.paste(im_resized, (x, y))
    return canvas


def convert_one(src: Path, dst: Path, target_w: int, target_h: int, quality: int, bg: str) -> None:
    bg_map = {
        "black": (0, 0, 0),
        "white": (255, 255, 255),
        "dark": (10, 20, 12),
    }
    bg_rgb = bg_map.get(bg, (0, 0, 0))

    with Image.open(src) as im:
        out = fit_contain_letterbox(im, target_w, target_h, bg_rgb)
        dst.parent.mkdir(parents=True, exist_ok=True)
        out.save(dst, format="JPEG", quality=quality, optimize=True, progressive=True)


def main():
    ap = argparse.ArgumentParser(
        description="Konwertuj wszystkie obrazki w slides do JPG + dopasuj do ramki (contain, bez ucinania) + letterbox."
    )
    ap.add_argument("--root", default="static/slides", help="Katalog slides (domyślnie static/slides)")
    ap.add_argument("--frame-w", type=int, default=1920, help="Szerokość ramki (np. 1920)")
    ap.add_argument("--frame-h", type=int, default=1080, help="Wysokość ramki (np. 1080)")
    ap.add_argument("--quality", type=int, default=85, help="Jakość JPG 1-95 (domyślnie 85)")
    ap.add_argument("--bg", default="dark", choices=["black", "white", "dark"], help="Tło letterbox")
    ap.add_argument("--delete-original", action="store_true", help="Usuń oryginał po udanej konwersji")
    ap.add_argument("--skip-existing", action="store_true", help="Jeśli .jpg już istnieje, pomiń")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        raise SystemExit(f"Nie ma katalogu: {root}")

    converted = 0
    skipped = 0
    errors = 0

    for src in root.rglob("*"):
        if not is_image(src):
            continue

        ext = src.suffix.lower()
        if ext == ".jpg":
            continue

        dst = to_jpg_path(src)

        if args.skip_existing and dst.exists():
            skipped += 1
            continue

        try:
            convert_one(src, dst, args.frame_w, args.frame_h, args.quality, args.bg)
            converted += 1
            print(f"OK  {src.relative_to(root)} -> {dst.relative_to(root)}")

            if args.delete_original:
                try:
                    src.unlink()
                except Exception:
                    pass

        except Exception as e:
            errors += 1
            print(f"ERR {src} ({e})")

    print("\n--- PODSUMOWANIE ---")
    print(f"Root: {root}")
    print(f"Converted: {converted}")
    print(f"Skipped:   {skipped}")
    print(f"Errors:    {errors}")


if __name__ == "__main__":
    main()
