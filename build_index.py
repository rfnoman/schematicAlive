#!/usr/bin/env python3
"""Rebuild the home page, the glass navigation on every page, sitemap.xml and robots.txt.
Run after adding or changing a page:  python3 site/build_index.py

New page checklist: add its slug to CATEGORY (else it shows under "Other"), its YouTube ID to RELEASES,
its search description to seo.DESC and, for a chapter Short of a long video, its slug to seo.FULL."""
import datetime, hashlib, html, json, pathlib, re, subprocess
from hero_svg import hero_svg
from seo import DESC, LONG, FULL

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


# ---------------- search (SEO) ----------------
NOW = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=6)))
LD_RE = re.compile(r'\s*<script type="application/ld\+json">.*?</script>', re.S)
SEO_RE = re.compile(r'<!--seo-->.*?<!--/seo-->\n?', re.S)
EXPLAIN_RE = re.compile(r'\n<!--explain-->.*?<!--/explain-->\n', re.S)
FULL_RE = re.compile(r'\n\s*<!--full-->.*?<!--/full-->', re.S)
ORG = {"@type": "Organization", "name": "Schematic Alive", "url": DOMAIN + "/",
       "logo": DOMAIN + "/assets/logo-gear.png", "sameAs": [CHANNEL]}


def released(date):
    if not date:
        return False
    return datetime.datetime.fromisoformat(date + ":00+06:00") <= NOW


def _js_str(raw):
    raw = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), raw)
    return raw.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")


def page_steps(s):
    out = []
    for m in re.finditer(r"\{\s*t:\s*([\d.]+),[^{}]*?label:\s*'((?:[^'\\]|\\.)*)',\s*caption:\s*'((?:[^'\\]|\\.)*)'", s):
        out.append((float(m.group(1)), _js_str(m.group(2)), _js_str(m.group(3))))
    return out


def og_image(slug):
    """1200x630 share / search image: the video's thumbnail on the grid paper."""
    src, dst = SITE / slug / "poster.jpg", SITE / slug / "og.jpg"
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex",
                    "color=white:s=1200x630,drawgrid=w=54:h=54:t=1:c=0xBFBFBF@0.35,"
                    "drawgrid=w=270:h=270:t=2:c=0xBFBFBF@0.7[bg];[0]scale=-1:630[p];[bg][p]overlay=(W-w)/2:0",
                    "-frames:v", "1", "-q:v", "3", str(dst)], check=True)


