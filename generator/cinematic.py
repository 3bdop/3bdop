"""Cinematic: an editorial, film-poster profile lit by a slowly drifting aurora."""
import datetime as dt
import pathlib

from common import SANS, MONO, esc, svg, write, recent_weeks, contact_items

# palette
NAVY = "#070b1a"
NAVY2 = "#0b1330"
INK = "#eaf0fb"
MUTED = "#93a3c0"
DIM = "#5d6b88"
TEAL = "#2dd4bf"
GREEN = "#34d399"
VIOLET = "#8b5cf6"
SKY = "#38bdf8"
ORCHID = "#c084fc"

# shared CSS: aurora drift + entrance animations (always "from" states, so the
# static frame that non-animating renderers show is complete)
BASE_CSS = f"""
.a1{{animation:d1 26s ease-in-out infinite alternate}}
.a2{{animation:d2 31s ease-in-out infinite alternate}}
.a3{{animation:d3 23s ease-in-out infinite alternate}}
.a4{{animation:d4 35s ease-in-out infinite alternate}}
@keyframes d1{{to{{transform:translate(160px,40px) scale(1.15)}}}}
@keyframes d2{{to{{transform:translate(-180px,30px) scale(.9)}}}}
@keyframes d3{{to{{transform:translate(90px,-50px) scale(1.2)}}}}
@keyframes d4{{to{{transform:translate(-120px,-30px) scale(1.1)}}}}
.up{{animation:up 1.1s cubic-bezier(.2,.7,.2,1) backwards}}
.fade{{animation:fade 1.4s ease backwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}
@keyframes fade{{from{{opacity:0}}}}
text{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
"""


def tw(s, size, k=0.56):
    """Rough rendered width of a sans string."""
    return len(str(s)) * size * k


def wrap(text, max_chars, max_lines):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max_chars - 1].rstrip() + "…"
    return lines


def delay(s):
    return f'style="animation-delay:{s:.2f}s"'


def frame_defs(uid, w, h, rx=24, blur=70):
    return (f'<clipPath id="{uid}c"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<filter id="{uid}b" x="-150%" y="-150%" width="400%" height="400%">'
            f'<feGaussianBlur stdDeviation="{blur}"/></filter>'
            f'<linearGradient id="{uid}bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{NAVY2}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>'
            f'<linearGradient id="{uid}edge" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{TEAL}" stop-opacity=".55"/>'
            f'<stop offset=".5" stop-color="{VIOLET}" stop-opacity=".25"/>'
            f'<stop offset="1" stop-color="{GREEN}" stop-opacity=".5"/></linearGradient>')


def aurora(uid, w, h, strength=1.0):
    """Blurred, drifting colour blobs clipped to the rounded frame."""
    s = strength
    blobs = [
        ("a1", w * 0.18, h * 0.15, w * 0.30, h * 0.45, TEAL, 0.55 * s),
        ("a2", w * 0.72, h * 0.05, w * 0.32, h * 0.40, VIOLET, 0.55 * s),
        ("a3", w * 0.50, h * 0.95, w * 0.35, h * 0.35, GREEN, 0.35 * s),
        ("a4", w * 0.95, h * 0.80, w * 0.22, h * 0.40, SKY, 0.35 * s),
    ]
    out = [f'<g clip-path="url(#{uid}c)"><rect width="{w}" height="{h}" fill="url(#{uid}bg)"/>'
           f'<g filter="url(#{uid}b)">']
    for cls, cx, cy, rx, ry, col, op in blobs:
        out.append(f'<ellipse class="{cls}" cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
                   f'fill="{col}" opacity="{op:.2f}"/>')
    out.append("</g>")
    # faint horizon lines, like a projector's scan
    for i in range(1, 4):
        y = h * i / 4
        out.append(f'<line x1="0" y1="{y:.0f}" x2="{w}" y2="{y:.0f}" stroke="#fff" stroke-opacity=".025"/>')
    out.append("</g>")
    out.append(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{24}" fill="none" '
               f'stroke="url(#{uid}edge)" stroke-width="1"/>')
    return "".join(out)


