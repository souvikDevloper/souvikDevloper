"""Draws every picture in the profile README.

    pip install fonttools brotli uharfbuzz
    python tools/build_assets.py

Change a number in RATINGS (or a card's text), run it, commit assets/.
All lettering is converted to outlines, so it looks the same on every device.
"""
import io
import math
import random
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ---------------------------------------------------------------- facts
# Public rating histories, one value per rated contest, read on 26 December 2026.
RATINGS = {
    "leetcode": [1507, 1506, 1534, 1502, 1456, 1495, 1522, 1599, 1554, 1715, 1840, 1912, 1976, 2054,
                 2134, 2245, 2317, 2372, 2471, 2550, 2587, 2552, 2612, 2648, 2648, 2700, 2737, 2765,
                 2783, 2811, 2830, 2837, 2838, 2846, 2836, 2822, 2824],
    "codeforces": [490, 1000, 1378, 1628, 1619, 1753, 1779, 1824, 1935, 2069, 2192, 2063, 1950, 2131,
                   2362, 2406, 2515, 2599],
    "codechef": [1691, 1627, 1849, 1980, 2031, 2084, 2139, 2188, 2198, 2247, 2302, 2307],
}
MERGED_IN = ["PyTorch", "NVIDIA NemoClaw", "DuckDB", "Grafana"]

# ---------------------------------------------------------------- colour
NIGHT, DEEP, COBALT, HAZE = "#0A1134", "#16277F", "#2B50D8", "#6C90FF"
CORAL, CREAM, SOFT = "#FF6B45", "#FFF2E0", "#B7C6FF"

# ---------------------------------------------------------------- type
STYLES = {"poster": (125, 850), "display": (116, 780), "strong": (104, 680), "body": (100, 500)}
_fonts = {}


def font(style):
    if style not in _fonts:
        width, weight = STYLES[style]
        tt = TTFont(ROOT / "tools/fonts/archivo.woff2")
        tt = instantiateVariableFont(tt, {"wdth": width, "wght": weight})
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        _fonts[style] = (tt.getGlyphSet(), tt.getGlyphOrder(), hb.Font(hb.Face(buf.getvalue())), tt["head"].unitsPerEm)
    return _fonts[style]


def shape(text, style):
    _, order, hbf, upm = font(style)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbf, buf, {"kern": True, "liga": False})
    glyphs = [(order[i.codepoint], p.x_advance, p.x_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    if any(name == ".notdef" for name, _, _ in glyphs):
        raise ValueError(f"The font has no glyph for part of {text!r}")
    return glyphs, upm


def measure(text, size, style="body"):
    glyphs, upm = shape(text, style)
    return sum(a for _, a, _ in glyphs) * size / upm


def text(s, x, y, size, fill, style="body", anchor="start", extra="", track=0):
    glyphs, upm = shape(s, style)
    scale = size / upm
    if anchor != "start":
        x -= (measure(s, size, style) + track * (len(glyphs) - 1)) * (1 if anchor == "end" else 0.5)
    glyphset = font(style)[0]
    pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for name, advance, offset in glyphs:
        glyphset[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x + offset * scale, y)))
        x += advance * scale + track
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def paragraph(s, x, y, size, fill, width, leading, style="body", max_lines=3):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and measure(trial, size, style) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    lines.append(line)
    if len(lines) > max_lines:
        raise ValueError(f"{len(lines)} lines, only {max_lines} fit: {s!r}")
    return "".join(text(l, x, y + i * leading, size, fill, style) for i, l in enumerate(lines))


def svg(name, w, h, body, css, title, radius=0):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    clip = f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>' if radius else ""
    body = f'<g clip-path="url(#frame)">{body}</g>' if radius else body
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
           f"<title>{title}</title><style>{css}{still}</style>{clip}{body}</svg>")
    (OUT / name).write_text(doc, encoding="utf-8")


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


# ---------------------------------------------------------------- hero
def crag(rng, a, b, steps, rough):
    """A jagged line from a to b, used only for the drawn descents, never for the ratings."""
    out = []
    for i in range(1, steps + 1):
        f = i / steps
        wobble = 0 if i == steps else rng.uniform(-rough, rough)
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + wobble))
    return out


