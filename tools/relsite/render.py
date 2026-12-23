"""Gerador das páginas do site (HTML estático, EN na raiz e PT-BR em /pt/).

`BASE` é a única constante de URL: trocar o domínio é mudar esta linha e rodar `tools/build.py`.
Todas as funções leem `BASE` na hora de uso (nada de valor-padrão congelado).
"""
from __future__ import annotations

import datetime
import html
import json
from pathlib import Path

from . import catalog
from .claims import DISCLAIMER
from .palettes import GOAL_ORDER, GOAL_PALETTES, hex_of
from .texts import CONTACT, DEVELOPER, T

BASE = "https://relakhz.werker.com.br"
REPO = Path(__file__).resolve().parents[2]
LANGS = ("en", "pt")
HL = {"en": "en", "pt": "pt-BR"}
PAGES = ("index", "about", "privacy")
BINAURAL = {"sleep": True, "calm": True, "focus": True, "nature": False}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
    "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
           "novembro", "dezembro"],
}


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def _file(lang: str, page: str) -> str:
    name = "index.html" if page == "index" else f"{page}.html"
    return name if lang == "en" else f"pt/{name}"


def _url(lang: str, page: str) -> str:
    return BASE + "/" + _file(lang, page).replace("index.html", "")


def _rel(lang: str) -> str:
    return "" if lang == "en" else "../"


def _other_lang_href(lang: str, page: str) -> str:
    name = "" if page == "index" else f"{page}.html"
    return (f"pt/{name}" if lang == "en" else f"../{name}") or "./"


def _date_text(lang: str, today: str) -> str:
    d = datetime.date.fromisoformat(today)
    month = MONTHS[lang][d.month - 1]
    return f"{month} {d.day}, {d.year}" if lang == "en" else f"{d.day} de {month} de {d.year}"


def _json_script(obj, extra_attrs: str) -> str:
    body = json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return f"<script {extra_attrs}>{body}</script>"


def _len(minutes: float, lang: str) -> str:
    m = int(round(minutes))
    if m >= 120 and m % 60 == 0:
        return f"{m // 60} h"
    return T[lang]["minutes"].format(n=m)


# ---------------------------------------------------------------------------- partes comuns

def head(lang: str, page: str, title: str, desc: str, ld: list) -> str:
    t, rel = T[lang], _rel(lang)
    url = _url(lang, page)
    alts = "".join(f'<link rel="alternate" hreflang="{hl}" href="{_url(l, page)}">\n'
                   for l, hl in HL.items())
    share = f"{BASE}/assets/share-{lang}.png"
    ld_html = "\n".join(_json_script(b, 'type="application/ld+json"') for b in ld)
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="{hex_of(GOAL_PALETTES['sleep']['top'])}">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
{alts}<link rel="alternate" hreflang="x-default" href="{_url('en', page)}">
<link rel="icon" href="{rel}assets/icon.png">
<link rel="apple-touch-icon" href="{rel}assets/icon.png">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Relakhz Studios">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(t['og'])}">
<meta property="og:image" content="{share}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc('Relakhz Studios: ' + t['og'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{share}">
<link rel="stylesheet" href="{rel}assets/goals.css">
<link rel="stylesheet" href="{rel}assets/style.css">
{ld_html}
</head>
"""


def topbar(lang: str, page: str) -> str:
    t = T[lang]
    nav = ""
    if page == "index":
        nav = (f'<a class="hide-sm" href="#listen">{esc(t["nav_listen"])}</a>'
               f'<a class="hide-sm" href="#catalog">{esc(t["nav_catalog"])}</a>'
               f'<a class="hide-sm" href="#how">{esc(t["nav_how"])}</a>'
               f'<a class="hide-sm" href="#faq">{esc(t["nav_faq"])}</a>')
    return f"""<a class="skip" href="#main">{esc(t['skip'])}</a>
<header class="topbar"><div class="in">
  <a class="brand" href="./">Relakhz</a>
  <nav aria-label="Main">{nav}<a class="yt-pill" rel="noopener" target="_blank" href="{catalog.YT_CHANNEL}">{esc(t["yt_nav"])}</a><a class="lang" href="{_other_lang_href(lang, page)}" hreflang="{HL['pt' if lang == 'en' else 'en']}" lang="{HL['pt' if lang == 'en' else 'en']}">{t['other_lang_short']}</a></nav>
