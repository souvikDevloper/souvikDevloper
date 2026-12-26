"""Draws every picture in the profile README.

    pip install fonttools brotli uharfbuzz
    python tools/build_assets.py

Change a number in FACTS (or a poster's text), run it, commit assets/.
All lettering is converted to outlines, so it looks the same on every device.
"""
import io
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
# Rating histories are the public ones, read on 26 December 2026.
FACTS = {
    "leetcode": {
        "value": "2,824", "title": "LeetCode Guardian", "note": "341st of 897,632, top 0.04%",
        "history": [1507, 1506, 1534, 1502, 1456, 1495, 1522, 1599, 1554, 1715, 1840, 1912, 1976, 2054,
                    2134, 2245, 2317, 2372, 2471, 2550, 2587, 2552, 2612, 2648, 2648, 2700, 2737, 2765,
                    2783, 2811, 2830, 2837, 2838, 2846, 2836, 2822, 2824],
    },
    "codeforces": {
        "value": "2,599", "title": "Codeforces Grandmaster", "note": "Reached in 18 rated contests",
        "history": [490, 1000, 1378, 1628, 1619, 1753, 1779, 1824, 1935, 2069, 2192, 2063, 1950, 2131,
                    2362, 2406, 2515, 2599],
    },
    "codechef": {
        "value": "2,307", "title": "CodeChef 6-star, peak", "note": "48th in India, 94th worldwide",
        "history": [1691, 1627, 1849, 1980, 2031, 2084, 2139, 2188, 2198, 2247, 2302, 2307, 2292],
    },
}

# ---------------------------------------------------------------- colour
TAXI, TRAM, SKY, RIVER, NIGHT, ALTA = "#FFC21A", "#143D8C", "#BFE3F5", "#17614F", "#221B4B", "#C9301A"
INK, PAPER = "#17130A", "#FFFFFF"
THEMES = {
    "dark": dict(text="#F0F3F6", muted="#A3ACB6", empty="#1A212A", line="#3A434D", keep=TAXI, fill="#4C86F0"),
    "light": dict(text="#1F2328", muted="#59636E", empty="#E9EDF1", line="#C9D1D9", keep="#F2A900", fill="#3A73DD"),
}

# ---------------------------------------------------------------- type
STYLES = {"display": (112, 800), "strong": (100, 680), "body": (100, 500)}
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


def text(s, x, y, size, fill, style="body", anchor="start", extra=""):
    glyphs, upm = shape(s, style)
    scale = size / upm
    if anchor != "start":
        x -= measure(s, size, style) * (1 if anchor == "end" else 0.5)
    glyphset = font(style)[0]
    pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for name, advance, offset in glyphs:
        glyphset[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x + offset * scale, y)))
        x += advance * scale
    return f'<path fill="{fill}" {extra}d="{pen.getCommands()}"/>'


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
    return "".join(text(l, x, y + i * leading, size, fill, style) for i, l in enumerate(lines)), len(lines)


def svg(name, w, h, body, css, title):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
           f"<title>{title}</title><style>{css}{still}</style>{body}</svg>")
    (OUT / name).write_text(doc, encoding="utf-8")


# ---------------------------------------------------------------- hero
PIXELS = {
    "S": ".####|#....|#....|.###.|....#|....#|####.", "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "I": "###|.#.|.#.|.#.|.#.|.#.|###", "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.###.", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
}


def pixel_word(word):
    cells, col = set(), 0
    for letter in word:
        rows = PIXELS[letter].split("|")
        cells |= {(col + c, r) for r, row in enumerate(rows) for c, v in enumerate(row) if v == "#"}
        col += len(rows[0]) + 1
    return cells, col - 1


