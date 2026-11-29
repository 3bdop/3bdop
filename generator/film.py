"""Title Sequence: the profile as a film's opening titles.

Near-black frames with letterbox bars, film grain and a vignette; warm gold
serif type that fades in like opening credits.
"""
from common import SERIF, MONO, esc, clip, svg, write, recent_weeks

W = 1000
GOLD_HI, GOLD, GOLD_LO = "#fbe3a6", "#e0b25c", "#9a6a24"
INK, DIM, FAINT = "#efe6d2", "#a8977a", "#6b5d45"
BG = "#08070a"

BASE_CSS = f"""
@keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes flicker {{ 0%,100% {{ opacity: .07; }} 25% {{ opacity: .10; }} 50% {{ opacity: .05; }} 75% {{ opacity: .09; }} }}
.grain {{ animation: flicker .35s steps(2) infinite; }}
.f {{ animation: fade 1.6s cubic-bezier(.2,.7,.2,1) backwards; transform-box: fill-box; }}
.o {{ animation: fadein 1.2s ease-out backwards; }}
"""


def defs(h, uid):
    """Shared filters/gradients; uid keeps ids unique per file."""
    return f"""<defs>
<linearGradient id="gold{uid}" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".55" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_LO}"/>
</linearGradient>
<radialGradient id="vig{uid}" cx=".5" cy=".5" r=".75">
  <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/>
</radialGradient>
<filter id="grain{uid}" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7" stitchTiles="stitch"/>
  <feColorMatrix type="saturate" values="0"/>
</filter>
<filter id="glow{uid}" x="-10%" y="-40%" width="120%" height="180%">
  <feGaussianBlur stdDeviation="6" result="b"/>
  <feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 .7 0 0 0  0 0 .3 0 0  0 0 0 .55 0" result="g"/>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<clipPath id="frame{uid}"><rect width="{W}" height="{h}" rx="12"/></clipPath>
</defs>"""


def frame(h, uid, inner, bars=34):
    """Background, letterbox bars, grain + vignette around the content."""
    return (defs(h, uid)
            + f'<g clip-path="url(#frame{uid})">'
            + f'<rect width="{W}" height="{h}" fill="{BG}"/>'
            + inner
            + f'<rect width="{W}" height="{h}" fill="url(#vig{uid})"/>'
            + f'<rect class="grain" width="{W}" height="{h}" filter="url(#grain{uid})" opacity=".07"/>'
            + (f'<rect width="{W}" height="{bars}" fill="#000"/><rect y="{h - bars}" width="{W}" height="{bars}" fill="#000"/>'
               if bars else "")
            + "</g>")


def d(i, step=.45, start=.2):
    return f'style="animation-delay:{start + i * step:.2f}s"'


def label(x, y, text, uid, anchor="middle", delay=0, size=12, spacing=6):
    """Small-caps gold label flanked by thin rules."""
    t = esc(text)
    half = len(text) * (size * 0.66 + spacing) / 2 + 14
    rules = ""
    if anchor == "middle":
        rules = (f'<line x1="{x - half - 70}" y1="{y - 4}" x2="{x - half}" y2="{y - 4}" stroke="{GOLD_LO}" stroke-width="1"/>'
                 f'<line x1="{x + half}" y1="{y - 4}" x2="{x + half + 70}" y2="{y - 4}" stroke="{GOLD_LO}" stroke-width="1"/>')
    return (f'<g class="o" {d(delay)}>{rules}'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{SERIF}" font-size="{size}" '
            f'letter-spacing="{spacing}" fill="{GOLD}">{t}</text></g>')


