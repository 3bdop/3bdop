"""Pixel Studio: a cozy pixel-art developer room built from GitHub data."""
import datetime as dt
import math
import textwrap

import common
from common import MONO, esc, clip

U = 5  # one "pixel" in the room art

# Retro palette
INK = "#120e1f"
WALL = "#2a2140"
WALL_2 = "#30264a"
TRIM = "#1d1730"
FLOOR = "#4b3324"
FLOOR_2 = "#3f2a1d"
WOOD = "#8a5a3b"
WOOD_D = "#5d3a25"
WOOD_L = "#ad744d"
CREAM = "#f1e6c8"
DIM = "#9c90b8"
GREEN = "#7cf29a"
AMBER = "#ffcc66"
PINK = "#ff7aa8"
CYAN = "#6fe3ff"
PANEL = "#1b1630"
PANEL_B = "#f1e6c8"

BASE_STYLE = f"""
text{{font-family:{MONO};font-weight:700}}
.blink{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
"""


# --------------------------------------------------------------------------- helpers
def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def sprite(art, x, y, s, pal, extra=""):
    """Draw ASCII art: each char is a palette key, '.' is transparent. Runs are merged."""
    rows = [r for r in art.strip("\n").split("\n")]
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            c = row[i]
            if c == "." or c == " " or c not in pal:
                i += 1
                continue
            k = i
            while k < len(row) and row[k] == c:
                k += 1
            out.append(rect(x + i * s, y + j * s, (k - i) * s, s, pal[c]))
            i = k
    return f"<g{extra}>{''.join(out)}</g>"


def pbox(x, y, w, h, fill, border, u=4, shadow=None):
    """Pixel box with notched corners (and an optional drop shadow)."""
    parts = []
    if shadow:
        parts.append(_pbox_shape(x + u, y + u, w, h, shadow, shadow, u))
    parts.append(_pbox_shape(x, y, w, h, fill, border, u))
    return "".join(parts)


def _pbox_shape(x, y, w, h, fill, border, u):
    return "".join([
        rect(x + u, y + u, w - 2 * u, h - 2 * u, fill),
        rect(x + 2 * u, y, w - 4 * u, u, border),
        rect(x + 2 * u, y + h - u, w - 4 * u, u, border),
        rect(x, y + 2 * u, u, h - 4 * u, border),
        rect(x + w - u, y + 2 * u, u, h - 4 * u, border),
        rect(x + u, y + u, u, u, border),
        rect(x + w - 2 * u, y + u, u, u, border),
        rect(x + u, y + h - 2 * u, u, u, border),
        rect(x + w - 2 * u, y + h - 2 * u, u, u, border),
    ])