</div></header>
"""


def footer(lang: str) -> str:
    t = T[lang]
    return f"""<footer class="foot"><div class="wrap">
  <p class="disclaimer">{esc(DISCLAIMER[lang])}</p>
  <p><a class="btn btn-yt" rel="noopener" target="_blank" href="{catalog.YT_SUBSCRIBE}">{esc(t['yt_subscribe'])}</a></p>
  <p class="links"><a href="./">{esc(t['footer_home'])}</a> · <a href="about.html">{esc(t['footer_about'])}</a> · <a href="privacy.html">{esc(t['footer_privacy'])}</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
  <p class="copy">© 2026 Relakhz Studios</p>
</div></footer>
"""


# ---------------------------------------------------------------------------- páginas

def _faq(lang: str, live: bool) -> list:
    """Perguntas do FAQ; sem sessões publicadas, a resposta sobre as sessões fala no futuro."""
    t = T[lang]
    faq = list(t["faq"])
    if not live:
        faq[3] = (faq[3][0], t["faq_sessions_soon"])
    return faq


def _ld(lang: str, page: str, live: bool = True) -> list:
    t = T[lang]
    blocks = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Relakhz Studios", "url": BASE + "/",
         "inLanguage": [HL[l] for l in LANGS]},
        {"@context": "https://schema.org", "@type": "MusicGroup", "name": "Relakhz Studios", "url": BASE + "/",
         "sameAs": [catalog.YT_CHANNEL], "description": t["desc"], "genre": ["Ambient", "Meditation", "Nature sounds"]},
    ]
    if page == "index":
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": HL[lang],
                       "mainEntity": [{"@type": "Question", "name": q,
                                       "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _faq(lang, live)]})
    return blocks


def _goal_buttons(lang: str) -> str:
    t = T[lang]
    out = []
    for g in GOAL_ORDER:
        out.append(f'<button type="button" class="goal" data-goal="{g}" data-binaural="{"true" if BINAURAL[g] else "false"}" '
                   f'aria-pressed="false"><span class="g-name">{esc(t["goal_names"][g])}</span>'
                   f'<span class="g-desc">{esc(t["goal_desc"][g])}</span></button>')
    return "\n    ".join(out)


def _yt_next(lang: str, albums: list) -> dict:
    """Convite para o YouTube abaixo do player: a playlist e a duração das faixas de cada objetivo."""
    t = T[lang]
    out = {"": {"href": catalog.YT_CHANNEL, "text": t["yt_next_any"], "ended": t["yt_next_any"]}}
    for a in albums:
        kw = {"goal": t["goal_names"][a.goal], "len": _len(a.tracks[0].stream_min, lang)}
        out[a.goal] = {"href": catalog.YT_PLAYLISTS[a.goal], "text": t["yt_next"].format(**kw),
                       "ended": t["yt_next_ended"].format(**kw)}
    return out


def _player(lang: str, sessions: list, albums: list) -> str:
    t = T[lang]
    rel = _rel(lang)
    state = "idle" if sessions else "soon"
    status = t["status"]["idle"] if sessions else t["status"]["soon"]
    if sessions:
        status = t["pick_goal"]
    disabled = "" if sessions else " disabled"
    data = [{"id": s.id, "goal": s.goal, "minutes": s.minutes, "file": f"{rel}assets/sessions/{s.file}",
             "bytes": s.bytes} for s in sessions]
    ui = {"status": t["status"], "play": t["play"], "pause": t["pause"], "left": t["left"],
          "minutes": t["minutes"], "pick_goal": t["pick_goal"], "title": t["name"],
          "yt": _yt_next(lang, albums)}
    return f"""<div id="player" data-state="{state}" class="player">
    <div id="durations" class="durations" role="group" aria-label="{esc(t['length'])}"></div>
    <div class="controls">
      <button type="button" id="play" class="play" aria-label="{esc(t['play'])}"{disabled}>
        <svg class="ic-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
        <svg class="ic-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>
      </button>
      <div class="readout"><span id="remaining" class="remaining">--:--</span> <span class="left">{esc(t['left'])}</span></div>
      <label class="vol"><span>{esc(t['volume'])}</span><input id="volume" type="range" min="0" max="1" step="0.01" value="0.7"></label>
    </div>
    <p id="phones" class="phones" hidden>{esc(t['phones'])}</p>
    <p id="status" class="status" role="status" aria-live="polite">{esc(status)}</p>
    <audio id="audio" preload="none"></audio>
    <div class="yt-next"><p id="yt-text">{esc(ui['yt']['']['text'])}</p>
      <a id="yt-link" class="btn btn-yt" rel="noopener" target="_blank" href="{catalog.YT_CHANNEL}">{esc(t['yt_next_btn'])}</a></div>
  </div>
  {_json_script(data, 'type="application/json" id="sessions-data"')}
  {_json_script(ui, 'type="application/json" id="ui-text"')}
  <noscript><p class="noscript">{esc(t['noscript'])}</p></noscript>"""


def _slot(lang: str, platform: str, url: str) -> str:
    t = T[lang]
    name = esc(t["platforms"][platform])
    if url:
        return f'<li><a rel="noopener" href="{esc(url)}" target="_blank">{name}</a></li>'
    return f'<li><span class="plat">{name}</span> <span class="soon">{esc(t["soon"])}</span></li>'


def _catalog(lang: str, albums: list) -> str:
    t = T[lang]
    out = []
    for a in albums:
        tracks = []
        for tr in a.tracks:
            slots = "".join(_slot(lang, p, tr.links[p]) for p in catalog.PLATFORMS)
            tracks.append(f'<li><span class="t-title">{esc(tr.title)}</span> '
                          f'<span class="t-min">{esc(_len(tr.stream_min, lang))}</span>'
                          f'<ul class="slots">{slots}</ul></li>')
        out.append(f'<article class="album" data-goal="{a.goal}"><h3>{esc(a.title)}</h3>'
                   f'<p class="goal-tag">{esc(t["goal_names"][a.goal])}</p><ol class="tracks">{"".join(tracks)}</ol>'
                   f'<a class="btn btn-yt" rel="noopener" target="_blank" href="{catalog.YT_PLAYLISTS[a.goal]}">'
                   f'{esc(t["yt_album"])}</a></article>')
    return "\n".join(out)


def page_index(lang: str, albums: list, sessions: list) -> str:
    t = T[lang]
    how = "".join(f"<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>" for h, p in t["how"])
    safety = "".join(f"<li>{esc(s)}</li>" for s in t["safety"])
    live = bool(sessions)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in _faq(lang, live))
    return head(lang, "index", t["title"], t["desc"], _ld(lang, "index", live)) + f"""<body>
{topbar(lang, "index")}<main id="main">
<section class="hero" id="top">
  <canvas id="field" aria-hidden="true"></canvas>
  <div class="wrap">
    <p class="kicker">{esc(t['kicker'])}</p>
    <h1>{esc(t['h1'])}</h1>
    <p class="sub">{esc(t['sub'] if live else t['sub_soon'])}</p>
    <p class="cta"><a class="btn btn-main" href="#listen">{esc(t['hero_listen'])}</a>
      <a class="btn btn-yt" rel="noopener" target="_blank" href="{catalog.YT_CHANNEL}">{esc(t['yt_hero'])}</a></p>
  </div>
