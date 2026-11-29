"""Neon Skyline: your year as a cyberpunk city at night."""
import math
import textwrap

import common
from common import MONO, SANS, esc, clip

BG = "#0b0614"
PANEL = "#120a22"
MAGENTA = "#ff2bd6"
CYAN = "#22f0ff"
VIOLET = "#9d5cff"
LIME = "#b6ff3b"
AMBER = "#ffb347"
NEONS = [MAGENTA, CYAN, VIOLET, LIME, AMBER]
TEXT = "#e9dcff"
DIM = "#9a86c2"

GLOW_DEFS = """
<filter id="glow" filterUnits="userSpaceOnUse" x="-50" y="-50" width="1100" height="600">
  <feGaussianBlur stdDeviation="3" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="softglow" filterUnits="userSpaceOnUse" x="-50" y="-50" width="1100" height="600">
  <feGaussianBlur stdDeviation="1.6" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
"""

BASE_CSS = f"""
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
@keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
.fade {{ animation: fadein .8s ease-out backwards; }}
.rise {{ animation: rise .7s ease-out backwards; }}
"""


def panel(w, h, color, r=16):
    return (f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" fill="{PANEL}"/>'
            f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" fill="none" '
            f'stroke="{color}" stroke-width="1.5" filter="url(#softglow)" opacity=".9"/>')


def grid_bg(w, h, step=24):
    lines = "".join(f'<path d="M{x} 0V{h}"/>' for x in range(step, w, step))
    lines += "".join(f'<path d="M0 {y}H{w}"/>' for y in range(step, h, step))
    return f'<g stroke="#ffffff" stroke-opacity=".025">{lines}</g>'