def hero(theme, narrow):
    """The name as a KV cache: every slot fills, then the policy evicts all but the name."""
    t = THEMES[theme]
    rng = random.Random(27)
    pitch, size = 16, 13
    first, w1 = pixel_word("SOUVIK")
    last, w2 = pixel_word("GHOSH")
    if narrow:
        cols, rows, width = 39, 21, 39 * pitch - 3
        x1, x2 = (cols - w1) // 2, (cols - w2) // 2
        kept = {(c + x1, r + 3) for c, r in first} | {(c + x2, r + 12) for c, r in last}
    else:
        cols, rows, width = 75, 13, 75 * pitch - 3
        x1 = (cols - (w1 + 4 + w2)) // 2
        kept = {(c + x1, r + 3) for c, r in first} | {(c + x1 + w1 + 4, r + 3) for c, r in last}
    square = f"h{size}v{size}h-{size}z"
    grid_h = rows * pitch - 3
    everything = [(c, r) for r in range(rows) for c in range(cols)]
    body = ['<path fill="{}" d="{}"/>'.format(t["empty"], "".join(f"M{c*pitch} {r*pitch}{square}" for c, r in everything))]
    css = ["@keyframes in{from{opacity:0}to{opacity:1}}@keyframes out{from{opacity:1}to{opacity:0}}",
           f"@keyframes keep{{from{{fill:{t['fill']}}}to{{fill:{t['keep']}}}}}",
           "@keyframes blip{0%,88%,100%{opacity:0}91%,95%{opacity:.85}}",
           f".o{{fill:{t['fill']};opacity:0}}.k{{fill:{t['keep']}}}.b{{fill:{t['fill']};opacity:0}}"]
    # The slots are grouped by the moment they fill and the moment they leave.
    sweep, groups, name = 1.1, {}, {}
    for c, r in everything:
        arrive = round(c / cols * sweep, 2)
        if (c, r) in kept:
            name.setdefault(arrive, []).append((c, r))
        else:
            groups.setdefault((arrive, rng.randrange(14)), []).append((c, r))
    path = lambda cells: "".join(f"M{c*pitch} {r*pitch}{square}" for c, r in cells)
    for (arrive, turn), cells in groups.items():
        body.append(f'<path class="o" style="animation:in .15s {arrive}s both,out .45s {1.7 + turn * .13:.2f}s forwards" d="{path(cells)}"/>')
    for arrive, cells in name.items():
        body.append(f'<path class="k" style="animation:in .15s {arrive}s both,keep .7s {2.1 + arrive * .7:.2f}s both" d="{path(cells)}"/>')
    for c, r in rng.sample([x for x in everything if x not in kept], 26 if narrow else 40):
        body.append(f'<path class="b" style="animation:blip {rng.uniform(7, 13):.1f}s {rng.uniform(4, 11):.1f}s infinite" d="{path([(c, r)])}"/>')

    words = "I work on what LLMs should remember, and what they can forget.".split()
    tints = [TAXI, "#4C86F0", "#F0603F"]
    fs, line_h = (37, 58) if narrow else (35, 0)
    gap = measure(" ", fs, "strong")
    lines, line, w = [], [], 0
    for word in words:
        ww = measure(word, fs, "strong") + gap
        if narrow and line and w + ww > width:
            lines.append((line, w))
            line, w = [], 0
        line.append((word, ww))
        w += ww
    lines.append((line, w))
    y, i = grid_h + 62, 0
    for line, w in lines:
        x = 0 if narrow else (width - w) / 2
        for word, ww in line:
            tint = .30 if theme == "dark" else .26
            body.append(f'<g style="animation:in .12s {3.1 + i * .13:.2f}s both"><rect x="{x:.1f}" y="{y - fs * .98:.1f}" width="{ww:.1f}" height="{fs * 1.36:.1f}" fill="{tints[i % 3]}" fill-opacity="{tint}"/>'
                        + text(word, x + gap / 2, y, fs, t["text"], "strong") + "</g>")
            x += ww
            i += 1
        y += line_h
    total = len(everything)
    caption = f"{total} cache slots. {len(kept)} kept, {total - len(kept)} evicted."
    cy = y + (6 if narrow else 58)
    body.append(text(caption, 0 if narrow else width / 2, cy, 25 if narrow else 21, t["muted"], "body", "start" if narrow else "middle"))
    svg(f"hero-{'narrow-' if narrow else ''}{theme}.svg", width, round(cy + 12), "".join(body), "".join(css), "Souvik Ghosh")