def glass(x, y, w, h, rx=16, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#ffffff" fill-opacity=".055" '
            f'stroke="#ffffff" stroke-opacity=".12" {extra}/>')


def kicker(x, y, text, anchor="start", color=MUTED, size=11):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="600" '
            f'letter-spacing="3" fill="{color}">{esc(text.upper())}</text>')


# ----------------------------------------------------------------- hero
def hero(data):
    W, H = 1000, 380
    u, st, cfg = data["user"], data["stats"], data["config"]
    langs = data["languages"][:4]
    body = [f"<defs>{frame_defs('h', W, H)}"
            f'<clipPath id="av"><circle cx="190" cy="196" r="96"/></clipPath>'
            f'<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="{VIOLET}"/>'
            f'<stop offset="1" stop-color="{GREEN}"/></linearGradient>'
            f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="9"/></filter></defs>',
            aurora("h", W, H)]

    # top rail
    body.append(kicker(48, 50, f"An editorial profile · No. {dt.date.today():%y%m}", color=MUTED))
    body.append(f'<text x="{W - 48}" y="50" text-anchor="end" font-size="11" letter-spacing="3" '
                f'font-weight="600" fill="{MUTED}">NOW SHOWING ON GITHUB</text>')
    body.append(f'<line x1="48" y1="66" x2="{W - 48}" y2="66" stroke="#fff" stroke-opacity=".08"/>')

    # avatar with a glowing, slowly turning ring
    body.append(f'<circle cx="190" cy="196" r="104" fill="none" stroke="url(#ring)" stroke-width="6" '
                f'filter="url(#glow)" opacity=".9"/>')
    body.append(f'<circle cx="190" cy="196" r="96" fill="{NAVY2}"/>')
    body.append(f'<image href="{u["avatar_data_uri"]}" x="94" y="100" width="192" height="192" '
                f'clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
    body.append(f'<circle cx="190" cy="196" r="104" fill="none" stroke="url(#ring)" stroke-width="2"/>'
                f'<g><circle cx="190" cy="196" r="114" fill="none" stroke="#fff" stroke-opacity=".35" '
                f'stroke-width="1" stroke-dasharray="2 10"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0 190 196" '
                f'to="360 190 196" dur="60s" repeatCount="indefinite"/></g>')

    # title block
    x = 340
    name = u["name"]
    size = 68 if tw(name, 68, .6) < W - x - 60 else int((W - x - 60) / (len(name) * .6))
    body.append(f'<text class="mono up" x="{x}" y="138" font-size="16" fill="{TEAL}" '
                f'{delay(.1)}>@{esc(u["login"])}</text>')
    body.append(f'<text class="up" x="{x - 3}" y="{138 + size + 4}" font-size="{size}" font-weight="800" '
                f'letter-spacing="-1.5" fill="{INK}" {delay(.25)}>{esc(name)}</text>')
    y = 138 + size + 44
    body.append(f'<text class="up" x="{x}" y="{y}" font-size="20" fill="{MUTED}" {delay(.4)}>'
                f'<tspan fill="{INK}" font-weight="600">{esc(cfg["role"])}</tspan>'
                f'<tspan dx="10" fill="{DIM}">·</tspan><tspan dx="10">{esc(u["location"])}</tspan></text>')

    # language chips
    cx, cy = x, y + 32
    for i, l in enumerate(langs):
        cw = tw(l["name"], 13) + 44
        body.append(f'<g class="up" {delay(.55 + .1 * i)}>'
                    + glass(cx, cy, cw, 32, rx=16)
                    + f'<circle cx="{cx + 17}" cy="{cy + 16}" r="5" fill="{l["color"]}"/>'
                    f'<text x="{cx + 29}" y="{cy + 21}" font-size="13" font-weight="600" fill="{INK}">'
                    f'{esc(l["name"])}</text></g>')
        cx += cw + 10

    # stat pill (bottom right)
    label = f'{st["contributions_year"]:,}'
    pw = 230
    px, py = W - 48 - pw, 86
    body.append(f'<g class="fade" {delay(.9)}>' + glass(px, py, pw, 52, rx=26)
                + f'<text x="{px + 24}" y="{py + 34}" font-size="24" font-weight="800" fill="{INK}">{label}</text>'
                f'<text x="{px + 30 + tw(label, 24, .62)}" y="{py + 32}" font-size="12" fill="{MUTED}">'
                f'contributions this year</text></g>')
    body.append(f'<text x="48" y="{H - 30}" font-size="11" letter-spacing="2" fill="{DIM}">'
                f'{esc(u.get("company") or "").upper()}</text>')
    return svg(W, H, "".join(body), f'{u["name"]}, {cfg["role"]}', BASE_CSS)


# ----------------------------------------------------------- highlights
def highlights(data):
    W, H = 1000, 210
    langs = data["languages"]
    tiles = []
    if langs:
        tiles.append(("Current focus", langs[0], f'{langs[0]["pct"]:g}% of the code I ship'))
    lines = ["Shipping alongside it", "Always in the toolkit"]
    for i, l in enumerate(langs[1:3]):
        tiles.append(("In the build queue", l, lines[i]))
    tw_, gap = 300, (W - 3 * 300) / 2
    body = [f"<defs>{frame_defs('g', W, H, blur=60)}</defs>"]
    for i, (lab, l, line) in enumerate(tiles):
        x = i * (tw_ + gap)
        body.append(f'<g class="up" {delay(.15 * i)}>')
        body.append(f'<rect x="{x + .5}" y=".5" width="{tw_ - 1}" height="{H - 1}" rx="20" fill="{NAVY2}"/>')
        body.append(f'<clipPath id="t{i}"><rect x="{x}" width="{tw_}" height="{H}" rx="20"/></clipPath>'
                    f'<g clip-path="url(#t{i})"><g filter="url(#gb)">'
                    f'<ellipse class="a{i + 1}" cx="{x + tw_ * .8}" cy="10" rx="120" ry="70" '
                    f'fill="{[TEAL, VIOLET, GREEN][i]}" opacity=".5"/></g></g>')
        body.append(f'<rect x="{x + .5}" y=".5" width="{tw_ - 1}" height="{H - 1}" rx="20" fill="#fff" '
                    f'fill-opacity=".03" stroke="#fff" stroke-opacity=".12"/>')
        body.append(f'<rect x="{x + 28}" y="30" width="34" height="4" rx="2" fill="{l["color"]}"/>')
        body.append(kicker(x + 28, 62, lab))
        size = 34 if tw(l["name"], 34, .6) < tw_ - 56 else 26
        body.append(f'<text x="{x + 26}" y="{112}" font-size="{size}" font-weight="800" fill="{INK}" '
                    f'letter-spacing="-.5">{esc(l["name"])}</text>')
        body.append(f'<text x="{x + 28}" y="{144}" font-size="14" fill="{MUTED}">{esc(line)}</text>')
        body.append(f'<text class="mono" x="{x + tw_ - 28}" y="{H - 28}" text-anchor="end" font-size="12" '
                    f'fill="{DIM}">{i + 1:02d} / {len(tiles):02d}</text>')
        body.append("</g>")
    return svg(W, H, "".join(body), "Highlights: " + ", ".join(t[1]["name"] for t in tiles), BASE_CSS)


# ---------------------------------------------------------------- stack
def stack(data):
    W, H = 1000, 200
    langs = [l for l in data["languages"] if l["pct"] >= 0.5][:6]
    other = round(100 - sum(l["pct"] for l in langs), 1)
    segs = langs + ([{"name": "Other", "color": "#475569", "pct": other}] if other >= 0.5 else [])
    total = sum(s["pct"] for s in segs) or 1
    css = BASE_CSS + ".grow{animation:grow 1.6s cubic-bezier(.2,.7,.2,1) backwards;transform-box:fill-box;transform-origin:left}" \
                     "@keyframes grow{from{transform:scaleX(0)}}"
    body = [f"<defs>{frame_defs('s', W, H, blur=60)}"
            f'<clipPath id="bar"><rect x="48" y="78" width="{W - 96}" height="22" rx="11"/></clipPath>'
            f'<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" '
            f'stop-opacity=".28"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>',
            aurora("s", W, H, .55)]
    body.append(kicker(48, 52, "The palette · by bytes across public repos"))
    x, bw = 48.0, W - 96
    bar = []
    for i, s in enumerate(segs):
        w = bw * s["pct"] / total
        bar.append(f'<rect class="grow" x="{x:.1f}" y="78" width="{w + .6:.1f}" height="22" fill="{s["color"]}" '
                   f'{delay(.12 * i)}/>')
        x += w
    body.append(f'<g clip-path="url(#bar)"><rect x="48" y="78" width="{bw}" height="22" fill="#fff" '
                f'fill-opacity=".06"/>{"".join(bar)}<rect x="48" y="78" width="{bw}" height="22" fill="url(#sheen)"/></g>')
    # legend: up to 4 per row
    col_w = bw / 4
    for i, s in enumerate(segs):
        lx, ly = 48 + (i % 4) * col_w, 138 + (i // 4) * 30
        body.append(f'<g class="fade" {delay(.6 + .08 * i)}><circle cx="{lx + 6}" cy="{ly - 4}" r="6" '
                    f'fill="{s["color"]}"/><text x="{lx + 20}" y="{ly + 1}" font-size="14" font-weight="600" '
                    f'fill="{INK}">{esc(s["name"])}<tspan dx="8" font-weight="400" font-size="13" '
                    f'fill="{MUTED}" font-family="{MONO}">{s["pct"]:g}%</tspan></text></g>')
    return svg(W, H, "".join(body), "Languages: " + ", ".join(f'{s["name"]} {s["pct"]:g}%' for s in segs), css)


# ----------------------------------------------------------------- reel
def reel(data):
    repos = data["featured"][:4] or data["top_repos"][:4]
    W, H = 1000, 300
    n = max(len(repos), 1)
    gap = 20
    cw = (W - 2 * 24 - gap * (n - 1)) / n
    body = [f"<defs>{frame_defs('r', W, H, blur=60)}</defs>"]
    # film strip
    body.append(f'<rect width="{W}" height="{H}" rx="24" fill="#05070f"/>')
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="url(#redge)"/>')
    for yy in (14, H - 26):
        for i in range(0, W // 28):
            body.append(f'<rect x="{18 + i * 28}" y="{yy}" width="14" height="12" rx="3" fill="#fff" '
                        f'fill-opacity=".1"/>')
    top, ch = 46, H - 92
    accents = [TEAL, VIOLET, GREEN, SKY]
    for i, r in enumerate(repos):
        x = 24 + i * (cw + gap)
        acc = accents[i % 4]
        body.append(f'<g class="up" {delay(.15 * i)}>')
        body.append(f'<clipPath id="f{i}"><rect x="{x}" y="{top}" width="{cw}" height="{ch}" rx="14"/></clipPath>')
        body.append(f'<g clip-path="url(#f{i})"><rect x="{x}" y="{top}" width="{cw}" height="{ch}" fill="{NAVY2}"/>'
                    f'<g filter="url(#rb)"><ellipse class="a{i % 4 + 1}" cx="{x + cw}" cy="{top}" rx="{cw * .6:.0f}" '
                    f'ry="60" fill="{acc}" opacity=".45"/></g></g>')
        body.append(f'<rect x="{x + .5}" y="{top + .5}" width="{cw - 1}" height="{ch - 1}" rx="14" fill="none" '
                    f'stroke="#fff" stroke-opacity=".12"/>')
        body.append(f'<text class="mono" x="{x + 20}" y="{top + 30}" font-size="11" letter-spacing="2" '
                    f'fill="{acc}">SCENE {i + 1:02d}</text>')
        # name, wrapped on hyphens if needed
        name = r["name"]
        max_c = int((cw - 40) / (17 * .6))
        if len(name) <= max_c:
            nlines = [name]
        else:
            parts, nlines, cur = name.split("-"), [], ""
            for p in parts:
                cand = f"{cur}-{p}" if cur else p
                if len(cand) <= max_c:
                    cur = cand
                else:
                    nlines.append(cur + "-")
                    cur = p
            nlines.append(cur)
            nlines = nlines[:2]
        y = top + 60
        for ln in nlines:
            body.append(f'<text x="{x + 20}" y="{y}" font-size="17" font-weight="800" fill="{INK}">{esc(ln)}</text>')
            y += 22
        desc = r["description"] or "Still in the edit. Description coming soon."
        dl = wrap(desc, int((cw - 40) / (13 * .53)), 4 if len(nlines) == 1 else 3)
        y += 6
        for ln in dl:
            body.append(f'<text x="{x + 20}" y="{y}" font-size="13" fill="{MUTED}">{esc(ln)}</text>')
            y += 19
        fy = top + ch - 22
        body.append(f'<line x1="{x + 20}" y1="{fy - 22}" x2="{x + cw - 20}" y2="{fy - 22}" stroke="#fff" '
                    f'stroke-opacity=".08"/>')
        if r.get("language"):
            body.append(f'<circle cx="{x + 25}" cy="{fy - 4}" r="5" fill="{r["language_color"]}"/>'
                        f'<text x="{x + 36}" y="{fy}" font-size="12" fill="{INK}">{esc(r["language"])}</text>')
        body.append(f'<text x="{x + cw - 20}" y="{fy}" text-anchor="end" font-size="12" fill="{MUTED}">'
                    f'★ {r["stars"]}</text>')
        body.append("</g>")
    return svg(W, H, "".join(body), "Featured projects: " + ", ".join(r["name"] for r in repos), BASE_CSS)


# ---------------------------------------------------------------- trail
def trail(data):
    W, H = 1000, 270
    weeks = recent_weeks(data, 26)
    st = data["stats"]
    cell, g = 21, 5
    gx, gy = 48, 78
    counts = sorted(d["count"] for w in weeks for d in w if d["count"])

    def level(c):
        if not c or not counts:
            return 0
        q = [counts[int(len(counts) * f)] for f in (.25, .5, .75)]
        return 1 + sum(c > t for t in q)

    shades = ["#ffffff", "#134e4a", "#0d9488", "#2dd4bf", "#a7f3d0"]
    body = [f"<defs>{frame_defs('t', W, H, blur=60)}"
            f'<filter id="dotglow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="4"/></filter>'
            f'<linearGradient id="path" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}"/>'
            f'<stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{ORCHID}"/></linearGradient></defs>',
            aurora("t", W, H, .45)]
    body.append(kicker(gx, 50, "Contribution trail · last 26 weeks"))
    # month labels
    last_m = None
    for wi, w in enumerate(weeks):
        m = w[0]["date"][:7]
        if m != last_m and w[0]["date"][8:] <= "07":
            body.append(f'<text x="{gx + wi * (cell + g)}" y="{gy - 10}" font-size="10" fill="{DIM}">'
                        f'{dt.date.fromisoformat(w[0]["date"]):%b}</text>')
        last_m = m
    pts = []
    for wi, w in enumerate(weeks):
        busiest = max(w, key=lambda d: d["count"])
        for d in w:
            x, y = gx + wi * (cell + g), gy + d["weekday"] * (cell + g)
            lv = level(d["count"])
            op = ".06" if lv == 0 else "1"
            body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="5" fill="{shades[lv]}" '
                        f'fill-opacity="{op}"><title>{d["date"]}: {d["count"]}</title></rect>')
        if busiest["count"]:
            pts.append((gx + wi * (cell + g) + cell / 2, gy + busiest["weekday"] * (cell + g) + cell / 2))
    if len(pts) >= 2:
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        body.append(f'<path d="{d}" fill="none" stroke="url(#path)" stroke-width="2" stroke-opacity=".55" '
                    f'stroke-linejoin="round" stroke-dasharray="4 5"/>')
        dur = max(8, len(pts) * .6)
        x0, y0 = pts[0]
        rel = "M" + " L".join(f"{x - x0:.1f},{y - y0:.1f}" for x, y in pts)
        for r, op, flt in ((10, ".8", ' filter="url(#dotglow)"'), (4, "1", "")):
            body.append(f'<circle r="{r}" cx="{x0:.1f}" cy="{y0:.1f}" fill="{ORCHID if r > 5 else "#fff"}" '
                        f'opacity="{op}"{flt}><animateMotion dur="{dur:.0f}s" repeatCount="indefinite" '
                        f'path="{rel}" calcMode="paced"/></circle>')
    # stats column
    sx = gx + 26 * (cell + g) + 30
    sw = W - 48 - sx
    rows = [(f'{st["contributions_year"]:,}', "contributions this year"),
            (f'{st["commits_year"]:,}', "commits this year"),
            (f'{st["current_streak"]}d', f'current streak · best {st["best_streak"]}d')]
    body.append(glass(sx, gy - 4, sw, 7 * (cell + g) - g + 8, rx=16))
    for i, (big, small) in enumerate(rows):
        y = gy + 38 + i * 56
        body.append(f'<g class="up" {delay(.2 + .15 * i)}><text x="{sx + 22}" y="{y}" font-size="26" '
                    f'font-weight="800" fill="{INK}">{esc(big)}</text>'
                    f'<text x="{sx + 22}" y="{y + 18}" font-size="11.5" fill="{MUTED}">{esc(small)}</text></g>')
    return svg(W, H, "".join(body),
               f'{st["contributions_year"]} contributions this year, best streak {st["best_streak"]} days', BASE_CSS)


# -------------------------------------------------------------- contact
def contact(data):
    W, H = 1000, 160
    body = [f"<defs>{frame_defs('c', W, H)}</defs>", aurora("c", W, H, .9)]
    body.append(kicker(W / 2, 54, "The next scene", "middle"))
    body.append(f'<text class="up" x="{W / 2}" y="98" text-anchor="middle" font-size="34" font-weight="800" '
                f'letter-spacing="-.5" fill="{INK}">Let’s write the sequel together</text>')
    body.append(f'<text class="up" x="{W / 2}" y="128" text-anchor="middle" font-size="15" fill="{MUTED}" '
                f'{delay(.15)}>Open to collaborations on AI, ML and full-stack products.</text>')
    return svg(W, H, "".join(body), "The next scene: get in touch", BASE_CSS)


def button(key, label, handle, i):
    W, H = 490, 96
    col = [SKY, ORCHID][i % 2]
    mono = "in" if key == "linkedin" else "@"
    uid = f"b{i}"
    size = 19 if tw(handle, 19) < W - 170 else 15
    body = [f"<defs>{frame_defs(uid, W, H, rx=48, blur=34)}"
            f'<linearGradient id="{uid}s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>',
            aurora(uid, W, H, .8).replace('rx="24"', 'rx="48"'),
            f'<g clip-path="url(#{uid}c)"><rect class="sw" x="-180" width="150" height="{H}" fill="url(#{uid}s)"/></g>',
            f'<circle class="ring" cx="52" cy="{H/2}" r="27" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-opacity=".8" stroke-width="1.5"/>',
            f'<text x="52" y="{H/2 + 6}" text-anchor="middle" font-size="18" font-weight="800" fill="{col}">{esc(mono)}</text>',
            f'<text x="96" y="40" font-size="11" letter-spacing="3" font-weight="600" fill="{MUTED}">{esc(label.upper())}</text>',
            f'<text class="mono" x="96" y="66" font-size="{size}" fill="{INK}">{esc(handle)}</text>',
            f'<circle cx="{W-46}" cy="{H/2}" r="18" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".18"/>',
            f'<path class="nudge" d="M{W-52} {H/2-6}l7 6l-7 6" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>']
    css = BASE_CSS + (".sw{animation:sw 5s ease-in-out infinite}"
                      f"@keyframes sw{{0%,55%{{transform:translateX(0)}}100%{{transform:translateX({W+220}px)}}}}"
                      ".ring{animation:ring 3s ease-in-out infinite}@keyframes ring{50%{stroke-opacity:.25}}"
                      ".nudge{animation:nudge 1.8s ease-in-out infinite}@keyframes nudge{50%{transform:translateX(3px)}}")
    return svg(W, H, "".join(body), f"{label}: {handle}", css)


# ---------------------------------------------------------------- markdown
SEP = '<p align="center"><sub>─────── ◇ ───────</sub></p>'


def markdown(data):
    u, st, cfg = data["user"], data["stats"], data["config"]
    links = cfg["links"]
    repos = data["featured"][:4] or data["top_repos"][:4]
    focus = data["languages"][0]["name"] if data["languages"] else "—"

    def img(name, alt):
        return f'<img src="assets/cinematic/{name}.svg" width="100%" alt="{esc(alt)}" />'

    cells = []
    for r in repos:
        lang = f'{esc(r["language"])} · ' if r.get("language") else ""
        cells.append(f'<td width="25%" valign="top"><p><strong><a href="{esc(r["url"])}">{esc(r["name"])}</a>'
                     f'</strong></p><p>{esc(r["description"] or "Still in the edit.")}</p>'
                     f'<p><sub>{lang}★ {r["stars"]}</sub></p></td>')
    buttons = " ".join(
        f'<a href="{esc(links["linkedin"] if k == "linkedin" else "mailto:" + links["email"])}">'
        f'<img src="assets/cinematic/btn-{k}.svg" width="49%" alt="{esc(l)}: {esc(h)}" /></a>'
        for k, l, h in contact_items(data))
    return f"""<div align="center">

<p><sub>AN EDITORIAL PROFILE · {esc(u["login"].upper())}</sub></p>

{img("hero", f'{u["name"]}, {cfg["role"]} in {u["location"]}')}

<p><strong>{esc(cfg["role"])}</strong> · {esc(u["location"])}</p>
<p><em>{esc(cfg["tagline"])}</em></p>

</div>

{SEP}

<table width="100%">
<tr>
<td width="58%" valign="top"><h3>Point of view</h3><blockquote>{esc(cfg["tagline"])}</blockquote><p><sub>{esc(cfg["about"])}</sub></p></td>
<td width="42%" valign="top"><p><code>THE PROFILE</code></p><p><sub>ROLE · {esc(cfg["role"])}<br />BASED · {esc(u["location"])}<br />FOCUS · {esc(focus)}</sub></p><p><strong>{st["public_repos"]}</strong> public repos<br /><strong>{st["contributions_year"]:,}</strong> contributions this year<br /><strong>{u["followers"]:,}</strong> followers</p></td>
</tr>
</table>

{SEP}

<h2 align="center">Now showing</h2>

{img("highlights", "Current focus and what is in the build queue")}

{SEP}

<h2 align="center">The palette</h2>

{img("stack", "Languages by share of code")}

{SEP}

<h2 align="center">Feature presentations</h2>

{img("reel", "Featured projects")}

<table width="100%">
<tr>
{chr(10).join(cells)}
</tr>
</table>

{SEP}

<h2 align="center">Behind the scenes</h2>

{img("trail", "Contribution trail for the last 26 weeks")}

<p align="center"><sub>{st["public_repos"]} public projects · {st["stars_total"]} stars · {st["contributions_year"]:,} contributions this year · best streak {st["best_streak"]} days</sub></p>

{SEP}

<div align="center">

{img("contact", "Get in touch")}

{buttons}

</div>
"""


def render(data, outdir):
    outdir = pathlib.Path(outdir)
    files = [write(outdir, f"{name}.svg", fn(data)) for name, fn in
             (("hero", hero), ("highlights", highlights), ("stack", stack),
              ("reel", reel), ("trail", trail), ("contact", contact))]
    files += [write(outdir, f"btn-{k}.svg", button(k, l, h, i)) for i, (k, l, h) in enumerate(contact_items(data))]
    files.append(write(outdir.parent.parent / "styles", "cinematic.md", markdown(data)))
    return files
