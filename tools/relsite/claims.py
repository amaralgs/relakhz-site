"""Guarda de alegações médicas: o site nunca promete efeito de saúde, em EN ou PT."""
from __future__ import annotations

import re

DISCLAIMER = {
    "en": ("For relaxation and general wellness listening only. Not a medical product, and not a "
           "substitute for professional medical advice."),
    "pt": ("Para escuta de relaxamento e bem-estar geral. Não é um produto médico e não substitui "
           "orientação médica profissional."),
}

_PATTERNS = {
    "en": re.compile(r"\b(cures?|cured|curing|treat(?:s|ed|ing|ment)?|heal(?:s|ed|ing)?|therap\w*|diagnos\w*|"
                     r"insomnia|anxiety relief|clinically)\b", re.IGNORECASE),
    "pt": re.compile(r"\b(cura|curas|curar|trata|tratar|tratamento|terapi\w*|terapêutic\w*|diagnóstic\w*|"
                     r"insônia|alívio da ansiedade|alivia\w*|clinicamente)\b", re.IGNORECASE),
}

# Strings que vêm do tracker (regra do projeto: títulos exatamente como no tracker) e que contêm um termo
# vigiado. Lista explícita e nomeada: o teste exige que seja exatamente o que o tracker tem. Hoje vazia
# (o álbum de Meditation foi renomeado para "…Meditation & Calm" em 2026-11-30).
TRACKER_CLAIM_EXCEPTIONS: dict = {}


def find_claims(text: str, lang: str) -> list:
    """Termos vigiados achados em `text`, em minúsculas e na ordem em que aparecem."""
    return [m.group(0).lower() for m in _PATTERNS[lang].finditer(text)]