def seo_page(s, slug, vid, date):
    url = f"{DOMAIN}/{slug}/"
    old = {}
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        for node in d.get("@graph", [d]):
            if node.get("@type") == "VideoObject":
                old = node
    ex = re.search(r'<section class="explain" data-name="([^"]*)" data-duration="([^"]*)">.*?<p class="summary">(.*?)</p>', s, re.S)
    yt_name = html.unescape(ex.group(1)) if ex else old.get("name", "")
    duration = ex.group(2) if ex else old.get("duration", "")
    summary = html.unescape(ex.group(3)) if ex else old.get("description", "")
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    phrase = html.unescape(re.split(r":\s|\s\|", t.group(1))[0]).strip() if not ex else html.unescape(re.search(r'<h2>(.*?), step by step</h2>', s).group(1))
    desc = DESC.get(slug) or summary[:155]
    title = f"{phrase}: Animated, Step by Step | Schematic Alive"
    poster, og = f"{url}poster.jpg", f"{url}og.jpg"
    og_image(slug)
    long_id = FULL.get(slug)

    graph = [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc,
         "inLanguage": "en", "primaryImageOfPage": og, "isPartOf": {"@type": "WebSite", "name": "Schematic Alive", "url": DOMAIN + "/"},
         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Machines", "item": DOMAIN + "/"},
             {"@type": "ListItem", "position": 2, "name": phrase, "item": url}]}},
        {"@type": "LearningResource", "name": phrase, "description": summary, "url": url,
         "learningResourceType": "Interactive animation", "educationalLevel": "Beginner",
         "isAccessibleForFree": True, "publisher": ORG},
    ]
    if released(date):
        video = {"@type": "VideoObject", "name": yt_name, "description": summary,
                 "thumbnailUrl": [poster, og], "uploadDate": date + ":00+06:00", "duration": duration,
                 "embedUrl": f"https://www.youtube.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/shorts/{vid}",
                 "publisher": ORG}
        if long_id:
            video["isPartOf"] = {"@type": "VideoObject", "name": LONG[long_id], "url": f"https://youtu.be/{long_id}"}
        graph.append(video)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)

    e = html.escape
    head = (f'<!--seo-->\n<title>{e(title)}</title>\n'
            f'<meta name="description" content="{e(desc)}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta name="robots" content="max-image-preview:large, max-video-preview:-1">\n'
            f'<link rel="icon" href="../assets/logo-gear.png">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="Schematic Alive">\n'
            f'<meta property="og:title" content="{e(phrase)}: build it, run it, watch it">\n'
            f'<meta property="og:description" content="{e(desc)}">\n<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{og}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<script type="application/ld+json">\n{ld}\n</script>\n<!--/seo-->\n')
    s = SEO_RE.sub("", s)
    s = LD_RE.sub("", s)
    s = re.sub(r'<title>.*?</title>\n?', "", s, flags=re.S)
    s = re.sub(r'<meta name="description"[^>]*>\n?', "", s)
    s = s.replace('<meta name="viewport" content="width=device-width, initial-scale=1">\n',
                  '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + head, 1)

    # full-video link beside the Short
    s = FULL_RE.sub("", s)
    s = re.sub(r'\s*<a class="yt-link" href="https://youtu\.be/[^"]*"[^>]*>Full video[^<]*</a>', "", s)
    if long_id:
        link = (f'<!--full--><a class="yt-link full" href="https://youtu.be/{long_id}" target="_blank" rel="noopener">'
                f'Full video: {e(LONG[long_id])}</a><!--/full-->')
        s = re.sub(r'(<a class="yt-link" href="https://www\.youtube\.com/shorts/[^"]*"[^>]*>.*?</a>)', lambda m: m.group(1) + "\n    " + link, s, count=1, flags=re.S)

    # readable step-by-step text (search engines read this; so do people who scroll)
    merged = []
    for _, l, c in page_steps(s):
        if merged and merged[-1][0] == l:
            merged[-1][1] += " " + c
        else:
            merged.append([l, c])
    items = "\n".join(f"    <li><b>{e(l)}</b> {e(c)}</li>" for l, c in merged)
    more = (f'\n  <p>This page is one chapter of a longer video: <a href="https://youtu.be/{long_id}" target="_blank" rel="noopener">{e(LONG[long_id])}</a>.</p>'
            if long_id else "")
    explain = (f'<!--explain--><section class="explain" data-name="{e(yt_name)}" data-duration="{e(duration)}">\n'
               f'  <h2>{e(phrase)}, step by step</h2>\n  <p class="summary">{e(summary)}</p>\n  <ol>\n{items}\n  </ol>\n'
               f'  <p>Build it above, press Run, and the drawing moves with the narrated video: '
               f'<a href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">{e(yt_name)}</a>.</p>{more}\n'
               f'</section><!--/explain-->\n')
    s = EXPLAIN_RE.sub("", s)
    s = s.replace("</main>\n", "</main>\n\n" + explain, 1)
    return s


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
    s2 = seo_page(s2, slug, vid, RELEASES.get(vid, ""))
    if slug not in DESC:
        print("no search description (seo.DESC) for:", slug)
    s2 = versioned(s2)
    if s2 != s:
        f.write_text(s2, encoding="utf-8")
    pages[-1]["sub"] = html.unescape(re.search(r'<section class="explain" data-name="([^"]*)"', s2).group(1))

missing = [p["slug"] for p in pages if not p["date"]]
if missing:
    print("no release date for:", ", ".join(missing))

counts = {k: sum(p["cat"] == k for p in pages) for k, _ in CATEGORIES}
chips = (f'<button class="chip" data-cat="all" aria-pressed="true">All<span class="n">{len(pages)}</span></button>'
         + "".join(f'<button class="chip" data-cat="{k}" aria-pressed="false">{n}<span class="n">{counts[k]}</span></button>'
                   for k, n in CATEGORIES if counts[k]))


# static cards too (search engines and no-JS visitors see every page); the script re-renders them
def card(p):
    if not released(p["date"]):     # not out yet: blurred, no link (the Worker keeps the page closed)
        return (f'<div class="card locked"><span class="thumb"><img src="{p["slug"]}/poster.jpg" alt="" loading="lazy"></span>'
                f'<b>{html.escape(p["title"])}</b><span class="sub">Not out yet</span></div>')
    return (f'<a class="card" href="{p["slug"]}/"><span class="thumb"><img src="{p["slug"]}/poster.jpg" alt="" loading="lazy"></span>'
            f'<b>{html.escape(p["title"])}</b><span class="sub">{html.escape(p["sub"])}</span></a>')


items = sorted(pages, key=lambda p: p["date"], reverse=True)
data = json.dumps({"pages": pages, "cats": dict(CATEGORIES)}, ensure_ascii=False, separators=(",", ":"))

home_ld = json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "name": "Schematic Alive", "url": DOMAIN + "/", "description": "How things work, drawn to life."},
    ORG,
    {"@type": "ItemList", "name": "How things work: interactive machines", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{DOMAIN}/{p['slug']}/", "name": p["title"]}
        for i, p in enumerate([p for p in items if released(p["date"])])]},
]}, ensure_ascii=False)
if not (SITE / "assets" / "og-home.jpg").exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SITE / "assets" / "logo-sketch.png"), "-filter_complex",
                    "color=white:s=1200x630,drawgrid=w=54:h=54:t=1:c=0xBFBFBF@0.35,"
                    "drawgrid=w=270:h=270:t=2:c=0xBFBFBF@0.7[bg];[0]scale=1000:-1[l];[bg][l]overlay=(W-w)/2:(H-h)/2",
                    "-frames:v", "1", "-q:v", "3", str(SITE / "assets" / "og-home.jpg")], check=True)

