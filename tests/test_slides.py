"""Kontrola prawdziwych slajdów w projekcie."""
import pytest
from PIL import Image

import main

GAME = main.Game(main.STATIC_DIR / "slides")


@pytest.mark.parametrize("category", GAME.categories())
def test_category_has_readable_slides(category):
    files = GAME.slides(category)
    assert len(files) >= 10
    for name in files:
        with Image.open(GAME.slides_dir / category / name) as im:
            assert min(im.size) > 0


def test_slide_url_with_polish_characters(monkeypatch):
    from fastapi.testclient import TestClient
    from urllib.parse import quote
    c = TestClient(main.app)
    for category in GAME.categories():
        name = GAME.slides(category)[0]
        assert c.get(quote(f"/static/slides/{category}/{name}")).status_code == 200