# ---------------------------------------------------------------- posters
PW, PH = 480, 368


def poster(name, title, copy, bg, fg, art, css=""):
    para, n = paragraph(copy, 28, 0, 19, fg, PW - 56, 25, "body")
    top = PH - 26 - (n - 1) * 25
    body = (f'<rect width="{PW}" height="{PH}" fill="{bg}"/>' + text(title, 27, 56, 37, fg, "display") + art
            + f'<g transform="translate(0 {top})">{para}</g>')
    svg(f"{name}.svg", PW, PH, body, css, title)


def raftkv():
    nodes = [(240, 102), (404, 140), (330, 222), (150, 222), (76, 140)]
    old, new = 0, 2
    css = ["@keyframes a{0%,44%{opacity:1}45%,97%{opacity:0}98%,100%{opacity:1}}"
           "@keyframes b{0%,54%{opacity:0}55%,96%{opacity:1}97%,100%{opacity:0}}"
           "@keyframes dead{0%,44%{opacity:0}45%,96%{opacity:1}97%,100%{opacity:0}}"
           "@keyframes vote{0%,45%{opacity:0}46%,48%{opacity:1}49%{opacity:0}50%,54%{opacity:1}55%,100%{opacity:0}}"
           ".a{animation:a 10s infinite}.b{opacity:0;animation:b 10s infinite}"
           ".dead{opacity:0;animation:dead 10s infinite}.vote{opacity:0;animation:vote 10s infinite}"]
    art = []
    for i, p in enumerate(nodes):
        for q in nodes[i + 1:]:
            art.append(f'<path d="M{p[0]} {p[1]}L{q[0]} {q[1]}" stroke="{INK}" stroke-opacity=".2" stroke-width="2"/>')

    def pulses(leader, cls, skip=()):
        out = []
        for j, q in enumerate(nodes):
            if j == leader or j in skip:
                continue
            dx, dy = q[0] - nodes[leader][0], q[1] - nodes[leader][1]
            css.append(f"@keyframes {cls}{j}{{0%{{transform:none;opacity:1}}70%{{transform:translate({dx}px,{dy}px);opacity:1}}71%,100%{{transform:translate({dx}px,{dy}px);opacity:0}}}}")
            out.append(f'<circle cx="{nodes[leader][0]}" cy="{nodes[leader][1]}" r="7" fill="{ALTA}" style="animation:{cls}{j} 1.25s infinite"/>')
        return "".join(out)

    art.append(f'<g class="a">{pulses(old, "p")}</g><g class="b">{pulses(new, "q", (old,))}</g>')
    for x, y in nodes:
        art.append(f'<circle cx="{x}" cy="{y}" r="19" fill="{TAXI}" stroke="{INK}" stroke-width="4"/>')
    lx, ly = nodes[old]
    nx, ny = nodes[new]
    art.append(f'<g class="a"><circle cx="{lx}" cy="{ly}" r="23" fill="{INK}"/>' + text("leader", lx + 34, ly - 6, 20, INK, "strong") + "</g>")
    art.append(f'<g class="dead"><circle cx="{lx}" cy="{ly}" r="21" fill="{TAXI}"/><path d="M{lx-11} {ly-11}l22 22m0-22l-22 22" stroke="{ALTA}" stroke-width="7"/>'
               + text("crashed", lx + 34, ly - 6, 20, INK, "strong") + "</g>")
    art.append('<g class="vote">' + "".join(f'<circle cx="{nodes[j][0]}" cy="{nodes[j][1]}" r="9" fill="{INK}"/>' for j in (1, 2, 3, 4)) + "</g>")
    art.append(f'<g class="b"><circle cx="{nx}" cy="{ny}" r="23" fill="{INK}"/>' + text("new leader", nx + 34, ny + 8, 20, INK, "strong") + "</g>")
    poster("raftkv", "RaftKV", "A key-value store in Go, with Raft written from scratch. 51.2K reads a second at 1.63 ms p99 on five nodes.",
           TAXI, INK, "".join(art), "".join(css))


