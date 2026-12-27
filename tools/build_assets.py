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
        "Souvik Ghosh. I build and fix the systems LLMs run on. Codeforces Grandmaster 2,599, LeetCode 2,824, "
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
    tag_size=(34, 19), name=108, name_y=(138, 235), role_size=29,
    role=[("I build and fix", 288), ("the systems LLMs run on.", 323)], pill=(56, 350, 20),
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
    tag_size=(36, 23), name=116, name_y=(140, 244), role_size=35,
    role=[("I build and fix", 303), ("the systems LLMs run on.", 345)], pill=(36, 374, 26),
    band=802, merged_label=(36, 858), merged_size=24, note=None, repo_size=31, repo_y=0,
    grid=[(36, 906), (222, 906), (36, 954), (222, 954)],
)


# ---------------------------------------------------------------- project cards
CW, CH = 412, 300


def card(name, title, blurb, number, caption, art, css, alt):
    """What it is, in one sentence. Then the number that proves it."""
    body = [f'<rect width="{CW}" height="{CH}" fill="{NIGHT}"/>', art,
            text(title, 24, 48, 28, CREAM, "display"),
            paragraph(blurb, 24, 79, 17, SOFT, CW - 46, 23, max_lines=3),
            text(number, 23, 232, 46, CREAM, "display", track=-1)]
    for i, line in enumerate(caption):
        body.append(text(line, 24, 256 + i * 19, 14.5, SOFT, "body"))
    svg(name, CW, CH, "".join(body), css, alt, 16)


def infer_engine():
    """Continuous batching: when one request finishes, the next one takes its lane at once."""
    rng = random.Random(5)
    colours = [CREAM, HAZE, CORAL, COBALT]
    art, css = [], ["@keyframes tok{0%,4%{opacity:.08}7%,86%{opacity:1}96%,100%{opacity:.08}}"
                    ".t{animation:tok 9s linear infinite}"]
    x0, y0, step = 238, 158, 15
    for lane in range(8):
        col, k = 0, lane
        while col < 10:
            run = min(rng.randint(3, 6), 10 - col)
            for c in range(col, col + run):
                art.append(f'<rect class="t" style="animation-delay:{c * .42 + lane * .05 - 4.4:.2f}s" x="{x0 + c * step}" '
                           f'y="{y0 + lane * step}" width="12" height="12" rx="2.5" fill="{colours[k % 4]}"/>')
            col += run
            k += rng.choice([1, 2, 3])
    card("inferengine.svg", "InferEngine",
         "An LLM server that speaks OpenAI's API, with a batching scheduler I wrote.",
         "98.8%", ["of raw vLLM speed, with", "vLLM running underneath"], "".join(art), "".join(css),
         "InferEngine: an LLM server that speaks OpenAI's API. 98.8% of raw vLLM speed with vLLM running underneath.")


