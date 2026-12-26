"""
Podpisy slajdów: nazwa pliku = odpowiedź.

Slajdy podpisuje się w aplikacji (/host/sign). Historia zmian jest w podpisy.csv
(kategoria;stara;nowa), a pusta "nowa" oznacza slajd bez podpisu.

    python signing.py --undo   przywraca stare nazwy (przy wyłączonej grze)

Razem ze slajdem zmienia się nazwa jego oryginału (.jfif, slides_original/),
wpis w upscaled.txt i autor w ZRODLA_ZDJEC.csv.
"""
import csv
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

# Nazwy nadane przez przeglądarkę, aparat albo system, czyli nie odpowiedzi
GENERIC = re.compile(r"(pobierz|pobrane|images?|download|unnamed|zrzut ekranu|screenshot|page|img|dsc)?[\s_\-()\d]*", re.I)


class SignError(Exception):
    """Podpis nie do przyjęcia. Treść jest komunikatem dla hosta."""


def write_atomic(path: Path, text: str, encoding: str = "utf-8"):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding=encoding, newline="")
    tmp.replace(path)


class Signer:
    def __init__(self, slides: Path = BASE / "static" / "slides", base: Path = BASE):
        self.slides = Path(slides)
        self.backup = base / "slides_original"
        self.done = self.backup / "upscaled.txt"
        self.log = base / "podpisy.csv"
        self.credits = base / "ZRODLA_ZDJEC.csv"
        self.rows = []
        if self.log.exists():
            with self.log.open(encoding="utf-8-sig", newline="") as f:
                self.rows = list(csv.DictReader(f, delimiter=";"))

    def _save(self):
        tmp = self.log.with_name(self.log.name + ".tmp")
        with tmp.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, ["kategoria", "stara", "nowa"], delimiter=";")
            w.writeheader()
            w.writerows(self.rows)
        tmp.replace(self.log)

    def _row(self, category: str, name: str):
        """Wiersz historii opisujący plik o tej nazwie albo None."""
        return next((r for r in self.rows if r["kategoria"] == category and (r["nowa"] or r["stara"]) == name), None)

    def answer(self, category: str, name: str) -> str:
        """Odpowiedź zapisana w nazwie pliku. Pusta, jeśli slajd nie jest podpisany."""
        row = self._row(category, name)
        stem = Path(name).stem
        if row:
            return stem if row["nowa"] else ""
        return "" if GENERIC.fullmatch(stem) else stem

    def sign(self, category: str, name: str, answer: str) -> str:
        """Nadaje odpowiedź i zwraca nową nazwę pliku. Działa też jako poprawka podpisu."""
        answer = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", answer)
        answer = re.sub(r"\s+", " ", answer).strip(" .")[:100].strip(" .")
        if not answer:
            raise SignError("Wpisz odpowiedź.")
        old = Path(name)
        taken = {f.stem.casefold() for f in (self.slides / category).iterdir() if f.stem != old.stem}
        stem, n = answer, 2
        while stem.casefold() in taken:
            stem, n = f"{answer} {n}", n + 1
        new = stem + old.suffix
        row = self._row(category, name)
        try:
            self._move(category, name, new)
            if row:
                row["nowa"] = new
            else:
                self.rows.append({"kategoria": category, "stara": name, "nowa": new})
            self._save()
        except OSError as e:
            raise SignError(f"Nie udało się zmienić nazwy pliku: {e}")
        return new

    def _move(self, category: str, old: str, new: str):
        """Zmienia nazwę slajdu i wszystkiego, co jest z nim powiązane."""
        if old == new:
            return
        folder = self.slides / category
        pairs = [(folder / old, folder / new), (self.backup / category / old, self.backup / category / new)]
        if old.lower().endswith(".jpg"):  # .jfif to źródło pliku .jpg o tej samej nazwie
            pairs.append((folder / (old[:-4] + ".jfif"), folder / (new[:-4] + ".jfif")))
        if not pairs[0][0].exists():
            raise FileNotFoundError(old)
        pairs = [(a, b) for a, b in pairs if a.exists()]
        for a, b in pairs:
            if b.exists() and not b.samefile(a):  # ten sam plik = zmiana wielkości liter
                raise FileExistsError(b.name)
        moved = []
        try:
            for a, b in pairs:
                a.rename(b)
                moved.append((a, b))
        except OSError:
            for a, b in reversed(moved):
                b.rename(a)
            raise
        self._replace_line(self.done, "utf-8", f"{category}/{old}", f"{category}/{new}", whole=True)
        self._replace_line(self.credits, "utf-8-sig", f"{category};{Path(old).stem};", f"{category};{Path(new).stem};")

    @staticmethod
    def _replace_line(path: Path, encoding: str, old: str, new: str, whole: bool = False):
        if not path.exists():
            return
        with path.open(encoding=encoding, newline="") as f:
            lines = f.read().splitlines(keepends=True)
        for i, line in enumerate(lines):
            if line.rstrip("\r\n") == old if whole else line.startswith(old):
                lines[i] = new + line[len(old):]
                write_atomic(path, "".join(lines), encoding)
                return

    def undo(self) -> list[str]:
        """Przywraca stare nazwy. Zwraca pliki pominięte, bo ktoś zmienił je ręcznie."""
        skipped = []
        for r in self.rows:
            if r["nowa"]:
                try:
                    self._move(r["kategoria"], r["nowa"], r["stara"])
                except (FileNotFoundError, FileExistsError):
                    skipped.append(f"{r['kategoria']}/{r['nowa']}")
                    continue
                r["nowa"] = ""
                self._save()
        return skipped


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--undo" not in sys.argv:
        sys.exit("Slajdy podpiszesz w aplikacji: /host/sign. Tutaj działa tylko --undo.")
    left = Signer().undo()
    print("Przywrócono stare nazwy." + (f" Pominięto: {', '.join(left)}" if left else ""))
