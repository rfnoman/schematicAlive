"""The home page hero: a car drawn as a technical line drawing whose parts fly apart (exploded view)
and come back together. Each part links to its chapter page. Used by build_index.py.

Every part is a <g class="hp"> with data-x / data-y = how far it moves when the car is taken apart.
Coordinates: viewBox 0 0 1200 600, car facing right, ground at y = 500."""
import math

RW, FW, WY = 330, 870, 434          # rear / front wheel centre x, wheel centre y


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def circle(cx, cy, r, cls):
    return f'<circle class="{cls}" cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}"/>'


def ring_of(cx, cy, rr, n, r, cls, start=0):
    return "".join(circle(cx + rr * math.cos(start + 2 * math.pi * k / n),
                          cy + rr * math.sin(start + 2 * math.pi * k / n), r, cls) for k in range(n))


def wheel(cx, cy):
    tread = "".join(
        f'<line class="fine" x1="{_f(cx + 61 * math.cos(a))}" y1="{_f(cy + 61 * math.sin(a))}" '
        f'x2="{_f(cx + 66 * math.cos(a))}" y2="{_f(cy + 66 * math.sin(a))}"/>'
        for a in (2 * math.pi * k / 40 for k in range(40)))
    spokes = "".join(
        f'<path class="spoke" d="M{_f(cx + 12 * math.cos(a))},{_f(cy + 12 * math.sin(a))} '
        f'L{_f(cx + 38 * math.cos(a - .12))},{_f(cy + 38 * math.sin(a - .12))} '
        f'L{_f(cx + 38 * math.cos(a + .12))},{_f(cy + 38 * math.sin(a + .12))} Z"/>'
        for a in (2 * math.pi * k / 5 - math.pi / 2 for k in range(5)))
    return (f'<g class="spin" data-cx="{cx}" data-cy="{cy}">'
            + circle(cx, cy, 66, "tire") + tread + circle(cx, cy, 57, "fine side")
            + circle(cx, cy, 43, "rim") + circle(cx, cy, 39, "fine") + spokes
            + circle(cx, cy, 12, "solid") + ring_of(cx, cy, 7, 5, 1.6, "dot") + "</g>")


def spring(x, y1, y2, w=13, coils=7):
    pts, step = [], (y2 - y1) / (coils * 2)
    for k in range(coils * 2 + 1):
        pts.append(f"{_f(x + (w if k % 2 else -w))},{_f(y1 + k * step)}")
    return (f'<rect class="solid" x="{x - 5}" y="{y1 - 6}" width="10" height="{y2 - y1 + 12}" rx="3"/>'
            f'<polyline class="coil" points="{" ".join(pts)}"/>'
            f'<rect class="solid" x="{x - 16}" y="{y1 - 9}" width="32" height="6" rx="2"/>'
            f'<rect class="solid" x="{x - 16}" y="{y2 + 3}" width="32" height="6" rx="2"/>')


def tube(d, w=9):
    return f'<path class="tube" style="stroke-width:{w}" d="{d}"/><path class="tube-in" style="stroke-width:{w - 4}" d="{d}"/>'


def part(pid, name, href, dx, dy, body, rot=0, kind="", tag="up"):
    link = f' data-href="{href}"' if href else ""
    return (f'<g class="hp {kind}" id="p-{pid}" data-name="{name}"{link} data-x="{dx}" data-y="{dy}" data-r="{rot}" data-tag="{tag}"'
            f' tabindex="{0 if href else -1}" role="{"link" if href else "presentation"}"'
            f'{f" aria-label=\"{name}\"" if href else ""}>{body}</g>')


