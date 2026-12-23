"""Geração das páginas: metadados, copy sem alegações, escape, modo "em breve", links e SEO."""
import html as htmllib
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from conftest import REPO, RELAKZ
from relsite import catalog, claims, palettes, render

TRACKER = RELAKZ / "catalog_tracker.csv"
PAGES = ["index.html", "about.html", "privacy.html", "pt/index.html", "pt/about.html", "pt/privacy.html"]
LANG_OF = lambda page: "pt" if page.startswith("pt/") else "en"  # noqa: E731


def build(tmp_path, *, sessions=None, links=None, today="2026-11-30", name="site"):
    out = tmp_path / name
    links_path = tmp_path / f"{name}_links.json"
    links_path.write_text(json.dumps(links or {}), encoding="utf-8")
    sdir = tmp_path / f"{name}_sessions"
    sdir.mkdir()
    rows = []
    for s in sessions or []:
        row = {"id": s["id"], "goal": s["goal"], "base_track": "X", "minutes": s["minutes"], "file": s["file"],
               "bytes": 1234, "duration_s": s["minutes"] * 60.0, "lufs": -17.0, "true_peak_dbtp": -3.0}
        rows.append(row)
        if s.get("exists", True):
            (sdir / s["file"]).write_bytes(b"x" * 1234)
    if rows:
        (sdir / "sessions.json").write_text(json.dumps({"schema": 1, "sessions": rows}), encoding="utf-8")
    render.build_site(out, tracker_path=TRACKER, links_path=links_path, sessions_dir=sdir, today=today)
    return out


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    return build(tmp_path_factory.mktemp("site"))


def read(out, page):
    return (out / page).read_text(encoding="utf-8")


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag == "meta" and dict(attrs).get("name") == "description":
            self.parts.append(dict(attrs).get("content", ""))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def visible_text(page_html):
    p = _Text()
    p.feed(page_html)
    return htmllib.unescape(" ".join(p.parts))


