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


def test_channel_banner_is_2048x1152_png_under_6mb_with_text_only_in_the_safe_area(tmp_path):
    """Banner do YouTube: 2048x1152, <= 6 MB; o texto fica na área segura central de 1235x338 (visível em todos os aparelhos)."""
    out = tmp_path / "banner.png"
    share_image.render_banner(out)
    assert out.stat().st_size <= 6 * 1024 * 1024
    im = Image.open(out)
    assert im.format == "PNG" and im.size == (2048, 1152)
    px = np.asarray(im.convert("RGB"), dtype=float)
    assert px.mean() < 90                                      # escuro, como o resto do selo
    bright = px.mean(axis=2) > 140                             # só o texto passa desse brilho
    x0, x1, y0, y1 = (2048 - 1235) // 2, (2048 + 1235) // 2, (1152 - 338) // 2, (1152 + 338) // 2
    assert bright[y0:y1, x0:x1].sum() > 2000                   # há texto na área segura
    outside = bright.copy()
    outside[y0:y1, x0:x1] = False
    assert outside.sum() == 0                                  # nada fora dela


def test_icon_is_a_square_png(tmp_path):
    out = tmp_path / "icon.png"
    share_image.render_icon(out)
    im = Image.open(out)
    assert im.format == "PNG" and im.size == (192, 192)
