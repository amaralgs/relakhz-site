#!/usr/bin/env python3
"""Gera o site (EN na raiz, PT-BR em /pt/), as imagens e o sitemap. Rode: python tools/build.py

Lê o catálogo de ../Relakz Studios/catalog_tracker.csv (ou RELAKHZ_TRACKER), data/links.json e, se houver,
assets/sessions/sessions.json. As sessões só entram nas páginas quando o git NÃO ignora assets/sessions/
(isto é, depois da escuta aprovada); antes disso as páginas saem no modo "em breve". Para ver as sessões
localmente: `python tools/build.py --preview-sessions` (e rode de novo sem a flag antes de commitar)."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import share_image  # noqa: E402
from relsite import render  # noqa: E402


def sessions_publishable(repo: Path, preview: bool = False) -> bool:
    """True quando as sessões podem entrar nas páginas: prévia local, ou git sem ignorar assets/sessions/."""
    if preview:
        return True
    try:
        r = subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", "assets/sessions/sessions.json"],
                           capture_output=True)
    except OSError:
        return False
    return r.returncode == 1          # 0 = ignorado, 1 = não ignorado, 128 = sem repositório


def main(argv=None) -> int:
    preview = "--preview-sessions" in (argv if argv is not None else sys.argv[1:])
    include = sessions_publishable(render.REPO, preview)
    written = render.build_site(render.REPO, include_sessions=include)
    share_image.render_all(render.REPO / "assets")
    print(f"site gerado: {len(written)} arquivos + imagens; sessões nas páginas: {'sim' if include else 'não (em breve)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