out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How Things Work, Animated: Build Real Machines and Run Them | Schematic Alive</title>
<meta name="description" content="How does a car engine, a fridge or a rocket really work? Take a machine apart, build it back part by part, press Run and watch it come alive.">
<link rel="canonical" href="{DOMAIN}/">
<meta name="robots" content="max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Schematic Alive">
<meta property="og:title" content="Schematic Alive: how things work, drawn to life">
<meta property="og:description" content="Take a machine apart, build it back, press Run and watch how it works, with narrated animated videos.">
<meta property="og:url" content="{DOMAIN}/">
<meta property="og:image" content="{DOMAIN}/assets/og-home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{home_ld}</script>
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
def _x(t):
    return html.escape(t, quote=False)


entries = [f"  <url><loc>{DOMAIN}/</loc></url>\n"]
for p in pages:
    if not released(p["date"]):     # closed until its video is out
        continue
    loc = f"{DOMAIN}/{p['slug']}/"
    vid_xml = ""
    if released(p["date"]):
        vid_xml = (f"<video:video><video:thumbnail_loc>{loc}poster.jpg</video:thumbnail_loc>"
                   f"<video:title>{_x(p['sub'] or p['title'])}</video:title>"
                   f"<video:description>{_x(DESC.get(p['slug'], p['title']))}</video:description>"
                   f"<video:player_loc>https://www.youtube.com/embed/{p['id']}</video:player_loc>"
                   f"<video:publication_date>{p['date']}:00+06:00</video:publication_date></video:video>")
    entries.append(f"  <url><loc>{loc}</loc><image:image><image:loc>{loc}og.jpg</image:loc></image:image>{vid_xml}</url>\n")
(SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                  'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1" '
                                  'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
                                  + "".join(entries) + "</urlset>\n", encoding="utf-8")
urls = entries
(SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print(f"sitemap: {len(urls)} urls")


# ---- Cloudflare Worker: pages stay closed (404 "not out yet") until their video's release time ----
closed = {p["slug"]: p["date"] + ":00+06:00" for p in pages if p["date"] and not released(p["date"])}
upcoming = {p["slug"]: p["date"] + ":00+06:00" for p in pages if p["date"]}
WORKER = """// Written by build_index.py: do not edit by hand.
// Each page opens at its YouTube release time (GMT+6). Before that the page and its files answer 404,
// except poster.jpg, which the home page shows blurred.
const RELEASE = %s;
const TITLE = %s;

function closedPage(slug, t) {
  const day = new Date(t).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'Asia/Dhaka' });
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Coming soon | Schematic Alive</title><link rel="icon" href="/assets/logo-gear.png">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:#000;
background:#fff linear-gradient(rgba(191,191,191,.45) 2px,transparent 2px) 0 0/270px 270px,linear-gradient(90deg,rgba(191,191,191,.45) 2px,transparent 2px) 0 0/270px 270px,
linear-gradient(rgba(191,191,191,.2) 1px,transparent 1px) 0 0/54px 54px,linear-gradient(90deg,rgba(191,191,191,.2) 1px,transparent 1px) 0 0/54px 54px}
main{text-align:center;padding:24px;max-width:560px}img{width:64px}h1{font-size:40px;margin:12px 0 8px}p{font-size:20px;line-height:1.4}
a{display:inline-block;margin-top:12px;padding:12px 20px;border:2px solid #000;border-radius:10px;color:#000;font-weight:700;text-decoration:none}</style></head>
<body><main><img src="/assets/logo-gear.png" alt=""><h1>Not out yet</h1><p>${TITLE[slug] || 'This machine'} comes out on ${day}. Come back then to build it and run it.</p>
<a href="/#machines">See the machines that are out</a></main></body></html>`;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\\/([a-z0-9-]+)(\\/|$)/);
    if (m && RELEASE[m[1]] && Date.now() < Date.parse(RELEASE[m[1]]) && !url.pathname.endsWith('/poster.jpg')) {
      return new Response(closedPage(m[1], RELEASE[m[1]]), { status: 404,
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
    }
    return env.ASSETS.fetch(request);
  },
};
""" % (json.dumps(upcoming, indent=1), json.dumps({p["slug"]: p["title"] for p in pages}, ensure_ascii=False))
(SITE / "worker.js").write_text(WORKER, encoding="utf-8")
print(f"worker: {len(closed)} pages closed until release")