def hero_svg():
    P = []

    # ---- under the floor ----
    P.append(part("exhaust", "Exhaust", "exhaust/", 0, 74, tag="down", body=
        tube("M812,398 C806,424 790,432 760,432 L702,432")
        + '<rect class="solid" x="640" y="421" width="62" height="22" rx="10"/>'
        + "".join(f'<line class="fine" x1="{x}" y1="424" x2="{x}" y2="440"/>' for x in (654, 668, 682))
        + tube("M640,432 L506,432")
        + '<rect class="solid" x="414" y="418" width="92" height="28" rx="12"/>'
        + '<path class="fine" d="M426,425 H494 M426,439 H494"/>'
        + tube("M414,434 L196,436")
        + '<rect class="solid" x="186" y="429" width="16" height="14" rx="3"/>'))

    P.append(part("diff", "Differential", "differential/", 0, 46, tag="down", body=
        tube("M706,392 L358,428", 11)
        + '<rect class="solid" x="520" y="402" width="16" height="18" rx="3" transform="rotate(-6 528 411)"/>'
        + '<rect class="solid" x="690" y="384" width="16" height="18" rx="3" transform="rotate(-6 698 393)"/>'
        + circle(RW, WY, 27, "solid") + circle(RW, WY, 17, "fine") + ring_of(RW, WY, 22, 10, 1.8, "dot")
        + circle(RW, WY, 6, "solid")))

    # ---- cabin ----
    P.append(part("cabin", "Taking a car apart", "car-intro/", 0, -30, body=
        '<path class="solid" d="M462,372 L470,318 Q474,300 492,300 L536,300 Q548,302 546,316 L540,372 Z"/>'
        '<path class="solid" d="M452,372 L546,372 L548,392 L450,392 Z"/>'
        '<path class="solid" d="M606,372 L626,282 Q630,266 646,268 L664,272 Q676,276 672,290 L654,372 Z"/>'
        '<path class="solid" d="M598,372 L690,372 L694,392 L596,392 Z"/>'
        '<path class="fine" d="M474,330 H538 M480,350 H536 M630,300 L664,304 M626,322 L660,328"/>'))

    P.append(part("steering", "Steering", "steering/", 4, -10, body=
        tube("M712,276 L792,346", 8)
        + '<ellipse class="wheelring" cx="705" cy="270" rx="9" ry="31" transform="rotate(-28 705 270)"/>'
        + '<ellipse class="solid" cx="705" cy="270" rx="4" ry="9" transform="rotate(-28 705 270)"/>'
        + '<rect class="solid" x="786" y="340" width="20" height="14" rx="3"/>', rot=-8))

    # ---- driveline ----
    P.append(part("gearbox", "Gearbox", "gearbox/", -58, 14, tag="down", body=
        '<path class="solid" d="M700,344 L792,336 L792,400 L714,394 Q700,374 700,344 Z"/>'
        + "".join(f'<line class="fine" x1="{x}" y1="{345 - (x - 700) * .08:.1f}" x2="{x}" y2="{392 + (x - 714) * .08:.1f}"/>'
                  for x in (720, 738, 756, 774))
                + tube("M740,340 L728,300", 5) + circle(727, 296, 7, "solid")))

    P.append(part("clutch", "Clutch", "clutch/", -6, -58,
        '<ellipse class="solid" cx="801" cy="368" rx="8" ry="38"/>'
        '<ellipse class="fine" cx="801" cy="368" rx="5" ry="29"/>'
        '<ellipse class="solid" cx="801" cy="368" rx="3" ry="10"/>'))

    P.append(part("oil", "Oil", "oil/", 46, 52, tag="down", body=
        '<path class="solid" d="M816,404 L928,404 L920,426 L824,426 Z"/>'
        + circle(872, 426, 3.5, "solid")
        + '<path class="fine" d="M830,412 H914"/>'
        + '<rect class="solid" x="930" y="388" width="14" height="22" rx="4"/>'))

    P.append(part("engine", "Engine", "engine/", 46, -10, body=
        '<path class="solid" d="M808,340 L930,340 L936,404 L812,404 Z"/>'
        '<rect class="solid" x="810" y="320" width="122" height="20" rx="5"/>'
        + "".join(f'<line class="fine" x1="{x}" y1="323" x2="{x}" y2="337"/>' for x in range(822, 930, 12))
        + "".join(circle(x, 346, 2.4, "dot") for x in (818, 848, 878, 908, 924))
        + '<path class="fine" d="M816,362 H930 M818,382 H932 M820,396 H934"/>'
        + circle(948, 390, 14, "solid") + circle(948, 390, 5, "solid")
        + circle(950, 358, 9, "solid") + circle(950, 358, 3, "dot")
        + '<path class="belt" d="M944,377 L942,361 M961,392 L958,360"/>'))

    P.append(part("injection", "Fuel injection", "fuel-injection/", 64, -64, body=
        '<rect class="solid" x="814" y="350" width="112" height="8" rx="3"/>'
        + "".join(f'<rect class="solid" x="{x}" y="358" width="8" height="11" rx="2"/>' for x in (826, 854, 882, 910))
        + tube("M926,354 Q946,352 950,344", 5)))

    P.append(part("ignition", "Ignition", "ignition/", 12, -70, body=
        "".join(f'<rect class="solid" x="{x}" y="310" width="12" height="12" rx="3"/>'
                f'<rect class="solid" x="{x - 2}" y="306" width="16" height="6" rx="2"/>' for x in (820, 850, 880, 910))
        + '<path class="fine" d="M826,306 Q860,300 916,306"/>'))

    P.append(part("starting", "Starting", "starting/", 6, -42, body=
        '<rect class="solid" x="748" y="296" width="50" height="32" rx="4"/>'
        '<rect class="solid" x="756" y="290" width="9" height="7" rx="1.5"/>'
        '<rect class="solid" x="781" y="290" width="9" height="7" rx="1.5"/>'
        '<path class="fine" d="M756,312 H790 M773,304 V320"/>'))

    P.append(part("turbo", "Turbo", "turbo/", 110, -60, body=
        circle(962, 330, 16, "solid") + '<path class="fine" d="M962,330 m-10,0 a10,10 0 1,1 10,10 a6,6 0 1,1 -6,-6"/>'
        + circle(986, 330, 11, "solid") + circle(986, 330, 4, "dot")
        + '<rect class="solid" x="944" y="343" width="12" height="14" rx="3"/>'))

    P.append(part("cooling", "Cooling", "cooling/", 150, -24,
        '<rect class="solid" x="994" y="330" width="18" height="78" rx="3"/>'
        + "".join(f'<line class="fine" x1="997" y1="{y}" x2="1009" y2="{y}"/>' for y in range(338, 404, 6))
        + tube("M1000,332 Q986,316 932,324", 6)))

    P.append(part("suspension", "Suspension", "suspension/", 0, -66,
        spring(FW, 334, 392) + spring(RW, 330, 388)))

    P.append(part("brakes", "Brakes", "brakes/", 78, 18, tag="down", body=
        circle(FW, WY, 41, "solid") + circle(FW, WY, 19, "fine") + ring_of(FW, WY, 30, 14, 2, "dot")
        + '<path class="solid" d="M840,394 Q870,380 902,394 L896,408 Q870,398 846,408 Z"/>'))

    # ---- body shell ----
    body = (
        '<path class="shell" d="M182,432 L176,400 Q172,332 196,312 L214,302 L372,292 L440,232 Q456,220 482,219 '
        'L640,218 Q668,219 690,234 L800,296 L960,308 Q1018,316 1026,350 L1030,404 Q1032,428 1014,432 L954,432 '
        'A84,84 0 0 0 786,432 L414,432 A84,84 0 0 0 246,432 Z"/>'
        '<path class="glass" d="M452,294 L458,258 Q466,234 488,233 L558,233 L558,294 Z"/>'
        '<path class="glass" d="M574,233 L636,233 Q664,235 684,250 L742,294 L574,294 Z"/>'
        '<path class="fine" d="M566,236 V420 M756,300 L752,420 M436,294 L430,420 M232,340 L948,340"/>'
        '<path class="fine" d="M954,432 A84,84 0 0 0 786,432 M414,432 A84,84 0 0 0 246,432" transform="translate(0,-5)"/>'
        '<rect class="solid" x="590" y="352" width="22" height="6" rx="3"/><rect class="solid" x="772" y="352" width="22" height="6" rx="3"/>'
        '<path class="solid" d="M740,282 L766,280 L768,296 L746,298 Z"/>'
        '<path class="solid" d="M984,318 Q1014,322 1022,342 L992,342 Z"/>'
        '<path class="solid" d="M178,332 L200,320 L202,348 L178,352 Z"/>'
        '<path class="fine" d="M1006,384 H1028 M1008,394 H1030 M1008,404 H1030 M800,300 L812,320"/>'
        + circle(300, 318, 8, "fine")
        + '<path class="fine" d="M470,225 L640,224"/>'
        '<path class="fine" d="M260,424 L414,424 M786,424 L950,424"/>')
    P.append(part("body", "The whole car", "car-together/", 0, -205, body, kind="is-body", tag="in"))

    # ---- wheels (in front of the body) ----
    P.append(part("rwheel", "Wheel", "", -176, 42, wheel(RW, WY), kind="is-wheel"))
    P.append(part("fwheel", "Wheel", "", 176, 42, wheel(FW, WY), kind="is-wheel"))

    ground = ('<g class="ground"><ellipse class="shadow" cx="600" cy="502" rx="470" ry="12"/>'
              '<line class="ctx2" x1="40" y1="500" x2="1160" y2="500"/>'
              '<g class="streaks">' + "".join(
                  f'<line class="ctx2" x1="{x}" y1="{y}" x2="{x + w}" y2="{y}"/>'
                  for x, y, w in ((70, 522, 120), (300, 536, 90), (560, 520, 160), (860, 534, 110), (1010, 521, 90)))
              + "</g></g>")
    tag = ('<g id="hero-tag" class="tag" aria-hidden="true"><line class="leader" x1="0" y1="0" x2="0" y2="0"/>'
           '<circle class="leader-dot" r="4"/><g class="tag-box"><rect rx="13" height="30"/>'
           '<text y="20"></text></g></g>')
    return ('<svg id="hero-car" class="hero-car" viewBox="0 4 1200 556" role="img" '
            'aria-label="A car drawn as a technical drawing. Its parts fly apart and come back together. '
            'Pick a part to open its page.">' + ground + '<g id="parts">' + "".join(P) + "</g>" + tag + "</svg>")