def json_ld(page_html):
    return [json.loads(b) for b in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', page_html, flags=re.S)]


def strings_in(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings_in(v)


@pytest.mark.parametrize("page", PAGES)
def test_every_page_has_head_metadata_hreflang_and_the_disclaimer(site, page):
    h, lang = read(site, page), LANG_OF(page)
    assert f'<html lang="{"pt-BR" if lang == "pt" else "en"}">' in h
    assert re.search(r"<title>[^<]{10,}</title>", h)
    assert re.search(r'<meta name="description" content="[^"]{40,}">', h)
    url = render.BASE + "/" + page.replace("index.html", "")
    assert f'<link rel="canonical" href="{url}">' in h
    sibling = {"en": page.replace("pt/", ""), "pt": "pt/" + page}[lang]
    for hreflang, p in (("en", page.replace("pt/", "")), ("pt-BR", "pt/" + page.replace("pt/", ""))):
        assert f'hreflang="{hreflang}" href="{render.BASE}/{p.replace("index.html", "")}"' in h, (page, hreflang)
    assert 'hreflang="x-default"' in h and sibling
    assert htmllib.escape(claims.DISCLAIMER[lang], quote=False) in h


@pytest.mark.parametrize("page", PAGES)
def test_authored_copy_has_no_medical_claims_in_either_language(site, page):
    text = visible_text(read(site, page))
    for exception in claims.TRACKER_CLAIM_EXCEPTIONS:
        text = text.replace(exception, " ")
    assert claims.find_claims(text, LANG_OF(page)) == []
    for ld in json_ld(read(site, page)):
        for s in strings_in(ld):
            assert claims.find_claims(s, LANG_OF(page)) == [], s


def test_titles_are_escaped_in_html_and_json_ld(site):
    h = read(site, "index.html")
    assert "Meditation &amp; Calm" in h and "Meditation & Calm" not in h
    blocks = json_ld(h)
    assert {b["@type"] for b in blocks} >= {"WebSite", "MusicGroup", "FAQPage"}
    group = next(b for b in blocks if b["@type"] == "MusicGroup")
    assert group["name"] == "Relakhz Studios" and group["url"] == render.BASE + "/"


def test_goal_buttons_cover_the_four_goals_with_binaural_flags(site):
    h = read(site, "index.html")
    buttons = re.findall(r'<button[^>]*class="goal"[^>]*>', h)
    assert [re.search(r'data-goal="(\w+)"', b).group(1) for b in buttons] == ["sleep", "calm", "focus", "nature"]
    flags = {re.search(r'data-goal="(\w+)"', b).group(1): 'data-binaural="true"' in b for b in buttons}
    assert flags == {"sleep": True, "calm": True, "focus": True, "nature": False}


@pytest.mark.parametrize("page,expected", [("index.html", "Sessions are coming soon"),
                                           ("pt/index.html", "Sessões em breve")])
def test_without_session_files_the_player_is_disabled_and_says_coming_soon(site, page, expected):
    h = read(site, page)
    assert 'id="player" data-state="soon"' in h and expected in visible_text(h)
    audio = re.search(r"<audio[^>]*>", h).group(0)
    assert "src=" not in audio and 'id="audio"' in audio
    data = re.search(r'<script type="application/json" id="sessions-data">(.*?)</script>', h, flags=re.S)
    assert json.loads(data.group(1)) == []
    assert "Velvet Forest Rain: Soothing Pink Noise Bed" in h             # o catálogo segue visível
    assert re.search(r'<button[^>]*id="play"[^>]*disabled', h)


def test_with_sessions_the_player_data_lists_only_existing_files(tmp_path):
    sessions = [{"id": "sleep-10min", "goal": "sleep", "minutes": 10, "file": "sleep-10min.mp3"},
                {"id": "sleep-20min", "goal": "sleep", "minutes": 20, "file": "sleep-20min.mp3", "exists": False}]
    out = build(tmp_path, sessions=sessions)
    for page, prefix in (("index.html", ""), ("pt/index.html", "../")):
        h = read(out, page)
        data = json.loads(re.search(r'id="sessions-data">(.*?)</script>', h, flags=re.S).group(1))
        assert data == [{"id": "sleep-10min", "goal": "sleep", "minutes": 10,
                         "file": f"{prefix}assets/sessions/sleep-10min.mp3", "bytes": 1234}]
        assert 'id="player" data-state="idle"' in h
        assert "disabled" not in re.search(r'<button[^>]*id="play"[^>]*>', h).group(0)


def test_links_slots_show_coming_soon_until_a_url_exists_and_link_when_it_does(tmp_path):
    out = build(tmp_path, links={"SLP-01": {"youtube": "https://www.youtube.com/watch?v=abc"}})
    h = read(out, "index.html")
    assert '<a rel="noopener" href="https://www.youtube.com/watch?v=abc"' in h
    assert h.count("coming soon") >= 20 * 2 - 1                           # 39 slots ainda sem URL (+ outros usos)
    assert "em breve" in read(out, "pt/index.html")
    for page in ("index.html", "pt/index.html", "llms.txt"):
        assert "Apple Music" not in read(out, page), page                 # fora das lojas da Apple (decisão do dono)


def _urls_in_sitemap(xml):
    return re.findall(r"<loc>([^<]+)</loc>", xml)


def test_sitemap_lists_every_page_in_both_languages_and_internal_links_resolve(site):
    urls = _urls_in_sitemap(read(site, "sitemap.xml"))
    assert sorted(urls) == sorted(render.BASE + "/" + p.replace("index.html", "") for p in PAGES)
    for page in PAGES:
        h = read(site, page)
        base_dir = (site / page).parent
        for href in re.findall(r'<a [^>]*href="([^"]+)"', h):
            if href.startswith(("http", "mailto:")):
                continue
            path, _, frag = href.partition("#")
            if path:
                target = (base_dir / path)
                target = target / "index.html" if target.is_dir() or path.endswith("/") else target
                assert target.exists(), (page, href)
            else:
                assert f'id="{frag}"' in h, (page, href)
    assert "Sitemap: " + render.BASE + "/sitemap.xml" in read(site, "robots.txt")


def test_no_page_requests_external_resources(tmp_path):
    out = build(tmp_path, links={"SLP-01": {"youtube": "https://www.youtube.com/watch?v=abc"}})
    allowed = ("https://www.youtube.com/watch?v=abc", render.BASE, catalog.YT_CHANNEL, *catalog.YT_PLAYLISTS.values())
    for page in PAGES:
        h = read(out, page)
        assert not re.search(r"<script[^>]+src=\"https?:", h)
        for url in re.findall(r'(?:src|href)="(https?://[^"]+)"', h):
            assert url.startswith(allowed), (page, url)
        assert not re.search(r"@import|url\(\s*['\"]?https?:", h)
    css = read(out, "assets/goals.css")
    assert "@import" not in css and "http" not in css


def test_base_url_is_a_single_constant(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "BASE", "https://example.test")
    out = build(tmp_path)
    blob = ""
    for f in list(PAGES) + ["sitemap.xml", "robots.txt", "llms.txt"]:
        blob += read(out, f)
    assert "relakhz.werker.com.br" not in blob and "example.test" in blob
    h = read(out, "index.html")
    for needle in ('rel="canonical" href="https://example.test/"', 'property="og:url" content="https://example.test/"',
                   'property="og:image" content="https://example.test/assets/share-en.png"'):
        assert needle in h
    assert "https://example.test/sitemap.xml" in read(out, "robots.txt")
    assert any(b.get("url") == "https://example.test/" for b in json_ld(h))


def test_llms_txt_and_pages_use_the_brand_and_only_the_public_contact(site):
    llms = read(site, "llms.txt")
    assert llms.startswith("# Relakhz Studios") and "contato@amaral.pro" in llms
    emails = set()
    for f in list(PAGES) + ["llms.txt"]:
        emails.update(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", read(site, f)))
    assert emails == {"contato@amaral.pro"}


def test_build_is_deterministic(tmp_path):
    a, b = build(tmp_path, name="a"), build(tmp_path, name="b")
    for f in list(PAGES) + ["sitemap.xml", "robots.txt", "llms.txt", "assets/goals.css"]:
        assert read(a, f) == read(b, f), f


def _lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


@pytest.mark.parametrize("goal", palettes.GOAL_ORDER)
def test_text_colors_meet_wcag_aa_on_each_goal_background(goal):
    p = palettes.GOAL_PALETTES[goal]
    for fg in ("title", "sub"):
        for bg in ("top", "bottom"):
            assert _contrast(p[fg], p[bg]) >= 4.5, (goal, fg, bg, _contrast(p[fg], p[bg]))


def test_goals_css_defines_every_goal_with_hex_tokens(site):
    css = read(site, "assets/goals.css")
    for goal, p in palettes.GOAL_PALETTES.items():
        block = re.search(r'\[data-goal="%s"\]\s*{([^}]*)}' % goal, css).group(1)
        for key in ("top", "bottom", "glow", "wave", "title", "brand", "sub"):
            assert f"--{key}:{palettes.hex_of(p[key])}" in block.replace(" ", "")


HOOK_IDS = {"goals", "durations", "player", "play", "remaining", "volume", "status", "audio", "field",
            "sessions-data", "ui-text"}


def test_every_element_id_the_scripts_use_exists_in_the_page(site):
    ids = set(re.findall(r'\bid="([\w-]+)"', read(site, "index.html")))
    used = set()
    for name in ("player.js", "field.js"):
        src = (REPO / "assets" / name).read_text(encoding="utf-8")
        used |= set(re.findall(r"(?:getElementById|\$)\(['\"]([\w-]+)['\"]\)", src))    # $ = atalho de player.js
    assert used and used <= ids, used - ids
    assert HOOK_IDS <= ids


@pytest.mark.parametrize("page", PAGES)
def test_referenced_assets_exist(site, page):
    h = read(site, page)
    refs = re.findall(r'(?:href|src)="([^":#]+\.(?:css|js|png))"', h)
    assert refs
    for ref in refs:
        assert any((root / page).parent.joinpath(ref).resolve().exists() for root in (site, REPO)), (page, ref)


def test_scripts_import_only_local_files_that_exist():
    for name in ("player.js", "field.js", "logic.js"):
        src = (REPO / "assets" / name).read_text(encoding="utf-8")
        for ref in re.findall(r"from\s+['\"]([^'\"]+)['\"]", src):
            assert ref.startswith("./"), (name, ref)
            assert (REPO / "assets" / ref).exists(), (name, ref)
        assert not re.search(r"https?://", src), name          # nenhuma requisição externa


def test_pages_in_the_repo_only_reference_session_files_that_git_tracks():
    if not (REPO / ".git").exists():
        pytest.skip("repositório git ausente")
    import subprocess
    tracked = set(subprocess.run(["git", "-C", str(REPO), "ls-files"], capture_output=True, text=True,
                                 check=True).stdout.split())
    for page in PAGES:
        for ref in set(re.findall(r"assets/sessions/[\w.-]+\.mp3", (REPO / page).read_text(encoding="utf-8"))):
            assert ref in tracked, (page, ref)


def test_soon_mode_copy_does_not_claim_sessions_can_be_played(tmp_path):
    out = build(tmp_path)
    assert "coming soon" in visible_text(read(out, "index.html")).split("What do you want")[0]
    assert "em breve" in visible_text(read(out, "pt/index.html")).split("O que você quer")[0]
    llms = read(out, "llms.txt")
    assert "you can play" not in llms and "coming soon" in llms
    faq = next(b for b in json_ld(read(out, "index.html")) if b["@type"] == "FAQPage")
    assert "will offer" in json.dumps(faq)
    live = build(tmp_path, name="live", sessions=[{"id": "sleep-10min", "goal": "sleep", "minutes": 10,
                                                   "file": "sleep-10min.mp3"}])
    assert "you can play on the site" in read(live, "llms.txt")
    assert "will offer" not in json.dumps(next(b for b in json_ld(read(live, "index.html")) if b["@type"] == "FAQPage"))


# Termos que entregam a receita ou são jargão de produção: nunca no texto público (títulos do tracker ficam de fora).
PUBLIC_COPY_BANNED = re.compile(
    r"\b(lufs|dbtp|true peak|bpm|hertz|noise bed|cama de ruído|pads?|drone|zumbido|synthesi[sz]ed|"
    r"sintetizad[oa]s?|código|by code|made by code)\b", re.IGNORECASE)


@pytest.mark.parametrize("page", PAGES + ["llms.txt"])
def test_public_copy_has_no_recipe_details_or_production_jargon(site, page):
    from relsite import catalog
    links = site.parent / "titles_links.json"
    links.write_text("{}", encoding="utf-8")
    text = visible_text(read(site, page)) if page.endswith(".html") else read(site, page)
    for album in catalog.load_albums(TRACKER, links):
        text = text.replace(album.title, " ")
        for tr in album.tracks:
            text = text.replace(tr.title, " ")
    if page.endswith(".html"):
        for block in json_ld(read(site, page)):
            text += " " + " ".join(strings_in(block))
    assert PUBLIC_COPY_BANNED.findall(text) == []


@pytest.mark.parametrize("page", ["index.html", "pt/index.html"])
def test_home_leads_to_the_youtube_channel_and_to_each_playlist(site, page):
    h = read(site, page)
    hero = h[h.index('id="top"'):h.index('id="listen"')]
    assert catalog.YT_CHANNEL in hero
    ui = json.loads(re.search(r'id="ui-text">(.*?)</script>', h, re.S).group(1))
    assert ui["yt"][""]["href"] == catalog.YT_CHANNEL
    for goal, url in catalog.YT_PLAYLISTS.items():
        assert ui["yt"][goal]["href"] == url
        assert "{" not in ui["yt"][goal]["text"] + ui["yt"][goal]["ended"]
        album = re.search(rf'<article class="album" data-goal="{goal}">.*?</article>', h, re.S).group(0)
        assert f'href="{url}"' in album


@pytest.mark.parametrize("page", PAGES)
def test_every_page_links_to_the_channel_in_the_top_bar_and_the_footer(site, page):
    h = read(site, page)
    assert f'href="{catalog.YT_CHANNEL}"' in h[h.index('class="topbar"'):h.index("</header>")]
    assert f'href="{catalog.YT_SUBSCRIBE}"' in h[h.index('class="foot"'):]
