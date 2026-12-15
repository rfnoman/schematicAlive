# Schematic Alive interactive site: how to make an episode page

Each page: the machine's parts lie in a tray, the visitor drags them into dashed outlines, presses **Run**, and the drawing animates **in sync with the narrated YouTube Short** embedded beside it. The step list jumps both to each narration line.

- Engine (shared, do not edit when making a page): `assets/engine.js`, `assets/style.css`
- Reference pages to copy: `brakes/index.html` (sliding parts, fluid, gauge) and `steering/index.html` (rotating parts, linkage solved per frame, turn-it-yourself interaction)
- Home page (`index.html`), the glass nav on every page, `sitemap.xml` and `robots.txt` are all written by `python3 build_index.py`. Don't edit them by hand.
  - New page: add its slug to `CATEGORY` (filter group; unknown slugs fall under Other) and its YouTube ID with the Studio publish time (GMT+6) to `RELEASES` in `site_data.py`. A new filter group goes in `CATEGORIES`. Site name, domain, channel and home-page text are in `C` there too.
  - `build_index.py` and the assets except `hero.js` are a shared kit, identical on the Equation Alive and Matter Alive sites (`../../equationAlive/site`, `../../matterAlive/site`): copy a changed kit file to both and rebuild them.
  - Videos with a future date show "Coming <date>" on their card until that time passes; no rebuild needed.
  - The hero (exploded car) is drawn in `hero_svg.py`; each part's `data-x/data-y` is how far it flies apart, and its link is its chapter page. Animation: `assets/hero.js`. Search, filter and sort: `assets/catalog.js`. Styles: `assets/home.css`.
  - Every page gets "Build it for me" (parts go in one at a time, each with its `hint` as the caption, so write hints that teach) and "Pull it apart" (back to the tray) from `assets/engine.js`; nothing to add per page.
  - Asset links carry `?v=<hash>` (added by build_index.py), so visitors get new scripts right after a deploy. Run build_index.py after editing any asset.
  - Search: each page's description and its long video (if any) live in `seo.py`; build_index.py writes the title, meta tags, structured data, og.jpg and the step-by-step text from it. See the site skill.
  - Unreleased videos: their pages stay closed (404 "Not out yet") until the RELEASES time, by `worker.js`, which build_index.py writes; the home card is blurred. Never edit worker.js by hand.
  - Deploy: commit and push to `main` (new or updated video pages: always, without asking) (GitHub rfnoman/schematicAlive); Cloudflare redeploys schematicalive.com in about a minute.
- Local server: `python3 -m http.server 8642 --directory site` (usually already running at http://localhost:8642)

## Rules

- **Only narrated videos** (with a voice). Latest version of the video, and it must have a YouTube ID.
- Look and colours follow `../.claude/rules/design.md`: white grid paper, black/gray line drawing, and colour **only** for focus: red `#E63027` = the one thing to watch (one red item per step), gold `#D4A017` = what supports it, green `#1F9D4C` = flow, motion or result. At most 3 coloured items at once. No other colours, no glow, no decoration.
- Captions are **exactly the narration** of the video, taken from its overlay file (see below), one caption page per step (two short pages may be joined). Labels are the video's step labels (title texts in the overlay).
- Technically correct and simple. Don't add facts the video doesn't say; it's fine to leave detail out.
- Context stays a gray line drawing (`ctx`, `ctx2` classes); only parts the steps are about are solid (`solid fill`) and take focus colours.

## Where the data is

For an episode folder `content/NNN-name/` (or a chapter `content/039-how-a-car-works/cNN-name/`):
- **Timings + captions + labels:** the overlay JSON from the final render, e.g. `tall/build/overlay.json` for chapters, or `build/overlay.json` / `remotion/overlay.json` (find it with `find content/NNN-name -name "overlay*.json"`; use the newest one that matches the latest export). `texts[]` has `kind` (title / caption / note), `text`, `from`, `to` in **frames at 30 fps** → seconds = frame / 30. The `voice` array lists the narration lines.
- Narration text: `voice/lines.json` (`text` = what is said).
- Which part is red/gold/green per scene: `storyboard.md` (P1/P2/P3 columns). What the machine is: `brief.md`, `script.md`.
- Thumbnail for the poster: the latest `export/*-thumbnail*.png` → convert with `sips -s format jpeg -s formatOptions 80 -Z 720 <png> --out <slug>/poster.jpg`.
- Frames to see how the video draws it: `export/*-frames.jpg` contact sheets (Read them).

## Page anatomy (see the two reference pages)

1. `<head>`: title "How X Works: build it, run it | Schematic Alive", meta description, VideoObject JSON-LD (name = YouTube title, embedUrl/contentUrl with the ID, duration). No uploadDate unless known.
2. `<header>`: `<h1>` = the video's opening title, tagline. (The glass nav above it is added by `build_index.py`.)
3. SVG `viewBox="0 0 1000 1100"`: machine area in y 40–660, the tray `#tray` (rect y 690–1080) for the parts, `#context` (fixed drawing), `#ghosts` (empty, engine fills it), `#parts` (one `<g id>` per draggable part, **drawn around its own origin**), optional `#over` layer for see-through housings.
4. **4–6 draggable parts**: the key parts the narration names. Each needs a `name` (shown in a small label beside the pointer on hover and while dragging, e.g. `name: 'Caliper piston'`), a `start` in the tray (not overlapping each other or the "PARTS" label at (44,726)) and a `hint` for a wrong drop. `slots`: `{ name: { x, y, accepts:[ids], mirror? } }`. Identical parts (two pads, two tie rods) share slots via `accepts`.
5. `builtViewBox`: the viewBox once built (tray hidden), e.g. `'0 20 1000 650'`.
6. `video: { id, start, end, poster }`: start = first step's time; end = a little before the video ends.
7. `steps`: `{ t, name, label, caption, focus:{ key: 'red'|'gold'|'green' } }`. `focus` keys match `data-f="key"` attributes; elements to colour inside them have class `fill` (or `fluid` / `fluid-line` for liquids, which then take the colour).
8. `outro`: label + caption shown when it ends (invite to Run again / try it; if the Short ends with a "full video" teaser, repeat it and link the full video).
9. `animate(t, dt, mode)`: pure function of the **video time** t (seconds). Use `sm(t, a, b)` ramps so seeking anywhere works. Move placed parts with `cfg.moveSlot(slot, dx, dy, rotDeg)`; move context elements via setAttribute. `mode` is 'build' | 'ready' | 'running' | 'done'. Keep motion physically right (gears mesh at the right ratio, linkages keep their lengths, liquids are smooth shapes, never dots).
10. Optional interaction after it's built (like turning the steering wheel): listen on the svg yourself when mode is 'ready' or 'done'.

## Testing (required for every page)

- `node --check` won't parse HTML: copy the inline script to a scratch .js and `node --check` it.
- Headless screenshots. `?at=SECONDS` builds the machine and freezes it at that video time:
  `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --window-size=1200,900 --virtual-time-budget=3000 --screenshot=/path/shot.png "http://localhost:8642/<slug>/?at=12"`
  Also take one without `?at` (the build view with the tray) and one at `--window-size=390,1400` (phone). Read the screenshots and fix overlaps, misplaced parts, wrong colours, parts that don't line up when built.
- Check one shot per step. Every part must sit exactly in its outline when built and must not overlap the tray label or other parts in the tray.