def text(x, y, s, size, fill, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def lum(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def snap(v, u=U):
    return int(round(v / u)) * u


# Sprites --------------------------------------------------------------------
CAT = """
.............d...d..
............dOd.dOd.
............dOOdOOd.
....ddddddd.dOOOOOOd
..ddOOSOOSOddOkOOkOd
.dOOOOSOOSOOdOOOpOOd
dOOOOOOOOOOOOdOOOOd.
dOOOOOOOOOOOOOddddd.
dOOOOOOOOOOOOOOOOOd.
.dddOOOOOOOOOOOOOd..
dOOOddddddddddddd...
.ddd................
"""
CAT_PAL = {"d": "#3a2216", "O": "#e8913f", "S": "#c46c22", "k": "#3a2216", "p": "#ff8fb1"}

SUN = """
....y....
.y..y..y.
..yYYYy..
..YYYYY..
yyYYYYYyy
..YYYYY..
..yYYYy..
.y..y..y.
....y....
"""
SUN_PAL = {"y": "#ffd35a", "Y": "#ffe89a"}

MOON = """
..mmmm.
.mmmm..
mmmm...
mmmm...
mmmm...
mmmmm..
.mmmmmm
..mmmm.
"""
MOON_PAL = {"m": "#f4ecc2"}

CLOUD = """
....wwww.....
..wwwwwwww...
.wwwwwwwwwww.
wwwwwwwwwwwww
.sssssssssss.
"""

PLANT = """
.....g.....g.
..g..gg...gg.
.gg...gG.gG..
..gG..gGgG..g
...gGgGGG..gG
.g..gGGGgGgG.
.gGg.gGGGG...
..gGGgGGg....
....gGGG.....
..ppppppppp..
..pPPPPPPPp..
...pPPPPPp...
...pPPPPPp...
....ppppp....
"""
PLANT_PAL = {"g": "#4caf50", "G": "#2e7d32", "p": "#8c3b25", "P": "#b5563a"}

MUG = """
.wwwww..
.wRRRw.w
.wRRRw.w
.wRRRww.
.wwwww..
"""
MUG_PAL = {"w": "#e8e2d0", "R": "#c0392b"}

STAR = """
....y....
...yyy...
...yYy...
yyyyYyyyy
.yyYYYyy.
..yyYyy..
..yy.yy..
.yy...yy.
"""
STAR_PAL = {"y": "#ffcc33", "Y": "#fff0a0"}

FLAME = """
...r.....
...rr....
..rrr.r..
.rrorrr..
.rooorrr.
rrooyoorr
rooyyyorr
rooyyyoor
.rooooor.
..rrrrr..
"""
FLAME_PAL = {"r": "#ff5a36", "o": "#ff9a2e", "y": "#ffe066"}

HEART = """
.rr...rr.
rrrr.rrrr
rrWrrrrrr
rrrrrrrrr
.rrrrrrr.
..rrrrr..
...rrr...
....r....
"""
HEART_PAL = {"r": "#ff4f79", "W": "#ffd0dc"}

COMMIT = """
...gggg...
..gg..gg..
.gg....gg.
ggg....ggg
ggg....ggg
.gg....gg.
..gg..gg..
...gggg...
"""
COMMIT_PAL = {"g": "#7cf29a"}

PR = """
cc....cc
cc....cc
.c....c.
.c....c.
.c...c..
.c..c...
.cc.....
cc......
cc......
"""
PR_PAL = {"c": "#6fe3ff"}

FOLDER = """
yyyy.....
yYYYyyyyy
yYYYYYYYy
yYYYYYYYy
yYYYYYYYy
yyyyyyyyy
"""
FOLDER_PAL = {"y": "#c98a2b", "Y": "#ffcc66"}

TROPHY = """
yyyyyyy
yYYYYYy
.yYYYy.
..yYy..
...y...
..yyy..
.yyyyy.
"""
TROPHY_PAL = {"y": "#d9a521", "Y": "#ffdf6b"}


# --------------------------------------------------------------------------- room
def _sky(data, x, y, w, h):
    wx = data["weather"]
    kind, day = wx.get("kind", "clear"), wx.get("is_day", True)
    r = common.rng("sky" + kind + str(day))
    if kind in ("storm",):
        bands = ["#2b2d3a", "#33364a", "#3b3f56", "#454a63"]
    elif kind in ("rain", "fog", "snow", "cloudy") and day:
        bands = ["#7f93ad", "#8ea1b8", "#9eb0c4", "#afbfd0"]
    elif day:
        bands = ["#4fa9f2", "#67b8f7", "#82c7fb", "#a3d8ff"]
    else:
        bands = ["#0c1030", "#121842", "#192152", "#212b63"]
    bh = h / len(bands)
    out = [rect(x, y + i * bh, w, math.ceil(bh), c) for i, c in enumerate(bands)]

    # stars at night (twinkle)
    if not day and kind in ("clear", "cloudy"):
        for i in range(16):
            sx, sy = snap(x + r.uniform(5, w - 10), 5), snap(y + r.uniform(5, h * 0.55), 5)
            d = r.uniform(0, 3)
            out.append(rect(sx, sy, 5, 5, "#fff6d0",
                            f' style="animation:tw 2.4s {d:.2f}s steps(2) infinite"'))

    # sun / moon
    if kind in ("clear", "cloudy"):
        if day:
            out.append(sprite(SUN, x + w - 70, y + 10, 5, SUN_PAL, ' class="sun"'))
        else:
            out.append(sprite(MOON, x + w - 60, y + 12, 5, MOON_PAL))

    # clouds
    cloud_col = {"storm": ("#5b5f74", "#45485a"), "rain": ("#c9d2de", "#9aa6b8"),
                 "snow": ("#eef2f7", "#c9d2de")}.get(kind, ("#f4f7ff", "#cdd7ee") if day else ("#59628f", "#434b75"))
    n_clouds = {"clear": 1, "cloudy": 3, "rain": 3, "storm": 3, "snow": 2, "fog": 0}.get(kind, 1)
    for i in range(n_clouds):
        cx = x + 10 + i * (w // max(n_clouds, 1)) + r.randint(-5, 10)
        cy = y + 15 + (i % 2) * 22
        pal = {"w": cloud_col[0], "s": cloud_col[1]}
        out.append(sprite(CLOUD, snap(cx), snap(cy), 5, pal,
                          f' style="animation:drift {14 + i * 5}s ease-in-out {-i * 4}s infinite alternate"'))

    # skyline at the bottom of the window
    bx = x
    lit = "#ffd66b" if not day else "#6b7ea3"
    while bx < x + w:
        bw = r.choice([15, 20, 25, 30])
        bhh = r.choice([30, 40, 45, 55, 65, 75])
        col = "#1a1c33" if not day else "#4c5a7c"
        out.append(rect(bx, y + h - bhh, bw, bhh, col))
        for wy in range(int(y + h - bhh + 5), int(y + h - 5), 10):
            for wxp in range(int(bx + 5), int(bx + bw - 4), 10):
                if r.random() < (0.45 if not day else 0.25):
                    out.append(rect(wxp, wy, 5, 5, lit))
        bx += bw
    # weather particles
    if kind in ("rain", "storm"):
        for i in range(26):
            px, py = snap(x + r.uniform(0, w - 5), 5), snap(y + r.uniform(0, h - 20), 5)
            out.append(rect(px, py, 2, 8, "#bcd7ff",
                            f' style="animation:fall .9s linear {-r.uniform(0, .9):.2f}s infinite"'))
    if kind == "snow":
        for i in range(24):
            px, py = snap(x + r.uniform(0, w - 5), 5), snap(y + r.uniform(0, h - 20), 5)
            out.append(rect(px, py, 5, 5, "#ffffff",
                            f' style="animation:snow 4s linear {-r.uniform(0, 4):.2f}s infinite"'))
    if kind == "fog":
        for i in range(4):
            out.append(rect(x - 20, y + 20 + i * 30, w + 40, 15, "#dfe5ee",
                            f' opacity=".45" style="animation:drift {10 + i * 3}s ease-in-out infinite alternate"'))
    if kind == "storm":
        out.append(rect(x, y, w, h, "#ffffff", ' opacity="0" style="animation:flash 6s steps(1) infinite"'))
    return "".join(out)


def _window(data):
    x, y, w, h = 55, 45, 190, 150  # sky area
    sky = _sky(data, x, y, w, h)
    parts = [
        '<clipPath id="win"><rect x="55" y="45" width="190" height="150"/></clipPath>',
        # curtains
        rect(25, 30, 30, 185, "#8e3b4f"), rect(30, 30, 5, 185, "#a5485e"), rect(45, 30, 5, 185, "#a5485e"),
        rect(245, 30, 30, 185, "#8e3b4f"), rect(250, 30, 5, 185, "#a5485e"), rect(265, 30, 5, 185, "#a5485e"),
        rect(20, 22, 260, 8, WOOD_D),  # rod
        rect(45, 35, 210, 170, WOOD_D),  # frame
        f'<g clip-path="url(#win)">{sky}</g>',
        rect(147, 45, 6, 150, WOOD_D), rect(55, 117, 190, 6, WOOD_D),  # muntins
        rect(55, 45, 190, 5, "#ffffff", ' opacity=".12"'),
        rect(35, 205, 230, 10, WOOD_L), rect(35, 215, 230, 5, WOOD_D),  # sill
    ]
    wx = data["weather"]
    label = wx.get("city") or ""
    if wx.get("temp_c") is not None:
        label += f" {wx['temp_c']}°C"
    kind = wx.get("kind", "clear")
    mood = {"clear": "clear night" if not wx.get("is_day", True) else "sunny",
            "cloudy": "cloudy", "fog": "foggy", "rain": "rainy", "snow": "snowing", "storm": "stormy"}.get(kind, kind)
    label = f"{label} · {mood}".upper()
    tw = len(label) * 7.2 + 24
    lx = 150 - tw / 2
    parts += [pbox(snap(lx, 2), 228, snap(tw, 2), 26, PANEL, AMBER, u=3),
              text(150, 245.5, label, 11, AMBER, "middle")]
    return "".join(parts)


def _monitor(data):
    x, y, w, h = 395, 85, 240, 155
    sx, sy, sw, sh = x + 12, y + 12, w - 24, h - 30
    commits = data.get("recent_commits") or []
    lines = []
    for c in commits[:8]:
        lines.append((c.get("sha", "")[:7], clip(c.get("message", ""), 27)))
    if not lines:
        lines = [("-------", "no commits yet")]
    lh = 14
    body = []
    for rep in range(2):  # duplicated for a seamless loop
        for i, (sha, msg) in enumerate(lines):
            yy = sy + 34 + (rep * len(lines) + i) * lh
            body.append(f'<text x="{sx + 8}" y="{yy}" font-size="10" fill="{GREEN}">'
                        f'<tspan fill="{AMBER}">{esc(sha)}</tspan> {esc(msg)}</text>')
    period = len(lines) * lh
    dur = len(lines) * 1.8
    scan = "".join(rect(sx, yy, sw, 1, "#000", ' opacity=".18"') for yy in range(sy, sy + sh, 3))
    return "".join([
        f'<style>@keyframes scroll{{to{{transform:translateY(-{period}px)}}}}'
        f'.scroll{{animation:scroll {dur:.1f}s linear infinite}}</style>',
        f'<clipPath id="scr"><rect x="{sx}" y="{sy + 22}" width="{sw}" height="{sh - 24}"/></clipPath>',
        pbox(x, y, w, h, "#3b3a52", "#23222f", u=5, shadow="#00000055"),
        rect(sx, sy, sw, sh, "#0b1a12"),
        rect(sx, sy, sw, 20, "#123222"),
        text(sx + 8, sy + 14, "~/3bdop $ git log", 10, CREAM),
        rect(sx + 116, sy + 6, 6, 10, GREEN, ' class="blink"'),
        f'<g clip-path="url(#scr)"><g class="scroll">{"".join(body)}</g></g>',
        scan,
        rect(sx, sy, sw, sh, GREEN, ' opacity=".05"'),
        rect(x + w - 22, y + h - 13, 6, 5, GREEN),  # power led
        rect(x + 100, y + h, 40, 12, "#23222f"), rect(x + 80, y + h + 10, 80, 6, "#23222f"),
    ])


def _bookshelf(data):
    x, y, w, h = 770, 95, 190, 255
    langs = data.get("languages") or []
    parts = [pbox(x, y, w, h, WOOD_D, "#3e2617", u=5, shadow="#00000044"),
             rect(x + 10, y + 10, w - 20, h - 20, "#3b2416")]
    shelves = [y + 100, y + 180]
    for sy_ in shelves:
        parts.append(rect(x + 5, sy_, w - 10, 10, WOOD_L))
    parts.append(rect(x + 5, y + h - 15, w - 10, 10, WOOD_L))

    # books: top shelf
    bx = x + 15
    r = common.rng("books")
    room_w = w - 30
    books = []
    for l in langs:
        pct = l.get("pct", 0)
        bw = max(10, min(30, snap(10 + math.sqrt(pct) * 2.4)))
        bh = max(45, min(85, snap(50 + pct * 0.5 + r.randint(-5, 10))))
        books.append((l, bw, bh))
    # fit to shelf
    while books and sum(b[1] for b in books) + 2 * (len(books) - 1) > room_w:
        books.pop()
    for l, bw, bh in books:
        col = l.get("color") or "#8b949e"
        top = shelves[0] - bh
        parts.append(rect(bx, top, bw, bh, col))
        parts.append(rect(bx, top + 6, bw, 3, "#000", ' opacity=".25"'))
        parts.append(rect(bx, top + bh - 9, bw, 3, "#000", ' opacity=".25"'))
        parts.append(rect(bx, top, 2, bh, "#fff", ' opacity=".18"'))
        if bw >= 15:
            name = l["name"]
            maxc = int((bh - 18) / 6.2)
            label = clip(name, maxc) if len(name) > maxc else name
            tc = "#111111" if lum(col) > 0.5 else "#ffffff"
            cx, cy = bx + bw / 2 + 3, top + bh / 2
            parts.append(f'<text x="{cx}" y="{cy}" font-size="9" fill="{tc}" text-anchor="middle" '
                         f'transform="rotate(-90 {cx} {cy})">{esc(label)}</text>')
        bx += bw + 2

    # middle shelf: trophy with stars, a lying book stack, a little label
    stars = data["stats"].get("stars_total", 0)
    parts.append(sprite(TROPHY, x + 20, shelves[1] - 35, 5, TROPHY_PAL))
    parts.append(text(x + 37, shelves[1] - 41, f"★{stars}", 11, AMBER, "middle"))
    for i, c in enumerate(["#6fe3ff", "#ff7aa8", "#b38cff"]):
        parts.append(rect(x + 80 - i * 3, shelves[1] - 10 - i * 10, 60 + i * 5, 10, c))
        parts.append(rect(x + 80 - i * 3, shelves[1] - 10 - i * 10, 60 + i * 5, 2, "#fff", ' opacity=".25"'))
    parts.append(text(x + w / 2, shelves[0] + 26, "LANGUAGES ↑", 9, DIM, "middle"))
    # bottom shelf: boxes
    parts.append(rect(x + 20, y + h - 55, 45, 40, "#c98a2b"))
    parts.append(rect(x + 20, y + h - 55, 45, 6, "#a26b1d"))
    parts.append(rect(x + 75, y + h - 45, 35, 30, "#5d7fa3"))
    parts.append(rect(x + 120, y + h - 60, 50, 45, "#7a4ea3"))
    parts.append(rect(x + 135, y + h - 45, 20, 5, CREAM))
    return "".join(parts)


def _clock():
    cx, cy = 705, 70
    face = """
...wwwww...
..wWWWWWw..
.wWWWWWWWw.
wWWWWWWWWWw
wWWWWWWWWWw
wWWWWWWWWWw
wWWWWWWWWWw
wWWWWWWWWWw
.wWWWWWWWw.
..wWWWWWw..
...wwwww...
"""
    s = 5
    x0, y0 = cx - 27.5, cy - 27.5
    return "".join([
        sprite(face, x0, y0, s, {"w": "#5d3a25", "W": CREAM}),
        rect(cx - 2.5, y0 + 6, 5, 5, INK), rect(cx - 2.5, y0 + 44, 5, 5, INK),
        rect(x0 + 6, cy - 2.5, 5, 5, INK), rect(x0 + 44, cy - 2.5, 5, 5, INK),
        f'<g><rect x="{cx - 2}" y="{cy - 16}" width="4" height="18" fill="{INK}"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="10s" repeatCount="indefinite"/></g>',
        f'<g><rect x="{cx - 2}" y="{cy - 11}" width="4" height="13" fill="{PINK}" transform="rotate(-60 {cx} {cy})"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="120s" repeatCount="indefinite"/></g>',
        rect(cx - 3, cy - 3, 6, 6, INK),
    ])


def _nameplate(data):
    name = data["user"]["name"].upper()
    role = (data["config"].get("role") or "").upper()
    x, y, w, h = 395, 14, 240, 58
    return "".join([
        pbox(x, y, w, h, PANEL, AMBER, u=4, shadow="#00000055"),
        text(x + w / 2, y + 30, name, 22, AMBER, "middle", ' letter-spacing="2"'),
        text(x + w / 2, y + 47, role, 10, PINK, "middle", ' letter-spacing="3"'),
        rect(x + 14, y + 12, 5, 5, PINK, ' class="blink"'),
        rect(x + w - 19, y + 12, 5, 5, PINK, ' class="blink" style="animation-delay:.55s"'),
    ])


def _lights():
    parts = [f'<path d="M0 6 Q 125 22 250 8 T 500 8 T 750 8 T 1000 6" stroke="#1a1426" stroke-width="2" fill="none"/>']
    cols = [PINK, AMBER, CYAN, GREEN]
    for i, xx in enumerate(range(15, 1000, 40)):
        if 385 < xx < 645:
            continue
        t = (xx % 250) / 250
        yy = 8 + 9 * math.sin(math.pi * t)
        parts.append(rect(xx - 3, round(yy) + 2, 6, 7, cols[i % 4],
                          f' style="animation:glow 2s {i % 4 * 0.5}s steps(1) infinite"'))
    return "".join(parts)


def room(data):
    W, H = 1000, 400
    style = BASE_STYLE + """
@keyframes tw{50%{opacity:.2}}
@keyframes drift{to{transform:translateX(18px)}}
@keyframes fall{from{transform:translateY(-30px)}to{transform:translateY(40px)}}
@keyframes snow{from{transform:translate(0,-30px)}to{transform:translate(10px,40px)}}
@keyframes flash{0%{opacity:0}92%{opacity:.7}94%{opacity:0}96%{opacity:.5}98%{opacity:0}}
@keyframes glow{50%{opacity:.35}}
@keyframes steam{0%{transform:translateY(0);opacity:.8}100%{transform:translateY(-14px);opacity:0}}
@keyframes zz{0%{transform:translate(0,0);opacity:0}20%{opacity:1}100%{transform:translate(14px,-34px);opacity:0}}
@keyframes breathe{50%{transform:translateY(-1px)}}
.st{animation:steam 2.2s linear infinite}
.z{animation:zz 3s linear infinite backwards}
"""
    parts = [rect(0, 0, W, H, WALL)]
    # wall stripes
    for xx in range(0, W, 40):
        parts.append(rect(xx, 0, 20, 300, WALL_2))
    parts.append(rect(0, 290, W, 12, TRIM))  # baseboard
    # floor planks
    parts.append(rect(0, 302, W, 98, FLOOR))
    for i, yy in enumerate(range(302, 400, 20)):
        parts.append(rect(0, yy, W, 3, FLOOR_2))
        off = (i * 70) % 140
        for xx in range(off, W, 140):
            parts.append(rect(xx, yy, 3, 20, FLOOR_2))
    # rug
    parts.append(pbox(320, 355, 400, 40, "#6b2f45", "#a5485e", u=5))
    for xx in range(335, 705, 20):
        parts.append(rect(xx, 370, 10, 10, "#8e3b4f"))

    parts.append(_lights())
    parts.append(_window(data))
    parts.append(_nameplate(data))
    parts.append(_clock())
    # small framed poster near clock
    parts.append(pbox(670, 108, 70, 78, "#1b1630", WOOD_L, u=4))
    parts.append(sprite(STAR, 684, 122, 5, STAR_PAL))
    parts.append(text(705, 175, "SHIP IT", 9, CREAM, "middle"))

    parts.append(_bookshelf(data))

    # plant
    parts.append(sprite(PLANT, 265, 290, 5, PLANT_PAL))

    # desk
    parts += [
        rect(330, 252, 370, 13, WOOD_L), rect(330, 265, 370, 7, WOOD_D),
        rect(345, 272, 15, 88, WOOD_D), rect(670, 272, 15, 88, WOOD_D),
        rect(560, 272, 110, 55, WOOD), rect(565, 280, 100, 18, WOOD_D), rect(565, 302, 100, 18, WOOD_D),
        rect(608, 287, 14, 4, AMBER), rect(608, 309, 14, 4, AMBER),
    ]
    parts.append(_monitor(data))
    # keyboard + mouse
    parts += [pbox(430, 240, 140, 14, "#3b3a52", "#23222f", u=2)]
    for i in range(12):
        parts.append(rect(437 + i * 11, 245, 7, 4, "#8d8aa8"))
    parts.append(pbox(585, 242, 14, 12, "#3b3a52", "#23222f", u=2))
    # mug + steam
    parts.append(sprite(MUG, 352, 228, 4, MUG_PAL))
    for i in range(3):
        parts.append(rect(362 + i * 6, 214 - (i % 2) * 6, 3, 6, "#ffffff",
                          f' opacity=".6" class="st" style="animation-delay:{i * .7:.1f}s"'))
    # lamp
    parts += [rect(655, 245, 30, 7, "#23222f"), rect(667, 215, 5, 30, "#23222f"),
              sprite("..aaaa..\n.aaaaaa.\naaaaaaaa", 650, 200, 5, {"a": "#5fbf9f"}),
              rect(655, 215, 30, 3, "#ffe9a8", ' opacity=".9"'),
              rect(640, 249, 60, 3, "#ffe9a8", ' opacity=".35" class="blink" style="animation-duration:4s"')]
    # cat
    parts.append(f'<g style="animation:breathe 3s ease-in-out infinite">'
                 f'{sprite(CAT, 690, 330, 4, CAT_PAL)}</g>')
    for i in range(3):
        parts.append(text(762 + i * 4, 330 - i * 8, "z", 12 + i * 3, CREAM,
                          extra=f' class="z" style="animation-delay:{i:.0f}s"'))
    # footer
    parts.append(text(14, 392, f"{data['user']['login']} · studio refreshed {data['generated_at'][:10]}", 10, "#c9a98a"))
    return common.svg(W, H, "".join(parts), f"{data['user']['name']}'s pixel studio", style)


# --------------------------------------------------------------------------- about
def about(data):
    W = 1000
    cfg = data["config"]
    msg = cfg.get("about") or data["user"].get("bio") or ""
    lines = textwrap.wrap(msg, 72)[:4] or ["..."]
    H = 112 + 28 * len(lines)
    name = data["user"]["name"].upper()
    meta = " · ".join(x for x in [cfg.get("role"), data["user"].get("location")] if x).upper()
    parts = [pbox(8, 22, W - 16, H - 30, "#1a1838", CREAM, u=5, shadow="#00000066"),
             rect(20, 34, W - 40, H - 54, "#1a1838"),
             _pbox_shape(18, 32, W - 36, H - 50, "#1a1838", "#4b4680", 3)]
    tag_w = len(name) * 10.2 + 36
    parts += [pbox(36, 6, snap(tag_w, 2), 34, PINK, CREAM, u=4),
              text(36 + tag_w / 2, 29, name, 16, INK, "middle", ' letter-spacing="1"')]
    for i, line in enumerate(lines):
        parts.append(text(44, 74 + i * 28, line, 17, CREAM,
                          extra=f' style="animation:type .5s steps(8) {0.4 + i * .5:.1f}s backwards"'))
    parts.append(text(44, H - 32, meta, 11, AMBER, extra=' letter-spacing="2"'))
    parts.append(f'<polygon points="{W - 50},{H - 36} {W - 34},{H - 36} {W - 42},{H - 27}" fill="{CREAM}" class="bob"/>')
    style = BASE_STYLE + """
@keyframes type{from{opacity:0;transform:translateX(-6px)}}
@keyframes bob{50%{transform:translateY(4px)}}
.bob{animation:bob .8s steps(1) infinite}
"""
    return common.svg(W, H, "".join(parts), f"About {data['user']['name']}: {msg}", style)


# --------------------------------------------------------------------------- hud
def _level(v):
    lv = (v + 1).bit_length() - 1
    lo, hi = 2 ** lv - 1, 2 ** (lv + 1) - 1
    return lv, (v - lo) / max(1, hi - lo)


def hud(data):
    s = data["stats"]
    stats = [
        ("COMMITS", s.get("commits_year", 0), "this year", COMMIT, COMMIT_PAL, GREEN),
        ("PULL REQS", s.get("prs_total", 0), "all time", PR, PR_PAL, CYAN),
        ("STARS", s.get("stars_total", 0), "earned", STAR, STAR_PAL, AMBER),
        ("BEST STREAK", s.get("best_streak", 0), "days", FLAME, FLAME_PAL, "#ff8a3d"),
        ("STREAK", s.get("current_streak", 0), "days now", HEART, HEART_PAL, PINK),
    ]
    W, H = 1000, 138
    gap = 10
    pw = (W - 16 - gap * 4) / 5
    parts = []
    for i, (label, val, sub, art, pal, col) in enumerate(stats):
        x = 8 + i * (pw + gap)
        parts.append(pbox(round(x), 8, round(pw), H - 20, PANEL, "#4b4680", u=4, shadow="#00000055"))
        parts.append(sprite(art, round(x) + 16, 22, 4, pal))
        parts.append(text(round(x) + 62, 34, label, 11, DIM, extra=' letter-spacing="1"'))
        lv, prog = _level(int(val))
        parts.append(text(round(x) + 62, 54, f"LV {lv}", 10, col))
        parts.append(text(round(x) + 16, 92, f"{val:,}", 28, CREAM))
        parts.append(text(round(x) + pw - 16, 92, sub, 10, DIM, "end"))
        # segmented bar
        segs = 10
        bw = (pw - 32 - (segs - 1) * 2) / segs
        filled = max(1 if val else 0, round(prog * segs))
        for k in range(segs):
            parts.append(rect(round(x + 16 + k * (bw + 2), 1), 102, round(bw, 1), 10,
                              col if k < filled else "#2c2650",
                              f' style="animation:fill .25s {0.2 + k * .06:.2f}s backwards"' if k < filled else ""))
    style = BASE_STYLE + "@keyframes fill{from{opacity:0}}"
    return common.svg(W, H, "".join(parts), "Commits, pull requests, stars and streaks", style)


# --------------------------------------------------------------------------- header
def header(data, title="> Projects"):
    W, H = 1000, 64
    t = title.upper()
    parts = [rect(0, 30, W, 4, "#4b4680"), rect(0, 38, W, 2, "#4b4680")]
    tw = len(t) * 13.6 + 70
    parts.append(pbox(20, 8, snap(tw, 2), 48, PANEL, GREEN, u=4, shadow="#00000055"))
    parts.append(text(42, 40, t, 22, GREEN, extra=' letter-spacing="1"'))
    parts.append(rect(42 + len(t) * 13.6 + 8, 22, 12, 20, GREEN, ' class="blink"'))
    for i, c in enumerate([PINK, AMBER, CYAN]):
        parts.append(rect(W - 40 - i * 20, 26, 12, 12, c))
    return common.svg(W, H, "".join(parts), title.lstrip("> "), BASE_STYLE)


# --------------------------------------------------------------------------- cards
def card(repo, i):
    W, H = 490, 150
    desc = repo.get("description") or ""
    lines = textwrap.wrap(desc, 52)
    if len(lines) > 3:
        lines = lines[:3]
        lines[-1] = clip(lines[-1] + "…", 52)
    accent = [GREEN, CYAN, PINK, AMBER][i % 4]
    parts = [pbox(4, 4, W - 12, H - 12, PANEL, accent, u=4, shadow="#00000066"),
             sprite(FOLDER, 22, 22, 3, FOLDER_PAL),
             text(56, 38, clip(repo["name"], 30), 17, CREAM),
             rect(22, 50, W - 52, 2, "#2f2a52")]
    if lines:
        for k, ln in enumerate(lines):
            parts.append(text(22, 74 + k * 18, ln, 12, DIM))
    else:
        parts.append(text(22, 74, "No description yet.", 12, "#6c6290", extra=' font-style="italic"'))
    yb = H - 26
    if repo.get("language"):
        parts.append(rect(22, yb - 10, 10, 10, repo.get("language_color") or "#8b949e"))
        parts.append(text(38, yb, repo["language"], 12, CREAM))
    parts.append(sprite(STAR, W - 120, yb - 13, 2, STAR_PAL))
    parts.append(text(W - 98, yb, f"{repo.get('stars', 0)}", 12, AMBER))
    parts.append(text(W - 26, yb, f"#{i + 1:02d}", 12, accent, "end"))
    style = BASE_STYLE + "g.c{animation:pop .4s steps(3) backwards}@keyframes pop{from{transform:translateY(6px);opacity:0}}"
    return common.svg(W, H, f'<g class="c">{"".join(parts)}</g>',
                      f"{repo['name']}: {desc or 'no description'}", style)


# --------------------------------------------------------------------------- log
def log(data):
    weeks = common.recent_weeks(data, 26)
    W, H = 1000, 268
    cell, gap = 22, 4
    gx, gy = 30, 66
    counts = [d["count"] for w in weeks for d in w]
    mx = max(counts) if counts else 0
    levels = ["#221c3d", "#2f5d34", "#3f8f45", "#5cc45f", "#a6f28c"]

    parts = [pbox(4, 4, W - 12, H - 12, "#141022", "#4b4680", u=4, shadow="#00000066"),
             text(30, 38, "> CONTRIBUTION LOG", 16, GREEN, extra=' letter-spacing="1"'),
             text(gx + 26 * (cell + gap) - gap, 38, "LAST 26 WEEKS", 10, DIM, "end")]
    last_month, last_label_col = None, -9
    for ci, w in enumerate(weeks):
        if not w:
            continue
        m = w[0]["date"][:7]
        if m != last_month:
            if ci - last_label_col >= 3:
                mon = dt.date.fromisoformat(w[0]["date"]).strftime("%b").upper()
                parts.append(text(gx + ci * (cell + gap), gy - 8, mon, 10, DIM))
                last_label_col = ci
            last_month = m
        for d in w:
            c = d["count"]
            lvl = 0 if c == 0 or mx == 0 else min(4, max(1, math.ceil(4 * c / mx)))
            x = gx + ci * (cell + gap)
            y = gy + d["weekday"] * (cell + gap)
            parts.append(rect(x, y, cell, cell, levels[lvl],
                              f' style="animation:pop .3s {0.02 * ci:.2f}s backwards"'))
            if lvl:
                parts.append(rect(x, y, cell, 3, "#ffffff", ' opacity=".18"'))
    # today marker
    if weeks and weeks[-1]:
        d = weeks[-1][-1]
        x = gx + (len(weeks) - 1) * (cell + gap)
        y = gy + d["weekday"] * (cell + gap)
        parts.append(f'<rect x="{x - 3}" y="{y - 3}" width="{cell + 6}" height="{cell + 6}" fill="none" '
                     f'stroke="{AMBER}" stroke-width="3" class="blink"/>')

    s = data["stats"]
    recent = sum(counts)
    px = 738
    pw = W - 16 - px
    parts.append(pbox(px, 58, pw, 186, PANEL, "#4b4680", u=4))
    rows = [("THIS YEAR", s.get("contributions_year", 0), GREEN),
            ("26 WEEKS", recent, CYAN),
            ("STREAK", f"{s.get('current_streak', 0)}d", PINK),
            ("BEST", f"{s.get('best_streak', 0)}d", AMBER)]
    for k, (lab, val, col) in enumerate(rows):
        yy = 90 + k * 34
        parts.append(text(px + 18, yy, lab, 11, DIM, extra=' letter-spacing="1"'))
        parts.append(text(px + pw - 18, yy + 2, f"{val:,}" if isinstance(val, int) else val, 20, col, "end"))
    # legend
    ly = 222
    parts.append(text(px + 18, ly + 10, "LESS", 9, DIM))
    for k, c in enumerate(levels):
        parts.append(rect(px + 52 + k * 16, ly, 12, 12, c))
    parts.append(text(px + 52 + 5 * 16 + 4, ly + 10, "MORE", 9, DIM))
    style = BASE_STYLE + "@keyframes pop{from{opacity:0}}"
    return common.svg(W, H, "".join(parts), "The last 26 weeks of contributions, the streak and the year", style)


# --------------------------------------------------------------------------- entry
def _repos(data, n=4):
    seen, out = set(), []
    for r in (data.get("featured") or []) + (data.get("top_repos") or []):
        if r["name"] not in seen:
            seen.add(r["name"])
            out.append(r)
        if len(out) == n:
            break
    return out


def render(data, outdir):
    files = [
        common.write(outdir, "room.svg", room(data)),
        common.write(outdir, "about.svg", about(data)),
        common.write(outdir, "hud.svg", hud(data)),
        common.write(outdir, "header.svg", header(data)),
        common.write(outdir, "log.svg", log(data)),
    ]
    for i, r in enumerate(_repos(data)):
        files.append(common.write(outdir, f"card-{i}.svg", card(r, i)))
    return files + contact_files(data, outdir)


# --------------------------------------------------------------------------- contact buttons
ICON_IN = """
bbbbbbbbbb
bwwbbbbbbb
bwwbbbbbbb
bbbbbbbbbb
bwwbwwwwbb
bwwbwwbwwb
bwwbwwbwwb
bwwbwwbwwb
bwwbwwbwwb
bbbbbbbbbb
"""
ICON_MAIL = """
wwwwwwwwwwww
wpwwwwwwwwpw
wwpwwwwwwpww
wwwpwwwwpwww
wwwwpppppwww
wwwwwwwwwwww
wwwwwwwwwwww
wwwwwwwwwwww
"""


def button(key, label, handle, i):
    W, H = 490, 96
    accent = [CYAN, PINK][i % 2]
    icon = (sprite(ICON_IN, 26, 22, 5, {"b": "#2f7bbf", "w": CREAM}) if key == "linkedin"
            else sprite(ICON_MAIL, 22, 28, 5, {"w": CREAM, "p": PINK}))
    parts = [pbox(4, 4, W - 12, H - 12, PANEL, accent, u=4, shadow="#00000066"),
             icon,
             text(96, 40, label.upper(), 13, accent, extra=' letter-spacing="2"'),
             text(96, 64, handle, 17, CREAM),
             text(W - 70, 56, "PRESS", 11, DIM, "end", ' letter-spacing="1"'),
             f'<g class="blink">{rect(W - 56, 40, 6, 18, accent)}{rect(W - 50, 44, 6, 10, accent)}{rect(W - 44, 47, 6, 4, accent)}</g>']
    style = BASE_STYLE + ("g.b{animation:bob 1.6s steps(2) infinite}"
                          "@keyframes bob{50%{transform:translateY(2px)}}")
    return common.svg(W, H, f'<g class="b">{"".join(parts)}</g>', f"{label}: {handle}", style)


def contact_files(data, outdir):
    files = [common.write(outdir, "header-contact.svg", header(data, "> Contact"))]
    for i, (key, label, handle) in enumerate(common.contact_items(data)):
        files.append(common.write(outdir, f"btn-{key}.svg", button(key, label, handle, i)))
    return files
