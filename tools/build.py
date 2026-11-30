#!/usr/bin/env python3
"""Gera o site (EN na raiz, PT-BR em /pt/), as imagens e o sitemap. Rode: python tools/build.py

Lê o catálogo de ../Relakz Studios/catalog_tracker.csv (ou RELAKHZ_TRACKER), data/links.json e, se houver,
assets/sessions/sessions.json (só entram sessões cujo MP3 existe)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import share_image  # noqa: E402
from relsite import render  # noqa: E402


def main() -> int:
    written = render.build_site(render.REPO)
    share_image.render_all(render.REPO / "assets")
    print(f"site gerado: {len(written)} arquivos + imagens")
    return 0


if __name__ == "__main__":
    sys.exit(main())
