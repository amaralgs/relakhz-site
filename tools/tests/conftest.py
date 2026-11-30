"""Põe tools/ no sys.path e expõe o caminho do projeto Relakz Studios (tracker e paletas do vídeo)."""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
REPO = TOOLS.parent
RELAKZ = REPO.parent / "Relakz Studios"
sys.path.insert(0, str(TOOLS))