</section>
<section class="block" id="listen"><div class="wrap">
  <h2>{esc(t['listen_h2'])}</h2>
  <div id="goals" class="goals" role="group" aria-label="{esc(t['goal_group'])}">
    {_goal_buttons(lang)}
  </div>
  {_player(lang, sessions, albums)}
</div></section>
<section class="block alt" id="catalog"><div class="wrap">
  <h2>{esc(t['catalog_h2'])}</h2>
  <p class="lead">{esc(t['catalog_lead'])}</p>
  <div class="albums">
{_catalog(lang, albums)}
  </div>
</div></section>
<section class="block" id="how"><div class="wrap">
  <h2>{esc(t['how_h2'])}</h2>
  <div class="cols">{how}</div>
</div></section>
<section class="block alt" id="safety"><div class="wrap">
  <h2>{esc(t['safety_h2'])}</h2>
  <ul class="plain">{safety}</ul>
</div></section>
<section class="block" id="faq"><div class="wrap">
  <h2>{esc(t['faq_h2'])}</h2>
  {faq}
</div></section>
<section class="block alt" id="contact"><div class="wrap">
  <h2>{esc(t['contact_h2'])}</h2>
  <p>{esc(t['contact_p'])} <a href="mailto:{CONTACT}">{CONTACT}</a></p>
