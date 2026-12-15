#!/usr/bin/env python3
"""Rebuild the home page, the glass navigation on every page, sitemap.xml and robots.txt.
Run after adding or changing a page:  python3 site/build_index.py

New page checklist: add its slug to CATEGORY (else it shows under "Other") and its YouTube ID to RELEASES."""
import hashlib, html, json, pathlib, re
from hero_svg import hero_svg

SITE = pathlib.Path(__file__).resolve().parent
DOMAIN = "https://schematicalive.com"
CHANNEL = "https://www.youtube.com/@SchematicAlive"

# Filter groups, in the order the chips show. Add a new group here and tag pages with it.
CATEGORIES = [("cars", "Cars"), ("household", "Household"), ("gadgets", "Gadgets"), ("other", "Other")]
CATEGORY = {
    **{s: "cars" for s in ("car-intro", "starting", "engine", "valves", "fuel-injection", "ignition", "turbo",
                           "exhaust", "cooling", "oil", "clutch", "gearbox", "differential", "brakes", "steering",
                           "suspension", "car-together", "tesla-wall", "tesla-fly", "tesla-launch")},
    **{s: "household" for s in ("key-and-lock", "edison-bulb", "led-bulb", "air-fryer", "air-cooler",
                                "air-conditioner", "washing-machine", "fridge", "vacuum-cleaner", "lighter")},
    **{s: "gadgets" for s in ("magsafe-charging", "wifi-router", "wireless-earphones", "headphone-dac",
                              "microphone-adc", "smart-glasses", "foldable-screen", "solid-state-battery",
                              "hearing-aid", "automatic-watch")},
    **{s: "other" for s in ("steam-locomotive", "rocket-engine")},
}

# YouTube publish time (GMT+6, the channel's Studio time), read from Studio on 2026-12-15.
# Same-day uploads keep Studio's order through the minutes.
RELEASES = {
    "JO3mDQUjP7U": "2026-12-28T23:00",
    "XNH3dTPAqxg": "2026-11-25T12:00", "LcvqI1PM55Y": "2026-11-25T12:01", "52zkXxgZg5w": "2026-11-25T12:02",
    "lshbeR0ziwM": "2026-11-25T12:03", "P5QlsvrbyXA": "2026-11-25T12:04", "BVDiNkK-3Sg": "2026-11-25T12:05",
    "wvN5kBEjQw8": "2026-11-25T12:06", "bb9Uu0xazXI": "2026-11-25T12:07", "gQGakfsYLQ0": "2026-11-26T12:00",
    "k892FEHaDZ8": "2026-11-26T12:01", "bP0dY9foWzA": "2026-11-27T12:00", "uxI_NFOhIMc": "2026-11-28T23:00",
    "esHnp5aKzXU": "2026-11-29T23:30", "JcnbfPOwlZU": "2026-11-30T23:00", "q1_48Z5odYU": "2026-12-01T23:00",
    "HTJF7CXIzjg": "2026-12-02T23:00", "OlFFngyiPTQ": "2026-12-03T23:00", "H_QLf-KiFqI": "2026-12-04T23:00",
    "FVouknnaCeE": "2026-12-05T23:00", "oqTDSPbD0T0": "2026-12-06T23:00", "FFMrf92JDzg": "2026-12-07T23:00",
    "6oDV2I1EdjM": "2026-12-08T23:00", "GRMYF4vjGfk": "2026-12-09T23:00", "IYnsCoaR_yY": "2026-12-10T23:00",
    "7bW9lySFfNQ": "2026-12-11T23:00", "5szYLl_M6BU": "2026-12-12T23:00", "ouHLuXWisx8": "2026-12-14T00:00",
    "ynLOBmp9ovw": "2026-12-14T23:00", "xfU2CkWV8j0": "2026-12-15T23:00", "RuxpD23HR1I": "2026-12-16T23:00",
    "MBSIssxQm-g": "2026-12-17T23:00", "kMfKCzsYfHQ": "2026-12-18T23:00", "3dJTq0A_Qpo": "2026-12-19T23:00",
    "HIrrNAzf0Cs": "2026-12-20T23:00", "BAjrADk4FZg": "2026-12-21T23:00", "dtzlHWxQyWI": "2026-12-22T23:00",
    "VEYA_lGR-OU": "2026-12-23T23:00", "VYDLCWLdvbY": "2026-12-24T23:00", "DTzMLEpZgF8": "2026-12-25T23:00",
    "Zc_oEjiVLF8": "2026-12-26T23:00", "gJmNobIluU8": "2026-12-27T23:00",
}

# cache-busting: every page links assets as name.ext?v=<hash of the file>, so a deploy is seen at once
def _ver(name):
    return hashlib.md5((SITE / "assets" / name).read_bytes()).hexdigest()[:8]


ASSET_RE = re.compile(r'(assets/)(engine\.js|style\.css|home\.css|hero\.js|catalog\.js)(\?v=\w+)?')


def versioned(text):
    return ASSET_RE.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={_ver(m.group(2))}", text)


YT_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5'
           'A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12 31 31 0 0 0 1 16.8a3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1'
           ' 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8z"/><path fill="#E63027" d="M9.7 15.1V8.9L15.5 12z"/></svg>')


def nav(root):
    """root: '' on the home page, '../' on an episode page."""
    cats = "".join(f'<a class="cat" href="{root}?cat={k}#machines">{n}</a>' for k, n in CATEGORIES[:3])
    return (f'<!--nav--><nav class="glass-nav" aria-label="Site">'
            f'<a class="home-link" href="{root or "./"}"><img src="{root}assets/logo-gear.png" alt="" width="34" height="34">'
            f'<span>Schematic Alive</span></a>'
            f'<div class="links"><a href="{root}#machines">All machines</a>{cats}'
            f'<a class="yt" href="{CHANNEL}" target="_blank" rel="noopener">{YT_ICON}YouTube</a></div></nav><!--/nav-->')


