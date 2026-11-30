"""Catálogo, links, sessões e paletas (camada de dados do site)."""
import csv
import json
import sys

import pytest

from conftest import RELAKZ
from relsite import catalog, palettes

TRACKER = RELAKZ / "catalog_tracker.csv"


def _raw_rows():
    with open(TRACKER, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _links(tmp_path, data):
    p = tmp_path / "links.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def test_albums_follow_the_tracker_with_exact_titles(tmp_path):
    albums = catalog.load_albums(TRACKER, _links(tmp_path, {}))
    rows = _raw_rows()
    assert [a.goal for a in albums] == ["sleep", "calm", "focus", "nature"]
    flat = [t for a in albums for t in a.tracks]
    assert len(flat) == 20
    assert [t.track_id for t in flat] == [r["track_id"] for r in rows]
    assert [t.title for t in flat] == [r["title"] for r in rows]
    first_of = {}
    for r in rows:
        first_of.setdefault(r["track_id"].split("-")[0], r["album_title"])
    assert [a.title for a in albums] == [first_of[p] for p in ("SLP", "MED", "FOC", "NAT")]
    assert all(set(t.links) == {"youtube", "spotify", "apple"} for t in flat)
    assert all(v == "" for t in flat for v in t.links.values())


def test_links_are_read_per_track_and_platform(tmp_path):
    links = _links(tmp_path, {"SLP-01": {"youtube": "https://youtu.be/abc"}})
    t = catalog.load_albums(TRACKER, links)[0].tracks[0]
    assert t.links == {"youtube": "https://youtu.be/abc", "spotify": "", "apple": ""}


@pytest.mark.parametrize("bad", [
    {"SLP-01": {"youtube": "http://x.com"}},
    {"SLP-01": {"youtube": "javascript:alert(1)"}},
    {"SLP-01": {"tiktok": "https://x.com"}},
    {"XXX-99": {"youtube": "https://x.com"}},
])
def test_links_must_be_https_and_known_tracks(tmp_path, bad):
    with pytest.raises(catalog.LinksError):
        catalog.load_albums(TRACKER, _links(tmp_path, bad))


def _manifest(d, rows):
    (d / "sessions.json").write_text(json.dumps({"schema": 1, "sessions": rows}), encoding="utf-8")


def _row(sid, goal, minutes):
    return {"id": sid, "goal": goal, "base_track": "X", "minutes": minutes, "file": f"{sid}.mp3",
            "bytes": 1234, "duration_s": minutes * 60.0, "lufs": -17.0, "true_peak_dbtp": -3.0}


def test_load_sessions_ignores_manifest_entries_without_an_mp3(tmp_path):
    _manifest(tmp_path, [_row("sleep-10min", "sleep", 10), _row("sleep-20min", "sleep", 20)])
    (tmp_path / "sleep-10min.mp3").write_bytes(b"x" * 1234)
    got = catalog.load_sessions(tmp_path)
    assert [(s.id, s.goal, s.minutes, s.file, s.bytes) for s in got] == [
        ("sleep-10min", "sleep", 10, "sleep-10min.mp3", 1234)]


def test_load_sessions_returns_empty_without_a_manifest(tmp_path):
    assert catalog.load_sessions(tmp_path) == []
    assert catalog.load_sessions(tmp_path / "missing") == []


def test_palettes_match_the_video_palettes():
    scripts = RELAKZ / "scripts"
    if not scripts.is_dir():
        pytest.skip("projeto Relakz Studios não encontrado ao lado do site")
    sys.path.insert(0, str(scripts))
    import relakhz_video as rv
    assert set(palettes.GOAL_OF_PREFIX) == set(rv.PALETTES)
    for prefix, goal in palettes.GOAL_OF_PREFIX.items():
        assert palettes.GOAL_PALETTES[goal] == rv.PALETTES[prefix]
    assert palettes.hex_of((7, 10, 28)) == "#070a1c"


def test_load_sessions_ignores_an_mp3_whose_size_differs_from_the_manifest(tmp_path):
    _manifest(tmp_path, [_row("sleep-10min", "sleep", 10), _row("sleep-20min", "sleep", 20)])
    (tmp_path / "sleep-10min.mp3").write_bytes(b"x" * 1234)
    (tmp_path / "sleep-20min.mp3").write_bytes(b"x" * 700)                 # truncado
    assert [s.id for s in catalog.load_sessions(tmp_path)] == ["sleep-10min"]