</div></section>
</main>
{footer(lang)}<script type="module" src="{_rel(lang)}assets/player.js"></script>
</body>
</html>
"""


def _prose(lang: str, page: str, today: str) -> str:
    t = T[lang]
    key = "about" if page == "about" else "privacy"
    mail = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
    paras = "".join(f"<p>{esc(p).format(dev=esc(DEVELOPER), mail=mail, date=_date_text(lang, today))}</p>"
                    for p in t[f"{key}_p"])
    return head(lang, page, t[f"{key}_title"], t[f"{key}_desc"], _ld(lang, page)) + f"""<body>
{topbar(lang, page)}<main id="main">
<section class="block"><div class="wrap prose">
  <h1>{esc(t[f'{key}_h1'])}</h1>
  {paras}
</div></section>
</main>
{footer(lang)}</body>
</html>
"""


# ---------------------------------------------------------------------------- SEO e estilo

def sitemap(today: str) -> str:
    rows = []
    for page in PAGES:
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HL[l]}" href="{_url(l, page)}"/>' for l in LANGS)
            rows.append(f"  <url><loc>{_url(lang, page)}</loc><lastmod>{today}</lastmod>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


def robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n"


def llms_txt(live: bool = True) -> str:
    faq = "\n".join(f"- {q} {a}" for q, a in _faq("en", live))
    sessions_line = ("plus short web sessions (5 to 50 minutes) you can play on the site" if live
                     else "plus short web sessions (5 to 50 minutes) coming soon to the site")
    home_line = ("pick a goal and a length, play a short session, see the catalog" if live
                 else "the catalog; short web sessions are coming soon")
    return f"""# Relakhz Studios

> Audio label for sleep, meditation, focus and nature soundscapes: 20 full-length tracks in four albums, {sessions_line}. Created with digital audio engineering, with no generative-AI audio and no third-party samples. {DISCLAIMER['en']}

## Pages

- [Home (English)]({_url('en', 'index')}): {home_line}
- [Home (Portuguese)]({_url('pt', 'index')}): versao em portugues
- [About]({_url('en', 'about')}): the label and its developer
- [Privacy policy]({_url('en', 'privacy')}): no data collected
- [Sobre]({_url('pt', 'about')})
- [Politica de privacidade]({_url('pt', 'privacy')})

## YouTube

- [Channel]({catalog.YT_CHANNEL}): the 20 full-length tracks

## Frequently asked questions

{faq}

## Contact

{CONTACT} (developer: {DEVELOPER})
"""


def goals_css() -> str:
    def block(sel: str, p: dict) -> str:
        return sel + " { " + " ".join(f"--{k}: {hex_of(p[k])};" for k in
                                      ("top", "bottom", "glow", "wave", "title", "brand", "sub")) + " }\n"
    css = "/* gerado por tools/build.py a partir de relsite/palettes.py: não editar à mão */\n"
    css += block(":root", GOAL_PALETTES["sleep"])
    for g in GOAL_ORDER:
        css += block(f'[data-goal="{g}"]', GOAL_PALETTES[g])
    return css


def build_site(out_dir: Path, *, tracker_path: Path | None = None, links_path: Path | None = None,
               sessions_dir: Path | None = None, today: str | None = None,
               include_sessions: bool = True) -> list:
    out_dir = Path(out_dir)
    today = today or datetime.date.today().isoformat()
    albums = catalog.load_albums(tracker_path or catalog.default_tracker_path(),
                                 links_path or REPO / "data" / "links.json")
    sessions = (catalog.load_sessions(sessions_dir or REPO / "assets" / "sessions")
                if include_sessions else [])
    files = {}
    for lang in LANGS:
        files[_file(lang, "index")] = page_index(lang, albums, sessions)
        files[_file(lang, "about")] = _prose(lang, "about", today)
        files[_file(lang, "privacy")] = _prose(lang, "privacy", today)
    files["sitemap.xml"] = sitemap(today)
    files["robots.txt"] = robots()
    files["llms.txt"] = llms_txt(bool(sessions))
    files["assets/goals.css"] = goals_css()
    written = []
    for name, text in files.items():
        p = out_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        written.append(p)
    return written