def raft_kv():
    """Five nodes. The leader sends heartbeats, dies, and a follower takes over."""
    cx, cy, r = 318, 220, 54
    n = [(cx + r * math.sin(2 * math.pi * i / 5), cy - r * math.cos(2 * math.pi * i / 5)) for i in range(5)]
    css = ["@keyframes a{0%,44%{opacity:1}48%,96%{opacity:0}100%{opacity:1}}"
           "@keyframes b{0%,46%{opacity:0}50%,94%{opacity:1}98%,100%{opacity:0}}"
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
    for x, y in n:
        art.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{DEEP}" stroke="{HAZE}" stroke-width="2.5"/>')
    for i, cls in ((0, "a"), (2, "b")):
        art.append(f'<circle class="{cls}" cx="{n[i][0]:.1f}" cy="{n[i][1]:.1f}" r="13.5" fill="{CORAL}"/>')
    x, y = n[0]
    art.append(f'<path class="b" d="M{x - 6:.1f} {y - 6:.1f}l12 12m0-12l-12 12" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>')
    card("raftkv.svg", "RaftKV",
         "A database that keeps going when its leader dies. Raft from scratch, in Go.",
         "51K/s", ["reads from a five-node", "cluster on one laptop"], "".join(art), "".join(css),
         "RaftKV: a database that keeps going when its leader dies. Raft from scratch, in Go. 51 thousand reads a second.")


def nightjar():
    """75 test files. 69 light up as they are merged, 6 are refused."""
    refused = {8, 21, 34, 47, 59, 70}
    css = ["@keyframes on{0%{opacity:.1}3%,93%{opacity:1}100%{opacity:.1}}.f{animation:on 12s linear infinite both}"]
    art, k = [], 0
    for i in range(75):
        x, y = 238 + (i % 15) * 10.2, 158 + (i // 15) * 24
        if i in refused:
            art.append(f'<rect x="{x + .9:.1f}" y="{y + .9:.1f}" width="5.8" height="18.2" rx="1.8" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
        else:
            art.append(f'<rect class="f" style="animation-delay:{k * .085 - 6.2:.2f}s" x="{x:.1f}" y="{y:.1f}" width="7.6" height="20" rx="2" fill="{CREAM}"/>')
            k += 1
    card("nightjar.svg", "Nightjar",
         "AI agents that do the migration nobody wants to do, and refuse what they can't prove.",
         "69 of 75", ["test files moved in 6 hours,", "alone, for $3.43"], "".join(art), "".join(css),
         "Nightjar: AI agents that moved 69 of 75 test files from Jest to Vitest in six hours, alone, for 3.43 dollars.")


def chaar_minute():
    """An SOS goes out; the neighbour who can walk there first starts walking."""
    css = ["@keyframes ring{from{transform:scale(.4);opacity:.9}to{transform:scale(2.5);opacity:0}}"
           "@keyframes walk{0%,12%{stroke-dashoffset:1}62%,94%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}"
           ".ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}"
           ".walk{stroke-dasharray:1;animation:walk 8s ease-in-out -5s infinite}"]
    art = ['<clipPath id="map"><path d="M232 162a16 16 0 0 1 16-16H412V300H232z"/></clipPath><g clip-path="url(#map)">'
           f'<rect x="232" y="146" width="180" height="154" fill="{DEEP}" opacity=".55"/>'
           f'<path fill="none" stroke="{NIGHT}" stroke-width="9" d="M232 186H412M232 232H412M232 276H412M262 146V300M312 146V300M362 146V300M312 232L262 276"/>']
    sos, who = (362, 186), (262, 262)
    art.append(f'<path class="walk" pathLength="1" fill="none" stroke="{CREAM}" stroke-width="5" stroke-linejoin="round" '
               f'd="M{who[0]} {who[1]}V232H312V186H{sos[0]}"/>')
    for x, y in ((362, 254), (312, 276), (396, 232)):
        art.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{NIGHT}" stroke="{HAZE}" stroke-width="2.5"/>')
    for d in (0, .8, 1.6):
        art.append(f'<circle class="ring" style="animation-delay:-{d}s" cx="{sos[0]}" cy="{sos[1]}" r="15" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    art.append(f'<circle cx="{sos[0]}" cy="{sos[1]}" r="13" fill="{CORAL}"/>'
               f'<path d="M{sos[0]} {sos[1] - 6}v12m-6-6h12" stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round"/>'
               f'<circle cx="{who[0]}" cy="{who[1]}" r="9" fill="{CREAM}"/></g>')
    card("chaar-minute.svg", "Chaar Minute",
         "When a heart stops, it finds the trained neighbour who can walk there first.",
         "0.5 s", ["from the SOS tap to", "that neighbour's phone"], "".join(art), "".join(css),
         "Chaar Minute: when a heart stops, it finds the trained neighbour who can walk there first. Half a second from SOS to their phone.")


# ---------------------------------------------------------------- story rows
# Name, small line, and a sentence. The part between *stars* is what a skimming reader should catch.
ROWS = [
    ("pytorch", "PyTorch", "C++ and CUDA",
     "One negative number could make it *write outside its own memory.* Now it stops with an error."),
    ("nemoclaw", "NVIDIA NemoClaw", "TypeScript, 4 merged PRs",
     "A machine out of memory *looked like a bug in the code.* Now the tests can tell them apart."),
    ("duckdb", "DuckDB", "C++, 2 merged PRs",
     "A query came back with *0 rows. The right answer was 5,000.* Now that's what you get."),
    ("grafana", "Grafana", "Go",
     "It threw away the tags that show *where a MySQL query came from.* Now they reach the database."),
    ("amazon", "Top 10 in India", "Amazon ML Challenge 2026",
     "10 million messy records, 1.7 million real businesses. *Three of us matched them.*"),
    ("accenture", "Accenture", "Software intern, May to July 2026",
     "Java services that bring new suppliers on board. *Failed messages get recovered,* duplicates do nothing."),
    ("paper", "Research paper", "In preparation",
     "Trim an LLM's memory and it can *keep thinking and never answer.* I'm working out why, and how to fix it."),
]
THEMES = {"dark": ("#F0F6FC", "#9BA5B0", "#30363D", CORAL), "light": ("#1F2328", "#59636E", "#D1D9E0", "#D8421C")}


def rich(s, x, y, size, width, leading, plain, bright):
    """Wrapped text where *starred* words are bolder and brighter. Returns the drawing and the line count."""
    words, on = [], False
    for part in s.split("*"):
        words += [(w, on) for w in part.split()]
        on = not on
    space, lines, line, used = measure("n n", size) - measure("nn", size), [], [], 0
    for word, strong in words:
        w = measure(word, size, "strong" if strong else "body")
        if line and used + w > width:
            lines.append(line)
            line, used = [], 0
        line.append((word, strong, used))
        used += w + space
    lines.append(line)
    out = [text(word, x + dx, y + i * leading, size, bright if strong else plain, "strong" if strong else "body")
           for i, ln in enumerate(lines) for word, strong, dx in ln]
    return "".join(out), len(lines)


def row(key, name, small, story, link, first):
    for theme, (bright, plain, line, accent) in THEMES.items():
        line = "none" if first else line          # GitHub already draws one under the heading
        arrow = lambda x, y: (f'<path d="M{x} {y}h15m-6-6l6 6l-6 6" fill="none" stroke="{accent}" stroke-width="2.6" '
                              f'stroke-linecap="round" stroke-linejoin="round"/>') if link else ""
        # wide: name on the left, story on the right
        story_svg, n = rich(story, 340, 41, 18.5, 466, 26, plain, bright)
        if n > 2:
            raise ValueError(f"{key}: {n} lines")
        svg(f"row-{key}-{theme}.svg", 846, 92,
            f'<rect width="846" height="1.2" fill="{line}"/>' + text(name, 0, 43, 28, bright, "display")
            + text(small, 1, 68, 15.5, plain, "body") + story_svg + arrow(828, 47), "", f"{name}. {story.replace('*', '')}")
        # narrow: story under the name
        story_svg, n = rich(story, 0, 89, 18, 340, 25, plain, bright)
        h = 89 + (n - 1) * 25 + 24
        svg(f"row-{key}-narrow-{theme}.svg", 343, h,
            f'<rect width="343" height="1.2" fill="{line}"/>' + text(name, 0, 37, 26, bright, "display")
            + text(small, 1, 60, 15.5, plain, "body") + story_svg + arrow(325, 29), "", f"{name}. {story.replace('*', '')}")


# ---------------------------------------------------------------- toolbox
def toolbox(name, w, lines, pad, gap):
    """Every line is set as large as it can be and still fit, so the block has straight edges on both sides."""
    y, body = pad, []
    for words, colour in lines:
        natural = sum(measure(t, 100, "display") for t in words) + 42 * (len(words) - 1)
        size = 100 * (w - 2 * pad) / natural
        y += size * .72
        x = pad
        for t in words:
            body.append(text(t, x, y, size, colour, "display"))
            x += measure(t, size, "display") + size * .42
        y += gap
    h = round(y - gap + pad)
    svg(name, w, h, f'<rect width="{w}" height="{h}" fill="{NIGHT}"/>' + "".join(body), "",
        "Tools: " + ", ".join(t for words, _ in lines for t in words), 20)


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
    for r in ROWS:
        row(*r, link=r[0] in ("pytorch", "nemoclaw", "duckdb", "grafana"), first=r[0] in ("pytorch", "amazon"))
    toolbox("tools.svg", 846, [
        (["Python", "C++", "Go", "Java", "TypeScript"], CREAM),
        (["PyTorch", "vLLM", "CUDA", "Triton", "Transformers"], CORAL),
        (["gRPC", "FastAPI", "Spring Boot", "ClickHouse", "DynamoDB"], HAZE),
        (["AWS", "Docker", "Linux", "OpenTelemetry", "Prometheus"], SOFT)], 34, 24)
    toolbox("tools-narrow.svg", 343, [
        (["Python", "C++", "Go"], CREAM), (["Java", "TypeScript"], CREAM),
        (["PyTorch", "vLLM", "CUDA"], CORAL), (["Triton", "Transformers"], CORAL),
        (["gRPC", "FastAPI", "DynamoDB"], HAZE), (["Spring Boot", "ClickHouse"], HAZE),
        (["AWS", "Docker", "Linux"], SOFT), (["OpenTelemetry", "Prometheus"], SOFT)], 22, 15)
    button("linkedin.svg", "Connect on LinkedIn", CORAL, NIGHT)
    button("email.svg", "Email me", COBALT, "#FFFFFF")
