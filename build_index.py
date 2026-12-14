#!/usr/bin/env python3
"""Rebuild site/index.html from the episode folders: python3 site/build_index.py"""
import html, pathlib, re

SITE = pathlib.Path(__file__).resolve().parent
GROUPS = [
    ("Inside a car", ["car-intro", "starting", "engine", "valves", "fuel-injection", "ignition", "turbo", "exhaust",
                      "cooling", "oil", "clutch", "gearbox", "differential", "brakes", "steering", "suspension", "car-together"]),
    ("Tesla Roadster", ["tesla-wall", "tesla-fly", "tesla-launch"]),
]

pages = {}
for f in sorted(SITE.glob("*/index.html")):
    s = f.read_text(encoding="utf-8")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    yt = re.search(r'"name":\s*"(.*?)"', s)
    if not h1:
        continue
    pages[f.parent.name] = (html.unescape(h1.group(1).strip()), yt.group(1) if yt else "")

used = set()
sections = []
for title, order in GROUPS:
    slugs = [s for s in order if s in pages]
    used.update(slugs)
    if slugs:
        sections.append((title, slugs))
rest = sorted((s for s in pages if s not in used), key=lambda s: pages[s][0])
if rest:
    sections.append(("Around the house and beyond", rest))

def card(slug):
    name, sub = pages[slug]
    return (f'<a class="card" href="{slug}/"><img src="{slug}/poster.jpg" alt="" loading="lazy">'
            f'<b>{html.escape(name)}</b><span>{html.escape(sub)}</span></a>')

body = "\n".join(
    f'<h2 class="halo">{html.escape(t)}</h2>\n<div class="cards">\n' + "\n".join(card(s) for s in slugs) + "\n</div>"
    for t, slugs in sections)

out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Schematic Alive: how things work, drawn to life</title>
<meta name="description" content="Build machines part by part, press Run, and watch how they work with narrated animated videos: car engines, brakes, steering, watches, fridges, rockets and more.">
<link rel="stylesheet" href="assets/style.css">
<style>
  .home {{ display: block; }}
  .home h2 {{ font-size: 26px; letter-spacing: .04em; text-transform: uppercase; margin: 34px 0 12px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 18px; }}
  .card {{ display: flex; flex-direction: column; gap: 4px; color: #000; text-decoration: none; background: rgba(255,255,255,.8); border: 2px solid #000; border-radius: 10px; padding: 8px; }}
  .card img {{ width: 100%; aspect-ratio: 9 / 16; object-fit: cover; border-radius: 6px; border: 1px solid #BFBFBF; }}
  .card b {{ font-size: 18px; }}
  .card span {{ font-size: 14px; color: #6E6E6E; }}
  .card:hover {{ border-color: #E63027; }}
</style>
</head>
<body>
<header>
  <h1 class="halo">Schematic Alive</h1>
  <p class="halo">How things work, drawn to life. Build each machine, press Run, then watch the video.</p>
</header>
<main class="home">
{body}
</main>
</body>
</html>
"""
(SITE / "index.html").write_text(out, encoding="utf-8")
print(f"{len(pages)} pages listed")

# sitemap + robots for https://schematicalive.com
DOMAIN = "https://schematicalive.com"
urls = [f"{DOMAIN}/"] + [f"{DOMAIN}/{d.name}/" for d in sorted(SITE.iterdir()) if (d / "index.html").exists() and d.name != "assets"]
(SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print(f"sitemap: {len(urls)} urls")
