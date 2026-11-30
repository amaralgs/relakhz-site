"""Imagem de compartilhamento 1200x630."""
import numpy as np
import pytest
from PIL import Image

import share_image


@pytest.mark.parametrize("lang", ["en", "pt"])
def test_share_images_are_1200x630_png(tmp_path, lang):
    out = tmp_path / f"share-{lang}.png"
    share_image.render_share_image(lang, out)
    im = Image.open(out)
    assert im.format == "PNG" and im.size == (1200, 630)
    px = np.asarray(im.convert("RGB"), dtype=float)
    assert px.std() > 8                       # não é uma tela lisa
    assert px.mean() < 90                     # escura, como o resto do selo


def test_icon_is_a_square_png(tmp_path):
    out = tmp_path / "icon.png"
    share_image.render_icon(out)
    im = Image.open(out)
    assert im.format == "PNG" and im.size == (192, 192)