def wrap(text, width_chars):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width_chars and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------- title
def title(data):
    u, cfg, st = data["user"], data["config"], data["stats"]
    h, uid = 430, "t"
    name = u["name"].upper()
    fs = min(96, int(840 / (max(len(name), 1) * 0.78)))
    cast = data["featured"][:4] or data["top_repos"][:4]

    body = [
        f'<text class="f" {d(0)} x="{W/2}" y="92" text-anchor="middle" font-family="{SERIF}" font-size="13" '
        f'letter-spacing="9" fill="{DIM}">{esc(u["login"].upper())} STUDIOS</text>',
        f'<text class="f" {d(1)} x="{W/2}" y="116" text-anchor="middle" font-family="{SERIF}" font-style="italic" '
        f'font-size="14" letter-spacing="3" fill="{FAINT}">in association with GitHub, presents</text>',
        f'<text class="f" {d(2.2)} x="{W/2}" y="{152 + fs * .72:.0f}" text-anchor="middle" font-family="{SERIF}" '
        f'font-size="{fs}" font-weight="700" letter-spacing="{fs * .08:.1f}" fill="url(#gold{uid})" '
        f'filter="url(#glow{uid})">{esc(name)}</text>',
    ]
    ry = 152 + fs * .72 + 44
    role = f'{cfg["role"]} · {u["location"]}'.upper()
    body.append(label(W / 2, ry, role, uid, delay=3.4, size=13, spacing=6))

    y0 = ry + 46
    for i, r in enumerate(cast):
        y = y0 + i * 23
        body.append(
            f'<text class="f" {d(4.4 + i * .7)} x="{W/2}" y="{y:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="16" xml:space="preserve">'
            f'<tspan fill="{FAINT}" font-style="italic">starring </tspan>'
            f'<tspan fill="{INK}" font-weight="700" letter-spacing="1">{esc(clip(r["name"], 34))}</tspan>'
            f'<tspan fill="{GOLD}" font-size="13">  ★ {r["stars"]}</tspan></text>')

    foot = (f'<text x="24" y="{h - 13}" font-family="{MONO}" font-size="11" fill="{FAINT}">'
            f'{st["contributions_year"]} contributions · {u["followers"]} followers · ★ {st["stars_total"]}</text>'
            f'<text x="{W - 24}" y="{h - 13}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{FAINT}">'
            f'NOW SHOWING · {esc(data["generated_at"][:10])}</text>')
    inner = frame(h, uid, "".join(body)) + foot
    return svg(W, h, inner, f'{u["name"]} in the opening titles of a film', BASE_CSS)


# --------------------------------------------------------------------- about
def about(data):
    u, cfg = data["user"], data["config"]
    uid = "a"
    lines = wrap(cfg.get("about") or u["bio"] or cfg["role"], 64)
    h = 150 + len(lines) * 30
    body = [label(W / 2, 62, "SYNOPSIS", uid, size=13, spacing=8)]
    for i, ln in enumerate(lines):
        body.append(f'<text class="f" {d(1 + i * .5)} x="{W/2}" y="{106 + i * 30}" text-anchor="middle" '
                    f'font-family="{SERIF}" font-style="italic" font-size="22" fill="{INK}">{esc(ln)}</text>')
    facts = [("SET IN", u["location"]), ("STUDIO", u.get("company") or "Independent"), ("ROLE", cfg["role"])]
    fy = h - 40
    parts = []
    for k, v in facts:
        if v:
            parts.append(f'<tspan fill="{GOLD}" letter-spacing="3" font-size="11">{esc(k)}  </tspan>'
                         f'<tspan fill="{DIM}">{esc(v)}</tspan>')
    sep = f'<tspan fill="{FAINT}">     ·     </tspan>'
    body.append(f'<text class="o" {d(3)} x="{W/2}" y="{fy}" text-anchor="middle" font-family="{SERIF}" '
                f'font-size="14" xml:space="preserve">{sep.join(parts)}</text>')
    return svg(W, h, frame(h, uid, "".join(body), bars=0), f'About {u["name"]}: {cfg.get("about", "")}', BASE_CSS)