def inferengine():
    lanes = [[7, 11, 7], [12, 5, 8], [5, 9, 11], [9, 13, 3], [4, 8, 13]]
    colours = [TAXI, "#FF9A82", "#8FD0FF", PAPER]
    pitch, art, k = 17, [], 0
    for r, lane in enumerate(lanes):
        c = 0
        for n in lane:
            art.append(f'<path fill="{colours[k % 4]}" d="' + "".join(f"M{28 + (c + i) * pitch} {88 + r * 31}h14v20h-14z" for i in range(n)) + '"/>')
            c, k = c + n, k + 1
        assert c == 25, f"lane {r} holds {c} tokens"
    span = 25 * pitch
    css = (f"@keyframes run{{0%{{transform:none}}76%,100%{{transform:translateX({span}px)}}}}"
           "@keyframes head{0%,76%{opacity:1}80%,100%{opacity:0}}"
           f".run{{transform:translateX({span}px);animation:run 8s steps(25) infinite}}.head{{opacity:0;animation:head 8s infinite}}")
    art.append(f'<svg x="28" y="80" width="{span + 1}" height="168"><g class="run"><rect width="{span + 4}" height="168" fill="{TRAM}"/><rect class="head" x="-1" width="3" height="160" fill="{PAPER}"/></g></svg>')
    poster("inferengine", "InferEngine", "An OpenAI-compatible LLM server. Its vLLM-backed path keeps 98.8% of raw vLLM throughput on an A100.",
           TRAM, PAPER, "".join(art), css)


def traceflow():
    # (row, start, length, belongs to the slow trace)
    spans = [(0, 28, 120, 0), (1, 52, 70, 0), (2, 70, 330, 1), (3, 92, 90, 1), (4, 186, 196, 1), (5, 214, 150, 1), (6, 250, 116, 0), (7, 270, 60, 0)]
    css = ["@keyframes drop{0%,46%{opacity:1}56%,100%{opacity:.16}}@keyframes tag{0%,48%{opacity:0}56%,100%{opacity:1}}"
           ".drop{opacity:.16;animation:drop 9s infinite}.tag{animation:tag 9s infinite}"]
    art = []
    for i, (row, x, n, slow) in enumerate(spans):
        y, s, e = 82 + row * 21, 3 + i * 2.5, 13 + i * 4
        css.append(f"@keyframes s{i}{{0%,{s}%{{transform:scaleX(0)}}{e}%,100%{{transform:scaleX(1)}}}}.s{i}{{transform-origin:{x}px 0;animation:s{i} 9s infinite}}")
        bar = f'<rect class="s{i}" x="{x}" y="{y}" width="{n}" height="15" fill="{ALTA if slow else INK}"/>'
        art.append(bar if slow else f'<g class="drop">{bar}</g>')
    art.append('<g class="tag">' + text("healthy, dropped", 160, 95, 18, INK, "strong") + text("slow, kept", 198, 159, 18, INK, "strong") + "</g>")
    poster("traceflow", "TraceFlow", "Tracing backend that keeps every slow or failed request and samples the rest. Takes in 128.8K spans a second.",
           SKY, INK, "".join(art), "".join(css))