# ---- read every page ----
pages = []
for f in sorted(SITE.glob("*/index.html")):
    s = f.read_text(encoding="utf-8")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    if not h1:
        continue
    slug = f.parent.name
    sub = re.search(r'"name":\s*"(.*?)"', s)
    vid = re.search(r"video:\s*\{\s*id:\s*'([A-Za-z0-9_-]{11})'", s)
    vid = vid.group(1) if vid else ""
    pages.append({"slug": slug, "title": html.unescape(h1.group(1).strip()),
                  "sub": html.unescape(sub.group(1)) if sub else "", "cat": CATEGORY.get(slug, "other"),
                  "date": RELEASES.get(vid, ""), "id": vid})

    # glass navigation on the episode page (replaces the old small brand link)
    s2 = re.sub(r"<!--nav-->.*?<!--/nav-->\n?", "", s, flags=re.S)
    s2 = re.sub(r'\s*<a class="brand" href="\.\./">Schematic Alive</a>', "", s2)
    if 'assets/home.css' not in s2:
        s2 = s2.replace('<link rel="stylesheet" href="../assets/style.css">',
                        '<link rel="stylesheet" href="../assets/style.css">\n<link rel="stylesheet" href="../assets/home.css">')
    s2 = s2.replace("<body>\n", "<body>\n" + nav("../") + "\n", 1)
    s2 = versioned(s2)
    if s2 != s:
        f.write_text(s2, encoding="utf-8")

missing = [p["slug"] for p in pages if not p["date"]]
if missing:
    print("no release date for:", ", ".join(missing))

counts = {k: sum(p["cat"] == k for p in pages) for k, _ in CATEGORIES}
chips = (f'<button class="chip" data-cat="all" aria-pressed="true">All<span class="n">{len(pages)}</span></button>'
         + "".join(f'<button class="chip" data-cat="{k}" aria-pressed="false">{n}<span class="n">{counts[k]}</span></button>'
                   for k, n in CATEGORIES if counts[k]))


# static cards too (search engines and no-JS visitors see every page); the script re-renders them
def card(p):
    return (f'<a class="card" href="{p["slug"]}/"><img src="{p["slug"]}/poster.jpg" alt="" loading="lazy">'
            f'<b>{html.escape(p["title"])}</b><span class="sub">{html.escape(p["sub"])}</span></a>')


items = sorted(pages, key=lambda p: p["date"], reverse=True)
data = json.dumps({"pages": pages, "cats": dict(CATEGORIES)}, ensure_ascii=False, separators=(",", ":"))

out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Schematic Alive: how things work, drawn to life</title>
<meta name="description" content="Build machines part by part, press Run, and watch how they work with narrated animated videos: car engines, brakes, steering, watches, fridges, rockets and more.">
<link rel="canonical" href="{DOMAIN}/">
<meta property="og:title" content="Schematic Alive: how things work, drawn to life">
<meta property="og:description" content="Take a machine apart, build it back, press Run and watch how it works.">
<meta property="og:image" content="{DOMAIN}/assets/logo-sketch.png">
<link rel="icon" href="assets/logo-gear.png">
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/home.css">
</head>
<body>
{nav("")}
<section class="hero">
  <h1 style="margin:0"><img class="wordmark" src="assets/logo-sketch.png" alt="Schematic Alive" width="592" height="180"></h1>
  <p class="tagline halo">How things work, drawn to life.</p>
  <div class="stage">
    {hero_svg()}
  </div>
  <div class="cta">
    <a class="go" href="#machines">Explore {len(pages)} machines</a>
    <button id="hero-toggle" type="button" aria-pressed="false">Take it apart</button>
  </div>
  <p class="note halo">Pick any part of the car to open its page: build it, press Run, watch the video.</p>
</section>

<section class="catalog" id="machines">
  <h2 class="halo">The machines</h2>
  <div class="toolbar" role="search">
    <label class="search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="#000" stroke-width="2.4"/><path d="M15.5 15.5L21 21" stroke="#000" stroke-width="2.4" stroke-linecap="round"/></svg>
      <input id="q" type="search" placeholder="Search: engine, watch, light…" autocomplete="off" aria-label="Search machines"></label>
    <div class="chips" role="group" aria-label="Filter by group">{chips}</div>
    <label class="sort">Sort
      <select id="sort" aria-label="Sort">
        <option value="new">Newest first</option>
        <option value="old">Oldest first</option>
        <option value="az">A to Z</option>
        <option value="za">Z to A</option>
      </select></label>
  </div>
  <p class="count" id="count" aria-live="polite"></p>
  <div class="cards" id="cards">
{chr(10).join(card(p) for p in items)}
  </div>
</section>

<footer class="site-foot">Every page is built from a narrated Schematic Alive video. <a href="{CHANNEL}" target="_blank" rel="noopener">Subscribe on YouTube</a></footer>

<script id="catalog-data" type="application/json">{data}</script>
<script src="assets/catalog.js" defer></script>
<script src="assets/hero.js" defer></script>
</body>
</html>
"""
(SITE / "index.html").write_text(versioned(out), encoding="utf-8")
print(f"{len(pages)} pages listed, nav on every page")

# sitemap + robots
urls = [f"{DOMAIN}/"] + [f"{DOMAIN}/{p['slug']}/" for p in pages]
(SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print(f"sitemap: {len(urls)} urls")
