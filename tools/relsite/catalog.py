"""Catálogo do tracker, links de plataforma e manifesto das sessões."""
from __future__ import annotations

import csv
import dataclasses
import json
import os
from pathlib import Path

from .palettes import GOAL_OF_PREFIX, GOAL_ORDER

PLATFORMS = ("youtube", "spotify")          # sem Apple Music: decisão do dono (2026-12-23)
YT_CHANNEL = "https://www.youtube.com/@relakhz"
YT_SUBSCRIBE = YT_CHANNEL + "?sub_confirmation=1"          # abre o canal já com o convite para se inscrever
YT_PLAYLISTS = {g: "https://www.youtube.com/playlist?list=" + i for g, i in {
    "sleep": "PLMNAmclXdgKM", "calm": "PLCGECt78R8PE", "focus": "PLTqFdXqZg93o", "nature": "PLPnW9-aS_cN8"}.items()}
REPO = Path(__file__).resolve().parents[2]


class LinksError(ValueError):
    """`data/links.json` com URL que não é https, plataforma ou faixa desconhecida."""


@dataclasses.dataclass(frozen=True)
class Track:
    track_id: str
    goal: str
    title: str
    track_no: int
    stream_min: float
    links: dict


@dataclasses.dataclass(frozen=True)
class Album:
    goal: str
    title: str
    tracks: tuple


@dataclasses.dataclass(frozen=True)
class Session:
    id: str
    goal: str
    minutes: int
    file: str
    bytes: int


def default_tracker_path() -> Path:
    return Path(os.environ.get("RELAKHZ_TRACKER") or REPO.parent / "Relakz Studios" / "catalog_tracker.csv")


def _load_links(links_path: Path, known_ids: set) -> dict:
    with open(links_path, encoding="utf-8") as fh:
        raw = json.load(fh)
    out = {}
    for track_id, per in raw.items():
        if track_id not in known_ids:
            raise LinksError(f"faixa desconhecida em links.json: {track_id!r}")
        for platform, url in per.items():
            if platform not in PLATFORMS:
                raise LinksError(f"{track_id}: plataforma desconhecida {platform!r} (use {PLATFORMS})")
            if url and not url.startswith("https://"):
                raise LinksError(f"{track_id}/{platform}: só URLs https:// são aceitas (veio {url!r})")
        out[track_id] = per
    return out


def load_albums(tracker_path: Path, links_path: Path) -> list:
    with open(tracker_path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    links = _load_links(links_path, {r["track_id"] for r in rows})
    albums = {}
    for r in rows:
        goal = GOAL_OF_PREFIX[r["track_id"].split("-")[0]]
        title, tracks = albums.setdefault(goal, (r["album_title"], []))
        if title != r["album_title"]:
            raise ValueError(f"{r['track_id']}: título de álbum diferente dentro de {goal!r}")
        per = links.get(r["track_id"], {})
        tracks.append(Track(r["track_id"], goal, r["title"], int(r["track_no"]), float(r["stream_target_min"]),
                            {p: per.get(p, "") for p in PLATFORMS}))
    return [Album(g, albums[g][0], tuple(albums[g][1])) for g in GOAL_ORDER if g in albums]


def load_sessions(sessions_dir: Path) -> list:
    """Sessões do manifesto cujo MP3 existe em `sessions_dir` **com o tamanho do manifesto** (um arquivo
    truncado não entra); sem nenhuma, o player fica no modo "em breve"."""
    manifest = Path(sessions_dir) / "sessions.json"
    if not manifest.is_file():
        return []
    with open(manifest, encoding="utf-8") as fh:
        rows = json.load(fh)["sessions"]
    return [Session(r["id"], r["goal"], int(r["minutes"]), r["file"], int(r["bytes"]))
            for r in rows if _intact(Path(sessions_dir) / r["file"], int(r["bytes"]))]


def _intact(path: Path, size: int) -> bool:
    return path.is_file() and path.stat().st_size == size
