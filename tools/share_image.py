#!/usr/bin/env python3
"""Imagens do site geradas por código: compartilhamento 1200x630 (EN/PT) e ícone. Rode `python tools/build.py`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from relsite import palettes  # noqa: E402
from relsite.texts import T  # noqa: E402

W, H = 1200, 630
FONT_CANDIDATES = ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc",
                   "/System/Library/Fonts/Supplemental/Arial.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def _font(px: int):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def _background(w: int, h: int) -> np.ndarray:
    """Gradiente escuro (paleta Sleep) com quatro brilhos suaves, um por objetivo."""
    p = palettes.GOAL_PALETTES
    top, bottom = np.array(p["sleep"]["top"], float), np.array(p["sleep"]["bottom"], float)
    y = np.linspace(0, 1, h)[:, None, None]
    base = top[None, None, :] * (1 - y) + bottom[None, None, :] * y
    base = np.repeat(base, w, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    for i, goal in enumerate(palettes.GOAL_ORDER):
        cx, cy, r = w * (0.14 + 0.24 * i), h * (0.78 if i % 2 else 0.26), w * 0.34
        a = np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1) ** 2 * 0.9
        base += a[..., None] * np.array(p[goal]["glow"], float)[None, None, :]
    return np.clip(base, 0, 255)


def render_share_image(lang: str, out_path) -> None:
    im = Image.fromarray(_background(W, H).astype("uint8"))
    d = ImageDraw.Draw(im)
    title = palettes.GOAL_PALETTES["sleep"]["title"]
    sub = palettes.GOAL_PALETTES["sleep"]["sub"]
    d.text((84, 214), "RELAKHZ", font=_font(150), fill=title)
    d.text((90, 384), "STUDIOS", font=_font(46), fill=sub)
    d.text((90, 470), T[lang]["og"], font=_font(40), fill=title)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG", optimize=True)


def render_icon(out_path, size: int = 192) -> None:
    im = Image.fromarray(_background(size, size).astype("uint8"))
    d = ImageDraw.Draw(im)
    f = _font(int(size * 0.62))
    box = d.textbbox((0, 0), "R", font=f)
    d.text(((size - (box[2] - box[0])) / 2 - box[0], (size - (box[3] - box[1])) / 2 - box[1]), "R", font=f,
           fill=palettes.GOAL_PALETTES["sleep"]["title"])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG", optimize=True)


BANNER_W, BANNER_H = 2048, 1152            # tamanho recomendado pelo YouTube; a área segura é 1235x338, no centro


def _tracked(d: ImageDraw.ImageDraw, cx: float, top: float, text: str, font, fill, tracking: int) -> None:
    """Texto com espaçamento entre letras, centralizado em `cx`."""
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, top), ch, font=font, fill=fill)
        x += w + tracking


def render_banner(out_path, w: int = BANNER_W, h: int = BANNER_H) -> None:
    """Banner do canal do YouTube: o mesmo fundo do selo, poucas partículas e o nome na área segura central."""
    base = _background(w, h)
    rng = np.random.default_rng(7)                     # determinístico: o mesmo arquivo a cada execução
    yy, xx = np.mgrid[0:h, 0:w]
    wave = np.array(palettes.GOAL_PALETTES["sleep"]["wave"], float)
    for _ in range(70):
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(2, 6)
        a = np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1) * rng.uniform(0.15, 0.4)
        base = base * (1 - a[..., None]) + wave[None, None, :] * a[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    p = palettes.GOAL_PALETTES["sleep"]
    _tracked(d, w / 2, h / 2 - 118, "RELAKHZ", _font(132), p["title"], 18)
    _tracked(d, w / 2, h / 2 + 52, "STUDIOS", _font(40), p["sub"], 22)
    _tracked(d, w / 2, h / 2 + 118, "Sleep  ·  Calm  ·  Focus  ·  Nature", _font(32), p["sub"], 4)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG", optimize=True)


def render_all(assets_dir) -> None:
    assets_dir = Path(assets_dir)
    for lang in ("en", "pt"):
        render_share_image(lang, assets_dir / f"share-{lang}.png")
    render_icon(assets_dir / "icon.png")