def kvbridge():
    p, deck = 18, 196
    left = [(28 + c * p, 106 + r * p) for c in range(4) for r in range(5)]
    right0 = PW - 28 - 6 * p + 3
    sq = "h15v15h-15z"
    css, art = [], []
    art.append(f'<path fill="{TAXI}" d="' + "".join(f"M{x} {y}{sq}" for x, y in left) + '"/>')
    # Howrah Bridge, a few streets from IIEST: two towers, a cantilever truss, a hung deck.
    a, b, t1, t2, top = 104, right0 - 7, 168, 280, 104
    curve = lambda x: top + 34 * (1 - ((x - (t1 + t2) / 2) / ((t2 - t1) / 2)) ** 2)
    pts = [(x, deck - 14 - (deck - 14 - top) * (x - a) / (t1 - a)) for x in range(a, t1, 16)]
    pts += [(x, curve(x)) for x in range(t1, t2 + 1, 16)]
    pts += [(x, top + (deck - 14 - top) * (x - t2) / (b - t2)) for x in range(t2 + 16, b, 16)]
    pts.append((b, deck - 14))
    chord = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    web = "".join(f"M{x:.0f} {y:.0f}V{deck}" for x, y in pts)
    web += "".join(f"M{pts[i][0]:.0f} {pts[i][1]:.0f}L{pts[i+1][0]:.0f} {deck}" for i in range(len(pts) - 1))
    art.append(f'<path d="{web}" stroke="{PAPER}" stroke-opacity=".5" stroke-width="1.5" fill="none"/>'
               f'<path d="{chord}M{a} {deck}H{b}M{t1} {top}V{deck + 26}M{t2} {top}V{deck + 26}" stroke="{PAPER}" stroke-width="4" fill="none"/>')
    for c in range(6):
        go, land = 4 + c * 9, 20 + c * 9
        css.append(f"@keyframes t{c}{{0%,{go}%{{transform:none;opacity:0}}{go + .5}%{{opacity:1}}{land}%{{transform:translateX({b - a - 4}px);opacity:1}}{land + .5}%,100%{{transform:translateX({b - a - 4}px);opacity:0}}}}"
                   f"@keyframes r{c}{{0%,{land}%{{opacity:.2}}{land + 2}%,100%{{opacity:1}}}}")
        art.append(f'<rect x="{a - 8}" y="{deck - 13}" width="12" height="12" fill="{TAXI}" opacity="0" style="animation:t{c} 9s infinite linear"/>')
        art.append(f'<path fill="{PAPER}" style="animation:r{c} 9s infinite" d="' + "".join(f"M{right0 + c * p} {106 + r * p}{sq}" for r in range(5)) + '"/>')
    poster("kvbridge", "KVBridge", "Moves a small model's KV cache into a bigger one, 3x faster than prefill. Its own quality gates still say no.",
           RIVER, PAPER, "".join(art), "".join(css))