# ------------------------------------------------------------------- credits
def credits(data):
    uid = "c"
    seen, rows = set(), []
    for r in data["featured"] + data["top_repos"]:
        if r["name"] not in seen:
            seen.add(r["name"])
            rows.append(r)
    rows = rows[:8]
    rh, top, win_h = 50, 74, 250
    h = top + win_h + 26
    list_h = len(rows) * rh + 60  # spacer before the loop repeats

    def block(oy):
        out = []
        for i, r in enumerate(rows):
            y = oy + i * rh + 22
            role = (r["language"] or "Original work").upper()
            out.append(
                f'<text x="{W/2 - 24}" y="{y}" text-anchor="end" font-family="{SERIF}" font-size="12" '
                f'letter-spacing="4" fill="{DIM}">{esc(role)}</text>'
                f'<text x="{W/2 + 24}" y="{y}" font-family="{SERIF}" font-size="19" font-weight="700" '
                f'letter-spacing="1" fill="{INK}">{esc(clip(r["name"], 32))}</text>')
            desc = r["description"] or f'★ {r["stars"]} · a {r["language"] or "code"} production'
            out.append(f'<text x="{W/2 + 24}" y="{y + 18}" font-family="{SERIF}" font-style="italic" '
                       f'font-size="12" fill="{FAINT}">{esc(clip(desc, 58))}</text>')
        return "".join(out)

    dur = max(14, len(rows) * 3.2)
    css = BASE_CSS + f"""
@keyframes roll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-{list_h}px); }} }}
.roll {{ animation: roll {dur:.0f}s linear infinite; }}
"""
    mask = (f'<linearGradient id="fadeg{uid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".14" stop-color="#fff"/>'
            f'<stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="m{uid}"><rect y="{top}" width="{W}" height="{win_h}" fill="url(#fadeg{uid})"/></mask>')
    divider = (f'<line x1="{W/2}" y1="{top + 10}" x2="{W/2}" y2="{top + win_h - 10}" stroke="{GOLD_LO}" '
               f'stroke-opacity=".35" stroke-width="1"/>')
    body = (f'<defs>{mask}</defs>' + label(W / 2, 50, "THE CAST", uid, size=13, spacing=8) + divider
            + f'<g mask="url(#m{uid})"><g class="roll">{block(top + 26)}{block(top + 26 + list_h)}</g></g>')
    return svg(W, h, frame(h, uid, body, bars=0), "Projects, rolling like end credits", css)


# --------------------------------------------------------------------- stack
def stack(data):
    uid = "s"
    langs = [l for l in data["languages"] if l["pct"] >= 0.1][:6]
    rh, top = 34, 92
    h = top + len(langs) * rh + 34
    css = BASE_CSS + """
@keyframes eq { 0%,100% { transform: scaleY(.35); } 50% { transform: scaleY(1); } }
.eq { transform-box: fill-box; transform-origin: bottom; animation: eq 1.1s ease-in-out infinite; }
"""
    body = [label(W / 2, 50, "ORIGINAL SCORE", uid, size=13, spacing=8),
            f'<text class="o" {d(.6)} x="{W/2}" y="72" text-anchor="middle" font-family="{SERIF}" font-style="italic" '
            f'font-size="13" fill="{FAINT}">the languages behind every scene</text>']
    x0, x1 = 130, W - 130
    for i, l in enumerate(langs):
        y = top + i * rh + 20
        secs = round(l["pct"] * 36)  # the whole score runs one hour
        dur = f'{secs // 60}:{secs % 60:02d}'
        g = [f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="12" fill="{FAINT}">{i + 1:02d}</text>',
             f'<circle cx="{x0 + 38}" cy="{y - 4}" r="4" fill="{esc(l["color"])}"/>',
             f'<text x="{x0 + 52}" y="{y}" font-family="{SERIF}" font-size="17" fill="{INK}">{esc(l["name"])}</text>']
        # dotted leader + equalizer + duration
        lx = x0 + 52 + len(l["name"]) * 9 + 14
        g.append(f'<line x1="{lx}" y1="{y - 4}" x2="{x1 - 232}" y2="{y - 4}" stroke="{FAINT}" '
                 f'stroke-dasharray="1 5" stroke-linecap="round" stroke-width="1.4"/>')
        bars = max(1, min(14, round(l["pct"] / 6) + 1))
        for b in range(14):
            bh = 6 + ((b * 7 + i * 3) % 11)
            on = b < bars
            g.append(f'<rect class="{"eq" if on else ""}" style="animation-delay:-{(b * 0.13 + i * .21) % 1.1:.2f}s" '
                     f'x="{x1 - 222 + b * 7}" y="{y - bh}" width="4" height="{bh}" rx="1" '
                     f'fill="{GOLD if on else "#2a241a"}"/>')
        g.append(f'<text x="{x1}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{GOLD}" xml:space="preserve">'
                 f'{dur}<tspan fill="{FAINT}" font-size="11">  {l["pct"]:.1f}%</tspan></text>')
        body.append(f'<g class="f" {d(1 + i * .35)}>{"".join(g)}</g>')
    return svg(W, h, frame(h, uid, "".join(body), bars=0),
               "Languages: " + ", ".join(l["name"] for l in langs), css)


