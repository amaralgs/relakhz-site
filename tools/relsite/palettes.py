"""Paletas por objetivo. Valores idênticos às de `relakhz_video.PALETTES` (um teste vigia a deriva)."""
from __future__ import annotations

GOAL_PALETTES = {
    "sleep": {"top": (7, 10, 28), "bottom": (18, 30, 62), "glow": (18, 56, 78), "wave": (150, 185, 230),
              "title": (215, 224, 240), "brand": (170, 185, 215), "sub": (140, 160, 195)},
    "calm": {"top": (14, 8, 30), "bottom": (40, 24, 70), "glow": (60, 30, 90), "wave": (190, 160, 230),
             "title": (232, 224, 242), "brand": (196, 176, 222), "sub": (168, 148, 200)},
    "focus": {"top": (6, 16, 20), "bottom": (10, 52, 50), "glow": (12, 90, 84), "wave": (140, 220, 215),
              "title": (214, 238, 236), "brand": (150, 204, 200), "sub": (120, 172, 168)},
    "nature": {"top": (8, 18, 12), "bottom": (18, 46, 26), "glow": (30, 86, 40), "wave": (160, 215, 165),
               "title": (222, 238, 222), "brand": (160, 202, 160), "sub": (128, 170, 130)},
}
GOAL_OF_PREFIX = {"SLP": "sleep", "MED": "calm", "FOC": "focus", "NAT": "nature"}
GOAL_ORDER = ("sleep", "calm", "focus", "nature")


def hex_of(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)