def nightjar():
    cols, rows, refused = 15, 5, {13, 27, 38, 44, 59, 70}
    css, art, order = [], [], 0
    art.append(f'<path fill="#130E30" d="M28 98H452V248H28zM60 98V84H112V98zM300 98V76H322V98zM330 98V82H400V98z"/>'
               f'<path fill="{PAPER}" d="M418 24a24 24 0 1 0 18 38a19 19 0 0 1-18-38z"/>')
    for i in range(cols * rows):
        x, y = 42 + (i % cols) * 27, 108 + (i // cols) * 28
        if i in refused:
            art.append(f'<rect x="{x + 1.5}" y="{y + 1.5}" width="15" height="17" fill="none" stroke="#FF6A4D" stroke-width="3"/>')
        else:
            at = order * .115
            css.append(f"@keyframes w{order}{{0%,{at / 12 * 100:.1f}%{{fill:#3A3270}}{at / 12 * 100 + 1.5:.1f}%,96%{{fill:{TAXI}}}100%{{fill:#3A3270}}}}")
            art.append(f'<rect x="{x}" y="{y}" width="18" height="20" fill="{TAXI}" style="animation:w{order} 12s infinite"/>')
            order += 1
    assert order == 69
    poster("nightjar", "Nightjar", "AI agents that moved 69 test files from Jest to Vitest alone in six hours, and refused the 6 they couldn't prove.",
           NIGHT, PAPER, "".join(art), "".join(css))


def chaar_minute():
    streets = "M0 118H480M0 206H480M96 74V250M214 74V250M352 74V250M214 162H480M0 162H96M282 162V250"
    route = "M96 226V206H214V162H352V130"
    length = 20 + 118 + 44 + 138 + 32
    css = ("@keyframes ring{from{transform:scale(.4);opacity:.9}to{transform:scale(2.3);opacity:0}}"
           ".ring{transform-origin:352px 130px;animation:ring 2s infinite}"
           f"@keyframes draw{{0%,8%{{stroke-dashoffset:{length}}}16%,100%{{stroke-dashoffset:0}}}}.draw{{stroke-dasharray:{length};animation:draw 9s infinite}}"
           "@keyframes walk{0%,18%{offset-distance:0%}80%,100%{offset-distance:100%}}"
           f'.walk{{offset-path:path("{route}");offset-rotate:0deg;offset-distance:100%;animation:walk 9s infinite linear}}'
           "@keyframes safe{0%,80%{opacity:0}84%,100%{opacity:1}}.safe{animation:safe 9s infinite}")
    others = "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{ALTA}" stroke="{PAPER}" stroke-width="3"/>' for x, y in [(40, 118), (160, 118), (436, 206), (282, 232)])
    art = (f'<path d="{streets}" stroke="{PAPER}" stroke-opacity=".22" stroke-width="9" fill="none"/>'
           f'<path class="draw" d="{route}" stroke="{TAXI}" stroke-width="6" fill="none"/>{others}'
           f'<circle class="ring" cx="352" cy="130" r="20" fill="none" stroke="{PAPER}" stroke-width="3"/>'
           f'<circle cx="352" cy="130" r="13" fill="{PAPER}"/><path d="M352 122v16M344 130h16" stroke="{ALTA}" stroke-width="5"/>'
           f'<g class="walk"><circle r="12" fill="{TAXI}" stroke="{INK}" stroke-width="4"/></g>'
           '<g class="safe">' + text("help is here", 376, 112 - 12, 18, PAPER, "strong") + "</g>")
    poster("chaar-minute", "Chaar Minute", "When a heart stops, it finds the trained neighbour who can walk there first. Real SOS to alert in 0.5 seconds.",
           ALTA, PAPER, art, css)


# ---------------------------------------------------------------- merged upstream
def upstream(theme, narrow):
    t = THEMES[theme]
    repos = [("PyTorch", 1, "#F0603F"), ("NVIDIA NemoClaw", 4, "#5FA83A"), ("DuckDB", 2, TAXI if theme == "dark" else "#E0A000"), ("Grafana", 1, "#4C86F0")]
    body, css = [], ["@keyframes go{0%{offset-distance:0%;opacity:0}6%,92%{opacity:1}100%{offset-distance:100%;opacity:0}}"]
    if narrow:
        w, h, step = 620, 470, 112
        body.append(f'<path d="M24 0V{h}" stroke="{t["line"]}" stroke-width="7"/>')
        for i, (name, n, colour) in enumerate(repos):
            y = 14 + i * step
            route = f"M24 {y}C24 {y+28} 74 {y+12} 74 {y+42}V{y+52}C74 {y+82} 24 {y+66} 24 {y+94}"
            body.append(branch(route, colour, i, css, t, (24, y + 94)))
            body.append(text(name, 108, y + 46, 42, t["text"], "display"))
            body.append(text(f"{n} pull request{'s' * (n > 1)} merged", 108, y + 78, 25, t["muted"]))
    else:
        w, h = 1197, 176
        widths = [250, 420, 262, 265]
        body.append(f'<path d="M0 {h-14}H{w}" stroke="{t["line"]}" stroke-width="7"/>')
        x = 0
        for i, ((name, n, colour), wide) in enumerate(zip(repos, widths)):
            y, top, a, b = h - 14, 96, x + 4, x + wide - 34
            route = f"M{a} {y}C{a+30} {y} {a+14} {top} {a+46} {top}H{b-46}C{b-14} {top} {b-30} {y} {b} {y}"
            body.append(branch(route, colour, i, css, t, (b, y)))
            body.append(text(name, a + 24, 40, 35, t["text"], "display"))
            body.append(text(f"{n} pull request{'s' * (n > 1)} merged", a + 25, 71, 22, t["muted"]))
            x += wide
    svg(f"upstream-{'narrow-' if narrow else ''}{theme}.svg", w, h, "".join(body), "".join(css), "Merged in PyTorch, NVIDIA NemoClaw, DuckDB and Grafana")


def branch(route, colour, i, css, t, end):
    css.append(f'.g{i}{{offset-path:path("{route}");offset-distance:50%;animation:go 5s {i * 1.1:.1f}s infinite both linear}}')
    return (f'<path d="{route}" stroke="{colour}" stroke-width="6" fill="none"/>'
            f'<circle class="g{i}" r="9" fill="{colour}" stroke="{t["text"]}" stroke-width="3"/>'
            f'<circle cx="{end[0]}" cy="{end[1]}" r="10" fill="{colour}"/>')


# ---------------------------------------------------------------- ratings
def rating(key, theme):
    t, f = THEMES[theme], FACTS[key]
    w, h, left, right, top, bottom = 400, 268, 6, 380, 128, 254
    hist = f["history"]
    lo, hi = min(hist), max(hist)
    pt = [(left + i * (right - left) / (len(hist) - 1), bottom - (v - lo) / (hi - lo) * (bottom - top)) for i, v in enumerate(hist)]
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pt)
    ex, ey = pt[-1]
    sx, sy = pt[0]
    steep = pt[1][1] < sy - 20  # the line climbs straight away, so the label goes beside it
    label_dx, label_dy = (24, 0) if steep else (0, -14)
    body = (text(f["value"], 0, 52, 62, t["text"], "display") + text(f["title"], 2, 86, 25, t["text"], "strong")
            + text(f["note"], 2, 113, 20, t["muted"])
            + f'<path d="M0 {bottom + 6}H{w}" stroke="{t["line"]}" stroke-width="1.5"/>'
            + f'<path d="{line}" fill="none" stroke="{t["keep"]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>'
            + f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="8" fill="{t["keep"]}"/>'
            + text(f"{hist[0]:,}", sx + label_dx, sy + label_dy, 18, t["muted"]))
    svg(f"{key}-{theme}.svg", w, h, body, "", f'{f["title"]}, {f["value"]}')