# ----------------------------------------------------------------------- log
def log(data):
    uid = "l"
    st = data["stats"]
    weeks = recent_weeks(data, 26)
    h = 330
    stats = [(st["contributions_year"], "CONTRIBUTIONS", "this year"),
             (st["commits_year"], "COMMITS", "this year"),
             (st["current_streak"], "CURRENT RUN", "days in a row"),
             (st["best_streak"], "LONGEST RUN", "days in a row")]
    body = [label(W / 2, 50, "BOX OFFICE", uid, size=13, spacing=8)]
    cw = (W - 120) / len(stats)
    for i, (num, lab, sub) in enumerate(stats):
        cx = 60 + cw * i + cw / 2
        body.append(
            f'<g class="f" {d(.6 + i * .3)}>'
            f'<text x="{cx}" y="112" text-anchor="middle" font-family="{SERIF}" font-size="44" font-weight="700" '
            f'fill="url(#gold{uid})">{num:,}</text>'
            f'<text x="{cx}" y="136" text-anchor="middle" font-family="{SERIF}" font-size="11" letter-spacing="4" '
            f'fill="{DIM}">{lab}</text>'
            f'<text x="{cx}" y="152" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11" '
            f'fill="{FAINT}">{sub}</text></g>')
        if i:
            body.append(f'<line x1="{60 + cw * i}" y1="80" x2="{60 + cw * i}" y2="150" stroke="{GOLD_LO}" stroke-opacity=".3"/>')

    # film strip heatmap
    sx, sy, sw, sh = 40, 178, W - 80, 128
    body.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="4" fill="#15120d" stroke="#2a241a"/>')
    for k in range(int(sw // 18)):
        hx = sx + 8 + k * 18
        body.append(f'<rect x="{hx}" y="{sy + 6}" width="9" height="7" rx="1.5" fill="{BG}"/>'
                    f'<rect x="{hx}" y="{sy + sh - 13}" width="9" height="7" rx="1.5" fill="{BG}"/>')
    ramp = ["#211c14", "#5a4220", "#8c6526", "#c08a32", "#f2c25e"]
    mx = max([dd["count"] for w in weeks for dd in w] + [1])
    fx0, fw = sx + 14, (sw - 28) / max(len(weeks), 1)
    cell = min(11, fw - 5)
    gy0 = sy + 22
    for wi, w in enumerate(weeks):
        x = fx0 + wi * fw
        body.append(f'<line x1="{x:.1f}" y1="{sy + 18}" x2="{x:.1f}" y2="{sy + sh - 18}" stroke="{BG}" stroke-width="1.5"/>')
        cells = []
        for dd in w:
            c = dd["count"]
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            cells.append(f'<rect x="{x + (fw - cell) / 2:.1f}" y="{gy0 + dd["weekday"] * (cell + 2):.1f}" '
                         f'width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{ramp[lvl]}">'
                         f'<title>{esc(dd["date"])}: {c}</title></rect>')
        body.append(f'<g class="o" style="animation-delay:{1.6 + wi * .06:.2f}s">{"".join(cells)}</g>')
    body.append(f'<text x="{sx + sw}" y="{sy + sh + 18}" text-anchor="end" font-family="{MONO}" font-size="10" '
                f'fill="{FAINT}">LAST 26 WEEKS · ONE FRAME PER WEEK</text>')
    return svg(W, h + 10, frame(h + 10, uid, "".join(body), bars=0),
               "The last 26 weeks of contributions, the streak and the year", BASE_CSS)


def render(data, outdir):
    return [write(outdir, f"{n}.svg", fn(data)) for n, fn in
            [("title", title), ("about", about), ("credits", credits), ("stack", stack), ("log", log)]
            ] + ticket_files(data, outdir)


# ---------------------------------------------------------------- tickets (clickable buttons)
def ticket(uid, kicker, title, sub, w=490, h=104):
    """A gold-foil cinema ticket stub with a perforated tear line and a slow shimmer."""
    from common import SANS
    stub = 112
    notch = (f'M14 4H{w-14}a10 10 0 0 0 10 10V{h/2-10}a10 10 0 0 0 0 20V{h-14}a10 10 0 0 0 -10 10'
             f'H14a10 10 0 0 0 -10 -10V{h/2+10}a10 10 0 0 0 0 -20V14a10 10 0 0 0 10 -10Z')
    t_size = 20 if len(title) <= 26 else 16
    body = [f"""<defs>
<linearGradient id="foil{uid}" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#1a140c"/><stop offset="1" stop-color="#0d0a07"/></linearGradient>
<linearGradient id="gold{uid}" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".55" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_LO}"/></linearGradient>
<linearGradient id="sh{uid}" x1="0" x2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity="0"/>
  <stop offset=".5" stop-color="{GOLD_HI}" stop-opacity=".16"/><stop offset="1" stop-color="{GOLD_HI}" stop-opacity="0"/></linearGradient>
<clipPath id="cl{uid}"><path d="{notch}"/></clipPath></defs>""",
            f'<path d="{notch}" fill="url(#foil{uid})" stroke="url(#gold{uid})" stroke-width="1.5"/>',
            f'<g clip-path="url(#cl{uid})"><rect class="sh" x="-200" y="0" width="160" height="{h}" fill="url(#sh{uid})" transform="skewX(-20)"/></g>',
            f'<line x1="{w-stub}" y1="16" x2="{w-stub}" y2="{h-16}" stroke="{GOLD_LO}" stroke-width="1.5" stroke-dasharray="3 5"/>',
            f'<text x="30" y="38" font-family="{SERIF}" font-size="10" letter-spacing="3.5" fill="{GOLD}">{esc(clip(kicker.upper(), 30))}</text>',
            f'<text x="30" y="{66 if sub else 72}" font-family="{SERIF}" font-size="{t_size}" font-weight="700" fill="url(#gold{uid})">{esc(clip(title, 34))}</text>']
    if sub:
        body.append(f'<text x="30" y="86" font-family="{SERIF}" font-style="italic" font-size="12" fill="{DIM}">{esc(clip(sub, 52))}</text>')
    cx = w - stub / 2
    body += [f'<text x="{cx}" y="44" text-anchor="middle" font-family="{SERIF}" font-size="10" letter-spacing="4" fill="{GOLD}">ADMIT</text>',
             f'<text x="{cx}" y="70" text-anchor="middle" font-family="{SERIF}" font-size="24" font-weight="700" fill="url(#gold{uid})">ONE</text>',
             f'<text class="blink" x="{cx}" y="88" text-anchor="middle" font-family="{SANS}" font-size="9" letter-spacing="2" fill="{DIM}">ENTER ›</text>']
    css = BASE_CSS + (f".sh{{animation:sh 5s ease-in-out infinite}}@keyframes sh{{0%,60%{{transform:skewX(-20deg) translateX(0)}}100%{{transform:skewX(-20deg) translateX({w+260}px)}}}}"
                      ".blink{animation:bl 2.2s ease-in-out infinite}@keyframes bl{50%{opacity:.35}}")
    return svg(w, h, "".join(body), f"{title}", css)


def ticket_files(data, outdir):
    files = []
    for i, r in enumerate(data["featured"][:4]):
        files.append(write(outdir, f"ticket-{i}.svg",
                           ticket(f"r{i}", f"Now showing · {r.get('language') or 'Code'}",
                                  r["name"], r.get("description") or "Now in production.")))
    from common import contact_items
    for k, label, handle in contact_items(data):
        files.append(write(outdir, f"btn-{k}.svg", ticket(k, f"Contact · {label}", handle, "")))
    return files