# ---------------------------------------------------------------- city
def city(data):
    W, H = 1000, 360
    STREET = 318
    r = common.rng(data["user"]["login"] + "city")
    weeks = common.week_totals(data, 52)
    peak = max(weeks) or 1
    name = data["user"]["name"]
    langs = data["languages"][:2]

    css = BASE_CSS + """
@keyframes twinkle { 0%,100% { opacity: 1; } 50% { opacity: .15; } }
@keyframes flicker { 0%,18%,22%,25%,53%,57%,100% { opacity: 1; } 20%,24%,55% { opacity: .35; } }
@keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: .2; } }
@keyframes scan { from { transform: translateX(-120px); } to { transform: translateX(1120px); } }
.tw { animation: twinkle 3s ease-in-out infinite; }
.flicker { animation: flicker 4.5s linear infinite; }
.blink { animation: blink 2.4s ease-in-out infinite; }
.car { animation: scan 9s linear infinite; }
"""
    b = [f"<defs>{GLOW_DEFS}"
         f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#07030f"/><stop offset=".55" stop-color="#160a2b"/>'
         f'<stop offset="1" stop-color="#3a0f4a"/></linearGradient>'
         f'<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{MAGENTA}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{MAGENTA}" stop-opacity=".22"/></linearGradient>'
         f'<linearGradient id="road" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#1a0830"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
         f'<linearGradient id="tower" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#1d1036"/><stop offset="1" stop-color="#0e0719"/></linearGradient>'
         f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
         "</defs>",
         f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # stars
    for i in range(90):
        x, y = r.uniform(8, W - 8), r.uniform(6, 190)
        cls = ' class="tw"' if i % 4 == 0 else ""
        delay = f' style="animation-delay:{r.uniform(0, 3):.2f}s"' if cls else ""
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(.5, 1.4):.2f}" fill="#fff" '
                 f'opacity="{r.uniform(.4, .95):.2f}"{cls}{delay}/>')

    # moon (crescent)
    b.append('<g filter="url(#glow)"><circle cx="905" cy="62" r="24" fill="#ffe9fb"/>'
             '<circle cx="917" cy="54" r="22" fill="#0c0518"/></g>')

    # distant skyline silhouette
    x = 0
    far = []
    while x < W:
        w = r.randint(18, 46)
        h = r.randint(40, 130)
        far.append(f'<rect x="{x}" y="{STREET-h}" width="{w}" height="{h}"/>')
        x += w + r.randint(0, 4)
    b.append(f'<g fill="#1a0d2e" opacity=".8">{"".join(far)}</g>')
    b.append(f'<rect y="{STREET-90}" width="{W}" height="90" fill="url(#haze)"/>')

    # billboards (drawn behind the towers, on poles)
    def billboard(x, y, lang, color):
        bw, bh = 150, 58
        pole = (f'<rect x="{x+bw/2-3}" y="{y+bh}" width="6" height="{STREET-y-bh}" fill="#150b26"/>')
        dot = lang.get("color") or "#8b949e"
        return (pole +
                f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="#0d0619" stroke="{color}" '
                f'stroke-width="2" filter="url(#glow)"/>'
                f'<g class="fade" style="animation-delay:.6s">'
                f'<circle cx="{x+18}" cy="{y+22}" r="5" fill="{dot}"/>'
                f'<text x="{x+30}" y="{y+27}" font-size="14" font-weight="700" fill="{TEXT}">'
                f'{esc(clip(lang["name"], 13))}</text>'
                f'<text x="{x+16}" y="{y+47}" class="mono" font-size="13" fill="{color}" '
                f'filter="url(#softglow)">{lang["pct"]:.1f}% of code</text></g>')

    if langs:
        b.append(billboard(36, 96, langs[0], CYAN))
    if len(langs) > 1:
        b.append(billboard(W - 36 - 150, 112, langs[1], MAGENTA))

    # towers: one per week
    left, right = 20, W - 20
    slot = (right - left) / len(weeks)
    bw = slot - 3
    MINH, MAXH = 26, 172
    towers, windows = [], []
    for i, n in enumerate(weeks):
        h = MINH + (MAXH - MINH) * math.sqrt(n / peak)
        x = left + i * slot + 1.5
        y = STREET - h
        edge = NEONS[i % 3]
        towers.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="url(#tower)"/>'
            f'<path d="M{x:.1f} {y:.1f}H{x+bw:.1f}" stroke="{edge}" stroke-width="1.5" '
            f'opacity="{.35 + .65 * (n > 0):.2f}" filter="url(#softglow)"/>')
        if n and h > 60 and r.random() < .5:
            ax = x + bw / 2
            towers.append(f'<path d="M{ax:.1f} {y:.1f}V{y-12:.1f}" stroke="#2a1a44" stroke-width="1.5"/>'
                          f'<circle cx="{ax:.1f}" cy="{y-13:.1f}" r="1.8" fill="#ff4d6d" class="blink" '
                          f'style="animation-delay:{r.uniform(0, 2):.2f}s"/>')
        # window grid
        cols = max(1, int((bw - 4) // 5))
        rows = max(1, int((h - 10) // 7))
        cells = [(c, k) for k in range(rows) for c in range(cols)]
        lit = min(len(cells), n * 3 + (1 if r.random() < .3 else 0))
        for c, k in r.sample(cells, lit):
            wx = x + 3 + c * 5 + (bw - 4 - cols * 5) / 2
            wy = y + 6 + k * 7
            col = r.choice([CYAN, MAGENTA, "#ffd6a5", "#ffd6a5", VIOLET])
            cls = ' class="blink"' if r.random() < .08 else ""
            windows.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="2.6" height="3.2" fill="{col}" '
                           f'opacity="{r.uniform(.55, 1):.2f}"{cls}/>')
    b.append("<g>" + "".join(towers) + "</g>")
    b.append('<g filter="url(#softglow)">' + "".join(windows) + "</g>")

    # street
    b.append(f'<rect y="{STREET}" width="{W}" height="{H-STREET}" fill="url(#road)"/>'
             f'<path d="M0 {STREET}H{W}" stroke="{CYAN}" stroke-width="2" filter="url(#glow)"/>'
             f'<path d="M0 {STREET+9}H{W}" stroke="{MAGENTA}" stroke-width="1" stroke-dasharray="14 10" opacity=".55"/>'
             f'<g class="car"><rect x="0" y="{STREET+3}" width="34" height="3" rx="1.5" fill="{MAGENTA}" filter="url(#glow)"/></g>')

    # neon name sign
    sw = max(240, len(name) * 24 + 70)
    sx = (W - sw) / 2
    b.append(f'<g class="flicker">'
             f'<rect x="{sx:.0f}" y="22" width="{sw:.0f}" height="58" rx="12" fill="#0b0414" fill-opacity=".75" '
             f'stroke="{MAGENTA}" stroke-width="2.5" filter="url(#glow)"/>'
             f'<text x="{W/2}" y="62" text-anchor="middle" font-size="32" font-weight="800" letter-spacing="3" '
             f'fill="#d9fdff" stroke="{CYAN}" stroke-width=".8" filter="url(#glow)">{esc(name.upper())}</text></g>'
             f'<text x="{W/2}" y="100" text-anchor="middle" class="mono" font-size="12" letter-spacing="4" '
             f'fill="{DIM}">@{esc(data["user"]["login"])} · {esc(data["config"]["role"].upper())}</text>')

    # caption
    total = data["stats"]["contributions_year"]
    b.append(f'<text x="22" y="{H-12}" class="mono" font-size="12" fill="{DIM}">'
             f'each tower is a week · {total} contributions this year</text>'
             f'<text x="{W-22}" y="{H-12}" text-anchor="end" class="mono" font-size="12" fill="{DIM}">'
             f'updated {esc(data["generated_at"][:10])}</text>')
    b.append(f'</g><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{VIOLET}" stroke-opacity=".5"/>')
    return common.svg(W, H, "".join(b), f"{name}'s year as a neon skyline", css)


# ---------------------------------------------------------------- about
def about(data):
    W = 1000
    u, cfg = data["user"], data["config"]
    lines = textwrap.wrap(cfg.get("about") or u["bio"] or "", 92)[:3]
    H = 150 + 22 * len(lines)
    chips = [cfg["role"], u["location"]] + ([u["company"]] if u.get("company") else [])
    colors = [CYAN, MAGENTA, VIOLET]
    b = [f"<defs>{GLOW_DEFS}</defs>", panel(W, H, MAGENTA), grid_bg(W, H)]
    b.append(f'<text x="36" y="44" class="mono" font-size="13" fill="{MAGENTA}" filter="url(#softglow)">'
             f'&gt; whoami</text>')
    b.append(f'<text x="36" y="84" font-size="30" font-weight="800" fill="{TEXT}" class="rise">{esc(u["name"])}'
             f'<tspan dx="14" font-size="16" font-weight="400" fill="{DIM}" class="mono">@{esc(u["login"])}</tspan></text>')
    x = 36
    for i, c in enumerate(chips):
        w = len(c) * 7.6 + 26
        b.append(f'<g class="fade" style="animation-delay:{.2 + i * .15:.2f}s">'
                 f'<rect x="{x:.0f}" y="100" width="{w:.0f}" height="26" rx="13" fill="none" '
                 f'stroke="{colors[i % 3]}" stroke-width="1.3" filter="url(#softglow)"/>'
                 f'<text x="{x + w/2:.0f}" y="117.5" text-anchor="middle" class="mono" font-size="12.5" '
                 f'fill="{colors[i % 3]}">{esc(c)}</text></g>')
        x += w + 10
    for i, line in enumerate(lines):
        b.append(f'<text x="36" y="{158 + i * 22}" font-size="15.5" fill="{TEXT}" opacity=".88" class="fade" '
                 f'style="animation-delay:{.5 + i * .15:.2f}s">{esc(line)}</text>')
    # decorative equalizer
    r = common.rng("about")
    for i in range(14):
        h = r.randint(8, 46)
        b.append(f'<rect x="{W - 60 - i * 9}" y="{78 - h}" width="5" height="{h}" rx="2" '
                 f'fill="{NEONS[i % 3]}" opacity=".7"/>')
    return common.svg(W, H, "".join(b), f"About {u['name']}", BASE_CSS)


# ---------------------------------------------------------------- cards
def card(repo, i):
    W, H = 490, 150
    color = [CYAN, MAGENTA, VIOLET, LIME][i % 4]
    desc = repo["description"].strip()
    lines = textwrap.wrap(desc, 56)[:2] if desc else []
    if desc and len(textwrap.wrap(desc, 56)) > 2:
        lines[-1] = clip(lines[-1] + " …", 56)
    b = [f"<defs>{GLOW_DEFS}</defs>", panel(W, H, color, 14)]
    b.append(f'<path d="M24 22h28" stroke="{color}" stroke-width="3" stroke-linecap="round" filter="url(#glow)"/>')
    b.append(f'<text x="24" y="54" font-size="20" font-weight="800" fill="{TEXT}">{esc(clip(repo["name"], 34))}</text>')
    if lines:
        for k, line in enumerate(lines):
            b.append(f'<text x="24" y="{82 + k * 19}" font-size="13.5" fill="{DIM}">{esc(line)}</text>')
    else:
        b.append(f'<text x="24" y="82" font-size="13.5" font-style="italic" fill="{DIM}" opacity=".7">'
                 f'No description yet.</text>')
    lang = repo.get("language")
    if lang:
        b.append(f'<circle cx="30" cy="{H-24}" r="5" fill="{repo["language_color"]}"/>'
                 f'<text x="42" y="{H-19.5}" class="mono" font-size="12.5" fill="{TEXT}">{esc(lang)}</text>')
    b.append(f'<text x="{W-24}" y="{H-19.5}" text-anchor="end" class="mono" font-size="12.5" fill="{color}" '
             f'filter="url(#softglow)">★ {repo["stars"]}</text>')
    b.append(f'<text x="{W-24}" y="34" text-anchor="end" class="mono" font-size="11" fill="{DIM}">'
             f'#{i+1:02d}</text>')
    return common.svg(W, H, "".join(b), f"{repo['name']}: {desc}", BASE_CSS)


# ---------------------------------------------------------------- stack
def stack(data):
    langs = data["languages"][:6]
    W = 1000
    H = 74 + 36 * max(1, len(langs))
    peak = max((l["pct"] for l in langs), default=1) or 1
    css = BASE_CSS + """
@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.bar { transform-box: fill-box; transform-origin: left center; animation: grow 1.1s cubic-bezier(.2,.8,.2,1) backwards; }
"""
    b = [f"<defs>{GLOW_DEFS}</defs>", panel(W, H, CYAN), grid_bg(W, H)]
    b.append(f'<text x="36" y="42" class="mono" font-size="13" fill="{CYAN}" filter="url(#softglow)">'
             f'&gt; ls ./stack</text>'
             f'<text x="{W-36}" y="42" text-anchor="end" class="mono" font-size="12" fill="{DIM}">'
             f'share of code across public repos</text>')
    track_x, track_w = 220, 650
    for i, l in enumerate(langs):
        y = 72 + i * 36
        c = NEONS[i % len(NEONS)]
        w = max(6, track_w * l["pct"] / peak)
        b.append(f'<circle cx="44" cy="{y}" r="5" fill="{l["color"]}"/>'
                 f'<text x="58" y="{y+5}" font-size="15" font-weight="600" fill="{TEXT}">{esc(clip(l["name"], 18))}</text>'
                 f'<rect x="{track_x}" y="{y-6}" width="{track_w}" height="12" rx="6" fill="#ffffff" fill-opacity=".05"/>'
                 f'<rect class="bar" style="animation-delay:{i * .12:.2f}s" x="{track_x}" y="{y-6}" '
                 f'width="{w:.1f}" height="12" rx="6" fill="{c}" filter="url(#softglow)"/>'
                 f'<text x="{W-36}" y="{y+5}" text-anchor="end" class="mono" font-size="14" fill="{c}">'
                 f'{l["pct"]:.1f}%</text>')
    return common.svg(W, H, "".join(b), "Languages: " + ", ".join(l["name"] for l in langs), css)


# ---------------------------------------------------------------- log
def log(data):
    W, H = 1000, 232
    weeks = common.recent_weeks(data, 26)
    counts = [d["count"] for w in weeks for d in w if d["count"]]
    peak = max(counts, default=1)
    shades = ["#1c1030", "#4b1d7a", "#8a2bd1", MAGENTA, CYAN]

    def level(n):
        if n == 0:
            return 0
        return min(4, 1 + int(3 * (n - 1) / max(1, peak - 1) + .5)) if peak > 1 else 4

    css = BASE_CSS + "@keyframes pop { from { opacity: 0; transform: scale(.3); } to { opacity: 1; transform: none; } }" \
        ".cell { transform-box: fill-box; transform-origin: center; animation: pop .35s ease-out backwards; }"
    b = [f"<defs>{GLOW_DEFS}</defs>", panel(W, H, VIOLET), grid_bg(W, H)]
    b.append(f'<text x="36" y="42" class="mono" font-size="13" fill="{VIOLET}" filter="url(#softglow)">'
             f'&gt; tail -f contributions --weeks 26</text>')
    cs, gap = 17, 4
    gx, gy = 36, 62
    for wi, w in enumerate(weeks):
        for d in w:
            lv = level(d["count"])
            x = gx + wi * (cs + gap)
            y = gy + d["weekday"] * (cs + gap)
            glow = ' filter="url(#softglow)"' if lv >= 3 else ""
            b.append(f'<rect class="cell" style="animation-delay:{wi * .03:.2f}s" x="{x}" y="{y}" width="{cs}" '
                     f'height="{cs}" rx="4" fill="{shades[lv]}"{glow}><title>{d["date"]}: {d["count"]}</title></rect>')
    gw = 26 * (cs + gap) - gap
    # legend
    ly = gy + 7 * (cs + gap) + 6
    b.append(f'<text x="{gx}" y="{ly+10}" class="mono" font-size="11" fill="{DIM}">less</text>')
    for k, s in enumerate(shades):
        b.append(f'<rect x="{gx + 38 + k * 16}" y="{ly}" width="12" height="12" rx="3" fill="{s}"/>')
    b.append(f'<text x="{gx + 38 + 5 * 16 + 4}" y="{ly+10}" class="mono" font-size="11" fill="{DIM}">more</text>')

    s = data["stats"]
    stats = [("current streak", f'{s["current_streak"]}d', CYAN),
             ("best streak", f'{s["best_streak"]}d', MAGENTA),
             ("this year", str(s["contributions_year"]), LIME)]
    sx0 = gx + gw + 50
    colw = (W - 36 - sx0) / 3
    for i, (label, val, c) in enumerate(stats):
        cx = sx0 + i * colw + colw / 2
        b.append(f'<g class="rise" style="animation-delay:{.4 + i * .15:.2f}s">'
                 f'<text x="{cx:.0f}" y="132" text-anchor="middle" font-size="40" font-weight="800" fill="{c}" '
                 f'filter="url(#glow)">{esc(val)}</text>'
                 f'<text x="{cx:.0f}" y="160" text-anchor="middle" class="mono" font-size="12" fill="{DIM}">'
                 f'{esc(label)}</text></g>')
        if i:
            b.append(f'<path d="M{sx0 + i * colw:.0f} 92V170" stroke="{DIM}" stroke-opacity=".25"/>')
    return common.svg(W, H, "".join(b), "The last 26 weeks of contributions, the streak and the year", css)


def render(data, outdir):
    files = [common.write(outdir, "city.svg", city(data)),
             common.write(outdir, "about.svg", about(data)),
             common.write(outdir, "stack.svg", stack(data)),
             common.write(outdir, "log.svg", log(data))]
    for i, repo in enumerate(data["featured"][:4]):
        files.append(common.write(outdir, f"card-{i}.svg", card(repo, i)))
    return files + contact_files(data, outdir)


# ---------------------------------------------------------------- contact buttons
def _icon(key, x, y, color):
    if key == "linkedin":
        return (f'<g filter="url(#softglow)" stroke="{color}" stroke-width="2.2" fill="none" stroke-linecap="round">'
                f'<rect x="{x}" y="{y}" width="36" height="36" rx="7"/>'
                f'<path d="M{x+10} {y+16}v12M{x+17} {y+28}v-12M{x+17} {y+20}q3-4 6-4q5 0 5 6v6"/>'
                f'<circle cx="{x+10}" cy="{y+10}" r=".8" fill="{color}"/></g>')
    return (f'<g filter="url(#softglow)" stroke="{color}" stroke-width="2.2" fill="none" stroke-linejoin="round">'
            f'<rect x="{x}" y="{y+4}" width="38" height="28" rx="4"/>'
            f'<path d="M{x+2} {y+7}l17 13l17-13"/></g>')


def button(key, label, handle, i):
    W, H = 490, 96
    color = [CYAN, MAGENTA][i % 2]
    body = [f"<defs>{GLOW_DEFS}"
            f'<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="bc"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16"/></clipPath></defs>',
            panel(W, H, color),
            grid_bg(W, H),
            f'<g clip-path="url(#bc)"><rect class="sweep" x="-160" y="0" width="140" height="{H}" fill="url(#shine)"/></g>',
            f'<g class="pulse">{_icon(key, 28, 30, color)}</g>',
            f'<text class="mono" x="88" y="40" font-size="12" letter-spacing="3" fill="{color}" filter="url(#softglow)">&gt; {esc(label.upper())}</text>',
            f'<text x="88" y="68" font-size="21" font-weight="700" fill="{TEXT}">{esc(handle)}</text>',
            f'<text class="mono flick" x="{W-28}" y="56" font-size="22" text-anchor="end" fill="{color}" filter="url(#glow)">→</text>']
    css = BASE_CSS + (
        ".sweep{animation:sweep 4.5s ease-in-out infinite}"
        f"@keyframes sweep{{0%,55%{{transform:translateX(0)}}100%{{transform:translateX({W+200}px)}}}}"
        ".pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.55}}"
        ".flick{animation:flick 3s steps(1) infinite}@keyframes flick{0%,100%{opacity:1}92%{opacity:.25}95%{opacity:1}97%{opacity:.4}}")
    return common.svg(W, H, "".join(body), f"{label}: {handle}", css)


def contact_files(data, outdir):
    return [common.write(outdir, f"btn-{k}.svg", button(k, l, h, i))
            for i, (k, l, h) in enumerate(common.contact_items(data))]