def hero(name, w, h, L):
    """Three mountains. Each climb is a real rating history; the summit is where it stands today."""
    rng = random.Random(11)
    top, floor = L["scale"]                       # y of rating 2,824 and of rating 400
    y_of = lambda r: floor - (r - 400) / (2824 - 400) * (floor - top)
    css = [
        "@keyframes rise{from{transform:translateY(190px)}}"
        "@keyframes draw{from{stroke-dashoffset:1}}"
        "@keyframes show{from{opacity:0;transform:translateY(8px)}}"
        "@keyframes blink{50%{opacity:.15}}"
        ".sun{animation:rise 2.6s cubic-bezier(.16,1,.3,1) both}"
        ".lit{stroke-dasharray:1;animation:draw 1.9s cubic-bezier(.6,0,.2,1) both}"
        ".tag{animation:show .6s ease-out both}"
        ".star{animation:blink 5s ease-in-out infinite}"
    ]
    b = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/>'
         f'<stop offset=".62" stop-color="#1C2F98"/><stop offset="1" stop-color="{COBALT}"/></linearGradient></defs>',
         f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    for _ in range(L["stars"]):
        x, y = rng.uniform(20, w - 20), rng.uniform(16, L["star_floor"])
        if any(ax <= x <= bx and ay <= y <= by for ax, ay, bx, by in L["quiet"]):
            continue
        b.append(f'<circle class="star" style="animation-delay:-{rng.uniform(0, 5):.1f}s" cx="{x:.0f}" cy="{y:.0f}" '
                 f'r="{rng.choice([1.2, 1.6, 2.2])}" fill="{CREAM}" opacity=".75"/>')
    sx, sy, sr = L["sun"]
    b.append(f'<g class="sun"><circle cx="{sx}" cy="{sy}" r="{sr * 1.34:.0f}" fill="{CORAL}" opacity=".13"/>'
             f'<circle cx="{sx}" cy="{sy}" r="{sr * 1.15:.0f}" fill="{CORAL}" opacity=".2"/>'
             f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{CORAL}"/></g>')

    tags = []
    for i, m in enumerate(L["peaks"]):
        data = RATINGS[m["key"]]
        x0, x1 = m["x"]
        climb = [(x0 + (x1 - x0) * k / (len(data) - 1), y_of(r)) for k, r in enumerate(data)]
        summit = climb[-1]
        left = [(-10, m["left"])] + crag(rng, (-10, m["left"]), climb[0], 6, 7)[:-1]
        right = crag(rng, summit, m["valley"], 7, 9) + crag(rng, m["valley"], (w + 10, m["right"]), 4, 8)
        b.append(f'<polygon fill="{m["fill"]}" points="{pts(left + climb + right + [(w + 10, h), (-10, h)])}"/>')
        # the face turned away from the light
        spine = crag(rng, summit, (summit[0] - 14, h), 9, 0)
        spine = [(x + (13 if k % 2 else -13), y) for k, (x, y) in enumerate(spine)]
        b.append(f'<polygon fill="{NIGHT}" opacity=".26" points="{pts([summit] + spine + [(w + 10, h)] + right[::-1])}"/>')
        b.append(f'<polyline class="lit" style="animation-delay:{.35 + i * .25:.2f}s" pathLength="1" fill="none" '
                 f'stroke="{CREAM}" stroke-width="{L["line"]}" stroke-linejoin="round" stroke-linecap="round" points="{pts(climb)}"/>')
        tx, ty, anchor = m["tag"]
        big, small = L["tag_size"]
        tags.append(
            f'<g class="tag" style="animation-delay:{1.7 + i * .25:.2f}s">'
            f'<circle cx="{summit[0]:.1f}" cy="{summit[1]:.1f}" r="{L["line"] * 2.3:.1f}" fill="{CREAM}"/>'
            f'<circle cx="{summit[0]:.1f}" cy="{summit[1]:.1f}" r="{L["line"] * 1.1:.1f}" fill="{NIGHT}"/>'
            + text(m["value"], tx, ty, big, CREAM, "display", anchor)
            + text(m["label"], tx, ty + small * 1.32, small, CREAM, "strong", anchor) + "</g>")

    band = L["band"]
    hills = [(-10, band + 16)] + crag(rng, (-10, band + 16), (w * .3, band - 10), 5, 7) + \
        crag(rng, (w * .3, band - 10), (w * .72, band + 14), 6, 8) + crag(rng, (w * .72, band + 14), (w + 10, band - 14), 5, 7)
    b.append(f'<polygon fill="{NIGHT}" points="{pts(hills + [(w + 10, h), (-10, h)])}"/>')
    b += tags

    mx = L["margin"]
    for line, y in zip(("Souvik", "Ghosh"), L["name_y"]):
        b.append(text(line, mx - 5, y, L["name"], CREAM, "poster", track=-2))
    for line, y in L["role"]:
        b.append(text(line, mx, y, L["role_size"], SOFT, "strong"))

    px, py, psize = L["pill"]
    pw, ph = measure("Open to 2027 new grad roles", psize, "strong") + psize * 1.7, psize * 1.95
    b.append(f'<rect x="{px}" y="{py}" width="{pw:.0f}" height="{ph:.0f}" rx="{ph / 2:.0f}" fill="{CORAL}"/>'
             + text("Open to 2027 new grad roles", px + pw / 2, py + ph * .67, psize, NIGHT, "strong", "middle"))
    if L["note"]:
        b.append(text("The ridges are my real rating history", *L["note"], L["merged_size"], SOFT, "body", "end"))

    size = L["repo_size"]
    lx, ly = L["merged_label"]
    b.append(text("My code is merged in", lx, ly, L["merged_size"], SOFT, "body"))
    if L["grid"]:
        for (gx, gy), repo in zip(L["grid"], MERGED_IN):
            b.append(text(repo, gx, gy, size, CREAM, "display"))
    else:
        widths = [measure(r, size, "display") for r in MERGED_IN]
        gap = (w - 2 * mx - sum(widths)) / (len(widths) - 1)
        x = mx
        for repo, rw in zip(MERGED_IN, widths):
            b.append(text(repo, x, L["repo_y"], size, CREAM, "display"))
            x += rw + gap
    svg(name, w, h, "".join(b), "".join(css),
        "Souvik Ghosh. LLM inference and distributed systems. Codeforces Grandmaster 2,599, LeetCode 2,824, "
        "CodeChef 2,307. Code merged in PyTorch, NVIDIA NemoClaw, DuckDB and Grafana.", L["radius"])


HERO_WIDE = dict(
    scale=(176, 604), stars=60, star_floor=230, quiet=[(0, 40, 560, 420), (570, 120, 850, 240), (900, 40, 1160, 120)],
    sun=(918, 268, 136), line=3.4, radius=24, margin=56,
    peaks=[
        dict(key="leetcode", x=(590, 1016), left=530, valley=(1130, 330), right=300, fill=HAZE,
             value="2,824", label="LeetCode, top 0.04%", tag=(1040, 82, "middle")),
        dict(key="codeforces", x=(496, 824), left=600, valley=(970, 410), right=470, fill=COBALT,
             value="2,599", label="Codeforces Grandmaster", tag=(796, 172, "end")),
        dict(key="codechef", x=(860, 1108), left=600, valley=(1184, 380), right=400, fill=DEEP,
             value="2,307", label="CodeChef 6-star", tag=(1072, 366, "end")),
    ],
    tag_size=(34, 19), name=108, name_y=(138, 235), role_size=27,
    role=[("LLM inference and", 290), ("distributed systems", 323)], pill=(56, 350, 20),
    band=542, merged_label=(56, 590), merged_size=19, note=(1144, 590), repo_size=31, repo_y=630, grid=None,
)
HERO_NARROW = dict(
    scale=(536, 850), stars=60, star_floor=500, quiet=[(0, 40, 600, 440), (300, 440, 600, 520), (40, 490, 250, 570)],
    sun=(392, 632, 112), line=3.4, radius=20, margin=36,
    peaks=[
        dict(key="leetcode", x=(130, 440), left=770, valley=(540, 660), right=640, fill=HAZE,
             value="2,824", label="LeetCode, top 0.04%", tag=(566, 464, "end")),
        dict(key="codeforces", x=(60, 268), left=850, valley=(390, 710), right=750, fill=COBALT,
             value="2,599", label="Codeforces GM", tag=(238, 540, "end")),
        dict(key="codechef", x=(360, 524), left=850, valley=(580, 690), right=700, fill=DEEP,
             value="2,307", label="CodeChef 6-star", tag=(566, 706, "end")),
    ],
    tag_size=(36, 23), name=116, name_y=(140, 244), role_size=33,
    role=[("LLM inference and", 304), ("distributed systems", 344)], pill=(36, 374, 26),
    band=802, merged_label=(36, 858), merged_size=24, note=None, repo_size=31, repo_y=0,
    grid=[(36, 906), (222, 906), (36, 954), (222, 954)],
)


# ---------------------------------------------------------------- project cards
CW, CH = 412, 258


def card(name, title, number, caption, blurb, art, css, alt, tint=NIGHT):
    body = [f'<rect width="{CW}" height="{CH}" fill="{tint}"/>', art,
            text(number, 22, 56, 40, CREAM, "display", track=-1)]
    for i, line in enumerate(caption):
        body.append(text(line, 23, 80 + i * 18, 14, SOFT, "body"))
    body.append(text(title, 22, 188, 25, CREAM, "display"))
    body.append(paragraph(blurb, 23, 213, 15, SOFT, CW - 44, 20, max_lines=2))
    svg(name, CW, CH, "".join(body), css, alt, 16)


def infer_engine():
    """Continuous batching: when one request finishes, the next one takes its lane at once."""
    rng = random.Random(5)
    colours = [CREAM, HAZE, CORAL, COBALT]
    art, css = [], ["@keyframes tok{0%,4%{opacity:.08}7%,86%{opacity:1}96%,100%{opacity:.08}}"
                    ".t{animation:tok 9s linear infinite}"]
    x0, y0, step = 230, 24, 15
    for lane in range(8):
        col, k = 0, lane
        while col < 11:
            run = min(rng.randint(3, 6), 11 - col)
            for c in range(col, col + run):
                art.append(f'<rect class="t" style="animation-delay:{c * .42 + lane * .05 - 9:.2f}s" x="{x0 + c * step}" '
                           f'y="{y0 + lane * step}" width="12" height="12" rx="2.5" fill="{colours[k % 4]}"/>')
            col += run
            k += rng.choice([1, 2, 3])
    card("inferengine.svg", "InferEngine", "98.8%",
         ["of raw vLLM throughput,", "through its vLLM gateway"],
         "OpenAI-compatible LLM server with its own batching scheduler and KV-cache accounting.",
         "".join(art), "".join(css),
         "InferEngine, an OpenAI-compatible LLM server. Its vLLM gateway keeps 98.8% of raw vLLM throughput on an A100.")


def raft_kv():
    """Five nodes. The leader sends heartbeats, dies, and a follower takes over."""
    cx, cy, r = 322, 86, 56
    n = [(cx + r * math.sin(2 * math.pi * i / 5), cy - r * math.cos(2 * math.pi * i / 5)) for i in range(5)]
    css = ["@keyframes a{0%,44%{opacity:1}48%,96%{opacity:0}100%{opacity:1}}"
           "@keyframes b{0%,50%{opacity:0}54%,94%{opacity:1}98%,100%{opacity:0}}"
           ".a{animation:a 9s linear infinite}.b{opacity:0;animation:b 9s linear infinite}"]
    art = [f'<line x1="{n[i][0]:.1f}" y1="{n[i][1]:.1f}" x2="{n[j][0]:.1f}" y2="{n[j][1]:.1f}" stroke="{COBALT}" stroke-width="1.5"/>'
           for i in range(5) for j in range(i + 1, 5)]
    for lead, cls in ((0, "a"), (2, "b")):
        for j in range(5):
            if j == lead or (cls == "b" and j == 0):
                continue
            dx, dy = n[j][0] - n[lead][0], n[j][1] - n[lead][1]
            key = f"p{lead}{j}"
            css.append(f"@keyframes {key}{{to{{transform:translate({dx:.1f}px,{dy:.1f}px)}}}}"
                       f".{key}{{animation:{key} 1.125s ease-in-out infinite}}")
            art.append(f'<g class="{cls}"><circle class="{key}" cx="{n[lead][0]:.1f}" cy="{n[lead][1]:.1f}" r="4" fill="{CREAM}"/></g>')
    for i, (x, y) in enumerate(n):
        art.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12.5" fill="{DEEP}" stroke="{HAZE}" stroke-width="2.5"/>')
    for i, cls in ((0, "a"), (2, "b")):
        art.append(f'<circle class="{cls}" cx="{n[i][0]:.1f}" cy="{n[i][1]:.1f}" r="14" fill="{CORAL}"/>')
    x, y = n[0]
    art.append(f'<path class="b" d="M{x - 6:.1f} {y - 6:.1f}l12 12m0-12l-12 12" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>')
    card("raftkv.svg", "RaftKV", "51K/s",
         ["reads at 1.63 ms p99, five", "durable nodes on one laptop"],
         "Replicated key-value store in Go. Raft from scratch: elections, log, snapshots, crash recovery.",
         "".join(art), "".join(css),
         "RaftKV, a replicated key-value store in Go with Raft written from scratch. 51 thousand reads a second at 1.63 ms p99.")


def nightjar():
    """75 test files. 69 light up as they are merged, 6 are refused."""
    refused = {8, 21, 34, 47, 59, 70}
    css = ["@keyframes on{0%{opacity:.1}3%,93%{opacity:1}100%{opacity:.1}}.f{animation:on 12s linear infinite both}"]
    art, k = [], 0
    for i in range(75):
        x, y = 212 + (i % 15) * 12, 24 + (i // 15) * 24
        if i in refused:
            art.append(f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="7" height="18" rx="2" fill="none" stroke="{CORAL}" stroke-width="2"/>')
        else:
            art.append(f'<rect class="f" style="animation-delay:{k * .085 - 6.2:.2f}s" x="{x:.1f}" y="{y:.1f}" width="9" height="20" rx="2.5" fill="{CREAM}"/>')
            k += 1
    card("nightjar.svg", "Nightjar", "69 of 75",
         ["test files migrated, alone,", "in 6 hours, for $3.43"],
         "AI agents that move tests from Jest to Vitest, and refuse any file they can't prove.",
         "".join(art), "".join(css),
         "Nightjar, AI agents that migrated 69 of 75 test files from Jest to Vitest in six unattended hours for 3.43 dollars.")


def chaar_minute():
    """An SOS goes out; the neighbour who can walk there first starts walking."""
    css = ["@keyframes ring{from{transform:scale(.4);opacity:.9}to{transform:scale(2.7);opacity:0}}"
           "@keyframes walk{0%,12%{stroke-dashoffset:1}62%,94%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}"
           ".ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}"
           ".walk{stroke-dasharray:1;animation:walk 8s ease-in-out -5s infinite}"]
    street = f'stroke="{DEEP}" stroke-width="9" stroke-linecap="square"'
    art = [f'<path fill="none" {street} d="M220 46H412M220 104H412M220 146H412M236 0V146M292 0V146M348 0V146M394 0V146M292 104L240 146"/>']
    sos, who = (370, 46), (236, 128)
    art.append(f'<path class="walk" pathLength="1" fill="none" stroke="{CREAM}" stroke-width="5" stroke-linejoin="round" '
               f'd="M{who[0]} {who[1]}V104H292V46H{sos[0]}"/>')
    for x, y in ((394, 124), (264, 146), (320, 104)):
        art.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{NIGHT}" stroke="{HAZE}" stroke-width="2.5"/>')
    for d in (0, .8, 1.6):
        art.append(f'<circle class="ring" style="animation-delay:-{d}s" cx="{sos[0]}" cy="{sos[1]}" r="15" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    art.append(f'<circle cx="{sos[0]}" cy="{sos[1]}" r="13" fill="{CORAL}"/>'
               f'<path d="M{sos[0]} {sos[1] - 6}v12m-6-6h12" stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round"/>'
               f'<circle cx="{who[0]}" cy="{who[1]}" r="9" fill="{CREAM}"/>')
    card("chaar-minute.svg", "Chaar Minute", "0.5 s",
         ["from SOS to the nearest", "trained neighbour's phone"],
         "When a heart stops, it finds who can walk there first, while a Hindi voice coaches CPR.",
         "".join(art), "".join(css),
         "Chaar Minute, a live app that alerts the nearest CPR-trained neighbour half a second after an SOS.")


# ---------------------------------------------------------------- buttons
def button(name, label, bg, fg):
    h, size = 44, 17
    w = round(measure(label, size, "strong") + 44)
    body = f'<rect width="{w}" height="{h}" rx="22" fill="{bg}"/>' + text(label, w / 2, 28, size, fg, "strong", "middle")
    svg(name, w, h, body, "", label)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero("hero.svg", 1200, 660, HERO_WIDE)
    hero("hero-narrow.svg", 600, 988, HERO_NARROW)
    infer_engine()
    raft_kv()
    nightjar()
    chaar_minute()
    button("linkedin.svg", "Connect on LinkedIn", CORAL, NIGHT)
    button("email.svg", "Email me", COBALT, "#FFFFFF")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:22} {f.stat().st_size / 1024:6.1f} KB")