# ---------------------------------------------------------------- toolbox
LAYERS = [
    ("Product", "TypeScript, React, Node.js, Java, Spring Boot, FastAPI", ALTA, PAPER),
    ("Cloud", "AWS Lambda, Step Functions, Bedrock, DynamoDB, Docker", TAXI, INK),
    ("Systems", "Go, gRPC, Raft, ClickHouse, PostgreSQL, Redis, OpenTelemetry", SKY, INK),
    ("Models", "Python, PyTorch, Transformers, vLLM, LoRA, RAG, LightGBM", RIVER, PAPER),
    ("GPU", "CUDA, Triton, C++, KV caching, continuous batching", TRAM, PAPER),
]


def toolbox(narrow):
    w = 620 if narrow else 1197
    y, body = 0, []
    for name, items, bg, fg in LAYERS:
        if narrow:
            para, n = paragraph(items, 28, 0, 27, fg, w - 56, 36, "body")
            h = 78 + n * 36
            body.append(f'<rect y="{y}" width="{w}" height="{h}" fill="{bg}"/>' + text(name, 27, y + 50, 38, fg, "display")
                        + f'<g transform="translate(0 {y + 90})">{para}</g>')
        else:
            h = 72
            body.append(f'<rect y="{y}" width="{w}" height="{h}" fill="{bg}"/>' + text(name, 28, y + 48, 35, fg, "display")
                        + text(items, 262, y + 46, 26, fg))
            assert 262 + measure(items, 26) < w - 20, name
        y += h
    svg(f"toolbox{'-narrow' if narrow else ''}.svg", w, y, "".join(body), "", "Toolbox, from GPU kernels to product")


def button(name, label, bg, fg):
    w = round(measure(label, 24, "strong") + 48)
    svg(f"{name}.svg", w, 56, f'<rect width="{w}" height="56" fill="{bg}"/>' + text(label, 24, 36.5, 24, fg, "strong"), "", label)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for narrow in (False, True):
            hero(theme, narrow)
            upstream(theme, narrow)
        for key in FACTS:
            rating(key, theme)
    for draw in (raftkv, inferengine, traceflow, kvbridge, nightjar, chaar_minute):
        draw()
    toolbox(False)
    toolbox(True)
    button("linkedin", "Connect on LinkedIn", TAXI, INK)
    button("email", "Email me", TRAM, PAPER)
    print(f"Wrote {len(list(OUT.glob('*.svg')))} pictures to {OUT}")
