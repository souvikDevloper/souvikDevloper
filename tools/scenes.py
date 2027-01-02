"""The animated scenes below the banner. Run tools/build_assets.py, which calls draw_all()."""
import math
import random

from build_assets import (CORAL, COBALT, CREAM, DEEP, HAZE, NIGHT, SOFT, measure, pts, svg, text)

WIDE, NARROW = 846, 343
R = 18


def opener(x, y, colour, back=NIGHT):
    """The small arrow that says: this picture opens."""
    return (f'<g class="op"><circle cx="{x}" cy="{y}" r="13" fill="{back}" fill-opacity=".72" stroke="{colour}" stroke-width="2" stroke-opacity=".6"/>'
            f'<path d="M{x - 5} {y - 2}l5 5l5-5" fill="none" stroke="{colour}" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round"/></g>')


OPEN_CSS = "@keyframes op{50%{transform:translateY(3px)}}.op{animation:op 2.4s ease-in-out infinite}"


def project(key, title, number, caption, art, css, alt, bg, ink=CREAM, soft=SOFT):
    """Name, one number, and a scene. art(narrow) returns the drawing for that layout."""
    for narrow in (False, True):
        w, h = (NARROW, 288) if narrow else (WIDE, 216)
        body = [f'<rect width="{w}" height="{h}" fill="{bg}"/>', art(narrow)]
        if narrow:
            body += [text(title, 20, 42, 27, ink, "display"), text(number, 19, 232, 46, ink, "poster", track=-1)]
            body += [text(line, 20, 254 + i * 19, 14.5, soft, "body") for i, line in enumerate(caption)]
        else:
            body += [text(title, 32, 54, 33, ink, "display"), text(number, 30, 148, 62, ink, "poster", track=-2)]
            body += [text(line, 32, 174 + i * 20, 15.5, soft, "body") for i, line in enumerate(caption)]
        body.append(opener(w - 28, 28, ink, bg))
        svg(f"scene-{key}{'-narrow' if narrow else ''}.svg", w, h, "".join(body), css(narrow) + OPEN_CSS, alt, R)


def stars(rng, n, x0, y0, x1, y1):
    return "".join(f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" cx="{rng.uniform(x0, x1):.0f}" '
                   f'cy="{rng.uniform(y0, y1):.0f}" r="{rng.choice([1, 1.3, 1.8])}" fill="{CREAM}" opacity=".7"/>' for _ in range(n))


TWINKLE = "@keyframes tw{50%{opacity:.12}}.tw{animation:tw 5s ease-in-out infinite}"


# ---------------------------------------------------------------- InferEngine
def infer_engine():
    """Requests queue on the right. They light up as they pass the GPU, and a finished one frees its lane at once."""
    def lanes(narrow):
        rng = random.Random(9)
        count, step = (6, 17) if narrow else (10, 19)
        cells = 34
        out = []
        for lane in range(count):
            runs, col = [], 0
            while col < cells:
                n = min(rng.randint(3, 8), cells - col)
                runs.append((col, n, rng.choice([CREAM, CREAM, HAZE, HAZE, CORAL, "#4F74F2"])))
                col += n
            out.append((runs, rng.uniform(15, 27)))
        return out, step, cells

    def art(narrow):
        w = NARROW if narrow else WIDE
        rows, step, cells = lanes(narrow)
        y0, beam = (66, 214) if narrow else (15, 640)
        size, span = step - 4, cells * step
        bottom = y0 + len(rows) * step
        defs, flow = [], []
        for i, (runs, _) in enumerate(rows):
            y = y0 + i * step
            d = {}
            for col, n, colour in runs:
                d.setdefault(colour, []).append("".join(
                    f"M{(col + c) * step + 3} {y}h{size - 6}a3 3 0 0 1 3 3v{size - 6}a3 3 0 0 1-3 3h-{size - 6}a3 3 0 0 1-3-3v-{size - 6}a3 3 0 0 1 3-3z"
                    for c in range(n)))
            defs.append(f'<g id="l{i}">' + "".join(f'<path fill="{c}" d="{"".join(p)}"/>' for c, p in d.items()) + "</g>")
            flow.append(f'<g class="l l{i}">' + "".join(f'<use href="#l{i}" x="{k * span}"/>' for k in range(3)) + "</g>")
        flow = "".join(flow)
        fade = (0, .02, .3) if narrow else (.3, .36, .62)
        return (f'<defs>{"".join(defs)}<clipPath id="done"><rect width="{beam}" height="300"/></clipPath>'
                f'<linearGradient id="fade"><stop offset="{fade[1]}" stop-color="{NIGHT}"/><stop offset="{fade[2]}" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient>'
                f'<linearGradient id="glow"><stop offset="0" stop-color="{CORAL}" stop-opacity="0"/><stop offset="1" stop-color="{CORAL}" stop-opacity=".75"/></linearGradient></defs>'
                f'<g opacity=".17">{flow}</g><g clip-path="url(#done)">{flow}</g>'
                f'<rect width="{w}" height="300" fill="url(#fade)"/>'
                f'<rect class="beam" x="{beam - 70}" y="{y0 - 6}" width="70" height="{bottom - y0 + 8}" fill="url(#glow)"/>'
                f'<rect x="{beam - 2}" y="{y0 - 8}" width="5" height="{bottom - y0 + 12}" rx="2.5" fill="{CREAM}"/>'
                + (f'<rect y="{bottom + 2}" width="{w}" height="120" fill="{NIGHT}"/>' if narrow else ""))

    def css(narrow):
        rows, step, cells = lanes(narrow)
        return (f"@keyframes go{{to{{transform:translateX(-{cells * step}px)}}}}.l{{animation:go 20s linear infinite}}"
                + "".join(f".l{i}{{animation-duration:{s:.1f}s}}" for i, (_, s) in enumerate(rows))
                + "@keyframes beam{50%{opacity:.45}}.beam{animation:beam 1.3s ease-in-out infinite}")

    project("inferengine", "InferEngine", "98.8%", ["of raw vLLM speed, with", "vLLM running underneath"], art, css,
            "InferEngine, an LLM server. 98.8% of raw vLLM speed, with vLLM running underneath.", NIGHT)


# ---------------------------------------------------------------- RaftKV
def raft_kv():
    """Five rafts at night. The one with the coral sail leads, goes under, and another takes over."""
    def wave(y, amp, period, w, depth):
        d = f"M{-period} {y}"
        x = -period
        while x < w + period:
            d += f"q{period / 4} {-amp} {period / 2} 0t{period / 2} 0"
            x += period
        return d + f"V{y + depth}H{-period}z"

    def raft(i, x, y, s, lead):
        hull = (f'<path d="M-28 0h56l-5 9h-46z" fill="{CREAM}"/><path d="M-27 3.6h54" stroke="{NIGHT}" stroke-width="1.3" opacity=".5"/>'
                f'<path d="M0 0V-44" stroke="{CREAM}" stroke-width="3" stroke-linecap="round"/>')
        lamp = f'<circle cy="-46" r="11" fill="{HAZE}" opacity=".25"/><circle cy="-46" r="5" fill="{HAZE}"/>'
        sail = (f'<g class="lead {lead}"><circle cy="-46" r="20" fill="{CORAL}" opacity=".28"/><path d="M3-44L30-12H3z" fill="{CORAL}"/>'
                f'<circle cy="-46" r="6.5" fill="{CORAL}"/></g>') if lead else ""
        inner = f'<g class="bob" style="animation-delay:-{i * 1.3:.1f}s">{hull}{lamp}{sail}</g>'
        return f'<g transform="translate({x} {y}) scale({s})">' + (f'<g class="sink {lead}">{inner}</g>' if lead else inner) + "</g>"

    def spots(narrow):
        if narrow:
            return [(40, 142, .74), (104, 158, .84), (172, 142, .78), (238, 158, .84), (304, 142, .74)]
        return [(392, 142, .92), (492, 166, 1.06), (598, 142, .98), (700, 166, 1.06), (792, 142, .92)]

    def art(narrow):
        w = NARROW if narrow else WIDE
        p = spots(narrow)
        level = 146 if narrow else 148
        rng = random.Random(3)
        a, b = 1, 3
        out = [f'<defs><linearGradient id="n" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="#2443BF"/></linearGradient></defs>'
               f'<rect width="{w}" height="{level + 10}" fill="url(#n)"/>',
               stars(rng, 16 if narrow else 34, 20 if narrow else 320, 56 if narrow else 14, w - 20, 84 if narrow else 74)]
        for lead, cls in ((a, "A"), (b, "B")):
            out.append(f'<g class="lead {cls}" fill="none" stroke="{CREAM}" stroke-width="3" stroke-linecap="round">')
            for j, (x, y, s) in enumerate(p):
                if j in (a, b):
                    continue
                x0, y0 = p[lead][0], p[lead][1] - 46 * p[lead][2]
                x1, y1 = x, y - 46 * s
                top = min(y0, y1) - 12 - abs(x1 - x0) * (.1 if narrow else .13)
                out.append(f'<path class="beat" d="M{x0} {y0:.0f}Q{(x0 + x1) / 2:.0f} {top:.0f} {x1} {y1:.0f}"/>')
            out.append("</g>")
        out.append(f'<path class="w1" d="{wave(level, 9, 120, w, 160)}" fill="#3559E0"/>')
        out += [raft(i, x, y, s, None) for i, (x, y, s) in enumerate(p) if i in (0, 2, 4)]
        out.append(f'<path class="w2" d="{wave(level + 12, 9, 150, w, 150)}" fill="#2340B4"/>')
        out += [raft(i, *p[i], cls) for i, cls in ((a, "A"), (b, "B"))]
        out.append(f'<path class="w3" d="{wave(level + 31, 8, 180, w, 140)}" fill="{DEEP}"/>')
        if not narrow:
            out.append(f'<rect width="420" height="216" fill="url(#k)"/><defs><linearGradient id="k"><stop offset=".55" stop-color="{NIGHT}"/>'
                       f'<stop offset="1" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient></defs>')
        else:
            out.append(f'<rect y="190" width="{w}" height="100" fill="{DEEP}"/>')
        return "".join(out)

    def css(_):
        return ("@keyframes bob{50%{transform:translateY(-3px) rotate(2.4deg)}}.bob{animation:bob 4.6s ease-in-out infinite}"
                "@keyframes sink{0%,41%{transform:none;opacity:1}47%{transform:translateY(46px) rotate(24deg);opacity:1}"
                "49%,60%{transform:translateY(64px) rotate(24deg);opacity:0}62%{transform:translateY(56px);opacity:1}69%,100%{transform:none;opacity:1}}"
                "@keyframes lead{0%,42%{opacity:1}45%,92%{opacity:0}95%,100%{opacity:1}}"
                ".sink{animation:sink 14s ease-in-out infinite}.lead{animation:lead 14s linear infinite}.B{animation-delay:-7s}.lead.B{opacity:0}"
                "@keyframes beat{to{stroke-dashoffset:-32}}.beat{stroke-dasharray:.1 15.9;animation:beat .9s linear infinite}"
                "@keyframes w1{to{transform:translateX(-120px)}}@keyframes w2{to{transform:translateX(150px)}}@keyframes w3{to{transform:translateX(-180px)}}"
                ".w1{animation:w1 9s linear infinite}.w2{animation:w2 11s linear infinite}.w3{animation:w3 12s linear infinite}" + TWINKLE)

    # the second wave moves right, so it starts one period to the left; wave() already draws that extra period
    project("raftkv", "RaftKV", "51K/s", ["reads from a five-node", "cluster on one laptop"], art, css,
            "RaftKV, a database built on Raft. When the leader goes down, another node takes over. 51 thousand reads a second.", NIGHT)


# ---------------------------------------------------------------- Nightjar
def nightjar():
    """One window for each of the 75 test files. 69 light up through the night, 6 stay refused. A nightjar flies past."""
    refused = {8, 21, 34, 47, 59, 70}

    def bird(scale):
        wing = ("M10 -4C10 -22 -4 -42 -26 -52C-24 -44 -25 -40 -29 -37C-25 -34 -26 -29 -30 -27C-25 -24 -25 -19 -28 -16"
                "C-20 -14 -16 -4 -8 1z")
        bar = '<path d="M-23 -33L-10 -37" stroke="{}" stroke-width="4.5" stroke-linecap="round"/>'
        return (f'<g transform="scale({scale})"><g transform="translate(9 -1)"><g class="flap"><path d="{wing}" fill="#C9401F"/></g></g>'
                f'<path fill="{CORAL}" d="M37 -3L27 -7C22 -14 12 -12 4 -8C-8 -5 -20 0 -32 1L-54 -3L-50 4L-56 11C-38 13 -18 13 -2 9C14 8 24 4 28 -1z"/>'
                f'<circle cx="22" cy="-6" r="2" fill="{NIGHT}"/><g class="flap"><path d="{wing}" fill="{CORAL}"/>{bar.format(CREAM)}</g></g>')

    def art(narrow):
        w = NARROW if narrow else WIDE
        rng = random.Random(21)
        if narrow:
            x0, y0, dx, dy, ww, wh, base, moon = 52, 104, 16.2, 17, 10, 11, 192, (196, 76, 30)
        else:
            x0, y0, dx, dy, ww, wh, base, moon = 496, 84, 21.4, 26, 13, 17, 216, (404, 82, 50)
        bx, bw = x0 - 14, 15 * dx + 14 + (14 - (dx - ww))
        by = y0 - 16
        mx, my, mr = moon
        out = [f'<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="#26409F"/></linearGradient></defs>'
               f'<rect width="{w}" height="{base}" fill="url(#s)"/>',
               stars(rng, 14 if narrow else 40, 16 if narrow else 300, 54 if narrow else 12, w - 16, 96 if narrow else 120),
               f'<circle cx="{mx}" cy="{my}" r="{mr * 1.45:.0f}" fill="{CREAM}" opacity=".08"/><circle cx="{mx}" cy="{my}" r="{mr * 1.2:.0f}" fill="{CREAM}" opacity=".12"/>'
               f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{CREAM}"/>'
               f'<g fill="#E9D8C0"><circle cx="{mx - mr * .35:.0f}" cy="{my - mr * .25:.0f}" r="{mr * .2:.0f}"/><circle cx="{mx + mr * .3:.0f}" cy="{my + mr * .3:.0f}" r="{mr * .28:.0f}"/>'
               f'<circle cx="{mx - mr * .2:.0f}" cy="{my + mr * .5:.0f}" r="{mr * .12:.0f}"/></g>']
        # the town behind
        x = -6
        while x < w:
            tw, th = rng.randint(28, 58), rng.randint(20, 58) * (.7 if narrow else 1)
            out.append(f'<rect x="{x}" y="{base - th:.0f}" width="{tw}" height="{th + 4:.0f}" fill="#14236F"/>')
            x += tw
        out.append(f'<path fill="#050A22" d="M{bx} {base + 4}V{by}h{bw:.0f}V{base + 4}z"/>'
                   f'<path fill="#050A22" d="M{bx + bw * .8:.0f} {by}v-13h26v13z"/>'
                   f'<path d="M{bx + bw * .12:.0f} {by}v-22" stroke="#050A22" stroke-width="3"/><circle class="tw" cx="{bx + bw * .12:.0f}" cy="{by - 23}" r="3" fill="{CORAL}"/>')
        k = 0
        for i in range(75):
            x, y = x0 + (i % 15) * dx, y0 + (i // 15) * dy
            if i in refused:
                out.append(f'<rect x="{x + 1:.1f}" y="{y + 1}" width="{ww - 2}" height="{wh - 2}" rx="1.5" fill="none" stroke="{CORAL}" stroke-width="2"/>')
            else:
                out.append(f'<rect class="f" style="animation-delay:{k * .1 - 9:.1f}s" x="{x:.1f}" y="{y}" width="{ww}" height="{wh}" rx="1.5" fill="#FFD9A0"/>')
                k += 1
        fy = 70 if narrow else 45
        out.append(f'<g class="fly"><g transform="translate(0 {fy})">{bird(.46 if narrow else .64)}</g></g>')
        if narrow:
            out.append(f'<rect y="{base}" width="{w}" height="120" fill="{NIGHT}"/>')
        else:
            out.append(f'<defs><linearGradient id="k"><stop offset=".6" stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient></defs>'
                       '<rect width="400" height="216" fill="url(#k)"/>')
        return "".join(out)

    def css(narrow):
        a, b = (-60, 400) if narrow else (270, 920)
        rest = 150 if narrow else 404
        return ("@keyframes on{0%{opacity:.1}2%,90%{opacity:1}97%,100%{opacity:.1}}.f{animation:on 15s linear infinite both}"
                "@keyframes flap{50%{transform:scaleY(-.62)}}.flap{animation:flap .95s ease-in-out infinite}"
                f"@keyframes fly{{0%{{transform:translate({a}px,16px)}}30%{{transform:translate({a + (b - a) * .3:.0f}px,-6px)}}"
                f"60%{{transform:translate({a + (b - a) * .6:.0f}px,6px)}}100%{{transform:translate({b}px,-16px)}}}}"
                f".fly{{transform:translate({rest}px,0);animation:fly 13s linear -3s infinite}}" + TWINKLE)

    project("nightjar", "Nightjar", "69 of 75", ["test files moved in 6 hours,", "alone, for $3.43"], art, css,
            "Nightjar, a night crew of AI agents. It moved 69 of 75 test files in six hours, alone, for 3.43 dollars.", NIGHT)


# ---------------------------------------------------------------- Chaar Minute
def chaar_minute():
    """Someone collapses. The neighbour who can walk there first sets off, arrives, and the heart beats again."""
    def layout(narrow):
        lean = math.tan(math.radians(14))
        if narrow:
            xs, ys = [-30, 42, 118, 196, 272, 350, 420], [78, 112, 146, 180]
            route, others = [(1, 2), (1, 1), (3, 1), (3, 0), (4, 0)], [(2, 2), (4, 2)]
        else:
            xs, ys = [330, 420, 512, 604, 696, 788, 880, 960], [-14, 46, 108, 170, 232]
            route, others = [(1, 3), (1, 2), (3, 2), (3, 1), (4, 1)], [(3, 3), (5, 2), (2, 1)]
        at = lambda c, r: (xs[c] - (ys[r] - 100) * lean, ys[r])
        return xs, ys, at, [at(*p) for p in route], [at(*p) for p in others]

    def art(narrow):
        w = NARROW if narrow else WIDE
        xs, ys, at, route, others = layout(narrow)
        road = 7 if narrow else 10
        out = []
        rng = random.Random(4)
        for c in range(len(xs) - 1):
            for r in range(len(ys) - 1):
                (ax, ay), (bx, by), (dx, dy), (ex, ey) = at(c, r), at(c + 1, r), at(c + 1, r + 1), at(c, r + 1)
                fill = rng.choice(["#FF8564", "#FF8564", "#FF9679", "#F9603A"])
                out.append(f'<polygon fill="{fill}" points="{pts([(ax + road - 2, ay + road), (bx - road - 2, by + road), (dx - road + 2, dy - road), (ex + road + 2, ey - road)])}"/>')
        if not narrow:
            out.append(f'<defs><linearGradient id="k"><stop offset=".72" stop-color="{CORAL}"/><stop offset="1" stop-color="{CORAL}" stop-opacity="0"/></linearGradient></defs>'
                       '<rect width="440" height="216" fill="url(#k)"/>')
        (wx, wy), (sx, sy) = route[0], route[-1]
        out.append(f'<polyline class="route" pathLength="1" fill="none" stroke="{CREAM}" stroke-width="{6 if narrow else 8}" stroke-linejoin="round" stroke-linecap="round" points="{pts(route)}"/>')
        for x, y in others:
            out.append(f'<circle cx="{x:.0f}" cy="{y}" r="{5.5 if narrow else 7}" fill="{CORAL}" stroke="{NIGHT}" stroke-width="3"/>')
        big = 15 if narrow else 20
        for d in (0, .8, 1.6):
            out.append(f'<circle class="ring" style="animation-delay:-{d}s" cx="{sx:.1f}" cy="{sy}" r="{big}" fill="none" stroke="{NIGHT}" stroke-width="2.5"/>')
        out.append(f'<circle cx="{sx:.1f}" cy="{sy}" r="{big}" fill="{NIGHT}"/><g transform="translate({sx:.1f} {sy}) scale({big / 20})"><g class="heart">'
                   f'<path d="M0 10C-14 0 -11 -9 -5.5 -9C-2 -9 0 -6 0 -4.500C0 -6 2 -9 5.5 -9C11 -9 14 0 0 10z" fill="{CORAL}"/></g></g>')
        r = 7 if narrow else 9
        out.append(f'<g class="walker"><circle cx="{wx:.1f}" cy="{wy}" r="{r + 5}" fill="{NIGHT}" opacity=".25"/><circle cx="{wx:.1f}" cy="{wy}" r="{r + 2}" fill="{NIGHT}"/>'
                   f'<circle cx="{wx:.1f}" cy="{wy}" r="{r - 2}" fill="{CREAM}"/></g>')
        return "".join(out)

    def css(narrow):
        _, _, _, route, _ = layout(narrow)
        legs = [math.dist(a, b) for a, b in zip(route, route[1:])]
        total, run = sum(legs), 0
        stop = (total - (28 if narrow else 38)) / total      # the walker halts beside the patient
        (wx, wy) = route[0]
        walk, line = ["0%,8%{transform:none}"], ["0%,8%{stroke-dashoffset:1}"]
        for (x, y), leg in zip(route[1:], legs):
            run += leg
            f = run / total
            if run == total or f > .999:
                px, py = route[-2]
                back = (28 if narrow else 38) / legs[-1]
                x, y, f = x + (px - x) * back, y + (py - y) * back, stop
            at = 8 + 46 * f / stop
            walk.append(f"{at:.1f}%{{transform:translate({x - wx:.1f}px,{y - wy:.1f}px)}}")
            line.append(f"{at:.1f}%{{stroke-dashoffset:{1 - f:.3f}}}")
        end = walk[-1].split("{", 1)[1]
        walk.append(f"94%{{{end}")
        line.append(f"94%{{stroke-dashoffset:{1 - stop:.3f}}}")
        return (f"@keyframes walk{{{''.join(walk)}100%{{transform:none}}}}.walker{{animation:walk 11s linear infinite}}"
                f"@keyframes route{{{''.join(line)}100%{{stroke-dashoffset:1}}}}.route{{stroke-dasharray:1 1.1;animation:route 11s linear infinite}}"
                "@keyframes ring{from{transform:scale(.6);opacity:.8}to{transform:scale(2.3);opacity:0}}"
                ".ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}"
                "@keyframes heart{0%,52%{transform:scale(.8)}54%{transform:scale(1.25)}57%{transform:scale(.9)}59%{transform:scale(1.2)}63%{transform:scale(.9)}"
                "66%{transform:scale(1.25)}69%{transform:scale(.9)}71%{transform:scale(1.2)}75%{transform:scale(.9)}78%{transform:scale(1.25)}81%{transform:scale(.9)}83%{transform:scale(1.2)}88%,100%{transform:scale(.8)}}"
                ".heart{animation:heart 11s ease-in-out infinite}")

    project("chaar-minute", "Chaar Minute", "0.5 s", ["from the SOS tap to", "that neighbour's phone"], art, css,
            "Chaar Minute. When a heart stops, it finds the trained neighbour who can walk there first. Half a second from the SOS tap to their phone.",
            CORAL, NIGHT, NIGHT)


# ---------------------------------------------------------------- panels: merged work, and everything else
def panels(key, items, css, alt, columns_narrow, pw_narrow, tones):
    """Side by side on a computer, stacked on a phone. Each panel: a name, a tiny scene, what changed."""
    n = len(items)
    for narrow in (False, True):
        cols = columns_narrow if narrow else n
        w = NARROW if narrow else WIDE
        pw, ph = w / cols, (212 if cols > 1 else 204) if narrow else 232
        rows = math.ceil(n / cols)
        body = []
        for i, (name, small, art, lines) in enumerate(items):
            x, y = (i % cols) * pw, (i // cols) * ph
            pad = 16 if narrow else 22
            tone = tones[i] if not narrow or cols == 1 else tones[[0, 1, 1, 2][i] if i < 4 else 0]
            g = [f'<rect width="{pw + .6:.1f}" height="{ph + .6:.1f}" fill="{tone}"/>',
                 text(name, pad, 40 if not narrow else 34, 24 if not narrow else 20, CREAM, "display"),
                 text(small, pad + .5, 61 if not narrow else 53, 14.5 if not narrow else 13, SOFT, "body")]
            if narrow and cols > 1:
                g.append(f'<g transform="translate({pad - 18} -8) scale(.86)">{art}</g>')
            elif narrow:
                g.append(f'<g transform="translate({pad - 22} -14)">{art}</g>')
            else:
                g.append(art)
            g += [text(line, pad, ph - (38 if len(lines) == 2 else 18) + j * 19 + (4 if not narrow else 2), 15.5 if not narrow else (13.5 if cols > 1 else 15),
                       CREAM, "strong") for j, line in enumerate(lines)]
            body.append(f'<g transform="translate({x:.1f} {y})">{"".join(g)}</g>')
        body.append(opener(w - 26, round(rows * ph) - 26 if narrow else 27, CREAM))
        svg(f"scene-{key}{'-narrow' if narrow else ''}.svg", w, round(rows * ph), "".join(body), css + OPEN_CSS, alt, R)


def merged():
    # PyTorch: a write leaves the block of memory. Then there is a wall, and it bounces back.
    cells = "".join(f'<rect x="{22 + c * 18}" y="{84 + r * 18}" width="14" height="14" rx="3" fill="{HAZE if (c * 3 + r * 5) % 4 else COBALT}" opacity="{.95 if (c + r) % 3 else .6}"/>'
                    for c in range(6) for r in range(4))
    torch = (cells + f'<path class="wall" d="M134 82v72" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>'
             f'<g class="shot"><rect x="76" y="102" width="14" height="14" rx="3" fill="{CORAL}"/></g>')
    # NemoClaw: the memory gauge runs to the red end, and now it says so.
    cx, cy, r = 74, 148, 44
    arc = lambda a0, a1, c: (f'<path d="M{cx + r * math.cos(a0):.1f} {cy + r * math.sin(a0):.1f}A{r} {r} 0 0 1 {cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f}" '
                             f'fill="none" stroke="{c}" stroke-width="13"/>')
    P = math.pi
    full_w = measure("FULL", 15, "display") + 18
    claw = (arc(P, P * 1.36, COBALT) + arc(P * 1.39, P * 1.72, HAZE) + arc(P * 1.75, P * 2, CORAL)
            + f'<g class="needle" style="transform-origin:{cx}px {cy}px"><path d="M{cx} {cy}V{cy - 33}" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="{CREAM}"/>'
            f'<g class="full"><rect x="130" y="104" width="{full_w:.0f}" height="25" rx="12.5" fill="{CORAL}"/>' + text("FULL", 139, 122, 15, NIGHT, "display") + "</g>")
    # DuckDB: the answer changes from 0 to 5,000 as the duck swims by.
    duck = (f'<g class="duck"><path d="M0 0Q-1 -12 10 -12H19Q16 -17 18 -21A8 8 0 1 1 32 -16Q34 -10 31 -4Q29 0 24 0z" fill="{CREAM}"/>'
            f'<path d="M33.5 -20.500l9 2.500l-9 3z" fill="{CORAL}"/><circle cx="28" cy="-21" r="1.7" fill="{NIGHT}"/></g>')
    db = (text("0", 21, 122, 44, CORAL, "poster", extra='class="zero"') + text("5,000", 21, 122, 44, CREAM, "poster", extra='class="many"', track=-1)
          + f'<g transform="translate(22 157)">{duck}</g><path class="water" d="M10 158q9 -6 18 0t18 0t18 0t18 0t18 0t18 0t18 0t18 0t18 0t18 0" fill="none" stroke="{HAZE}" stroke-width="3.5" stroke-linecap="round"/>')
    # Grafana: the tag rides with the query, all the way to the database.
    graf = (f'<rect x="22" y="92" width="52" height="52" rx="9" fill="none" stroke="{HAZE}" stroke-width="3.5"/>'
            f'<path class="bars" d="M35 132v-12M48 132v-26M61 132v-18" stroke="{CREAM}" stroke-width="6" stroke-linecap="round"/>'
            f'<path class="pipe" d="M82 118h54" stroke="{HAZE}" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round"/>'
            f'<g fill="none" stroke="{HAZE}" stroke-width="3.5"><path d="M144 100v36c0 12 44 12 44 0v-36" /><path d="M144 118c0 12 44 12 44 0"/><ellipse class="lid" cx="166" cy="100" rx="22" ry="8.5" fill="{DEEP}"/></g>'
            f'<g class="label"><path d="M78 108h17l10 10l-10 10h-17a3 3 0 0 1-3-3v-14a3 3 0 0 1 3-3z" fill="{CORAL}"/><circle cx="96" cy="118" r="2.6" fill="{NIGHT}"/></g>')
    css = ("@keyframes shot{0%{transform:none;opacity:0}6%{transform:none;opacity:1}24%,36%{transform:translateX(84px);opacity:1}42%{transform:translateX(84px);opacity:0}43%,46%{transform:none;opacity:0}"
           "52%{transform:none;opacity:1}64%{transform:translateX(36px)}72%,92%{transform:translateX(18px);opacity:1}100%{transform:translateX(18px);opacity:0}}"
           "@keyframes wall{0%,42%{opacity:0;transform:scaleY(0)}48%,94%{opacity:1;transform:none}100%{opacity:0}}"
           ".shot{transform:translateX(18px);animation:shot 8s ease-in-out infinite}.wall{transform-origin:134px 118px;animation:wall 8s ease-out infinite}"
           "@keyframes needle{0%,5%{transform:rotate(-78deg)}30%{transform:rotate(10deg)}36%{transform:rotate(-2deg)}50%,90%{transform:rotate(74deg)}54%,62%,70%,78%{transform:rotate(70deg)}58%,66%,74%{transform:rotate(77deg)}100%{transform:rotate(-78deg)}}"
           "@keyframes full{0%,49%{opacity:0;transform:scale(.4)}54%,90%{opacity:1;transform:none}96%,100%{opacity:0}}"
           ".needle{transform:rotate(74deg);animation:needle 8s ease-in-out infinite}.full{transform-origin:160px 116px;animation:full 8s ease-out infinite}"
           "@keyframes zero{0%,36%{opacity:1}42%,94%{opacity:0}100%{opacity:1}}@keyframes many{0%,38%{opacity:0}44%,92%{opacity:1}97%,100%{opacity:0}}"
           "@keyframes duck{0%{transform:none}50%,90%{transform:translateX(126px)}100%{transform:translateX(126px);opacity:0}}"
           ".zero{opacity:0;animation:zero 8s linear infinite}.many{animation:many 8s linear infinite}.duck{transform:translateX(126px);animation:duck 8s ease-in-out infinite}"
           "@keyframes water{50%{transform:translateX(7px)}}.water{animation:water 3s ease-in-out infinite}"
           "@keyframes label{0%,8%{transform:none;opacity:0}14%{transform:none;opacity:1}44%{transform:translateX(64px);opacity:1}50%,100%{transform:translateX(74px) scale(.9);opacity:0}}"
           "@keyframes lid{0%,46%{fill:#16277F}52%{fill:#FF6B45}80%,100%{fill:#16277F}}@keyframes pipe{to{stroke-dashoffset:-9}}"
           ".label{transform:translateX(18px);animation:label 4s ease-in-out infinite}.lid{animation:lid 4s linear infinite}.pipe{animation:pipe .6s linear infinite}")
    panels("merged", [
        ("PyTorch", "2 merged", torch, ["No more writing", "outside its memory"]),
        ("NemoClaw", "NVIDIA, 4 merged", claw, ["Out of memory?", "Now it says so"]),
        ("DuckDB", "3 merged", db, ["0 rows came back.", "Now the real 5,000"]),
        ("Grafana", "1 merged", graf, ["Query tags now", "reach MySQL"])],
        css, "Ten merged fixes. PyTorch: no more writing outside its memory. NVIDIA NemoClaw: out of memory, and now it says so. "
             "DuckDB: a query that returned 0 rows now returns the real 5,000. Grafana: query tags now reach MySQL.",
        2, None, [NIGHT, "#101B59", DEEP, "#1D3399"])


def so_far():
    # Amazon: scattered records gather into the businesses they belong to.
    rng = random.Random(12)
    dots = []
    for k in range(12):
        cx, cy = 40 + (k % 6) * 40, 100 + (k // 6) * 44
        colour = [CREAM, HAZE, CORAL][(k * 2 + k // 6) % 3]
        for j in range(7):
            a = j * math.pi / 3
            x, y = (cx, cy) if j == 6 else (cx + 11 * math.cos(a), cy + 11 * math.sin(a))
            dots.append(f'<circle class="dot" style="--x:{rng.uniform(26, 256) - x:.0f}px;--y:{rng.uniform(84, 164) - y:.0f}px" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{colour}"/>')
    # Accenture: a failed message drops off the line, goes round again, and makes it.
    def env(colour):
        return f'<rect x="-15" y="-11" width="30" height="22" rx="4" fill="{colour}"/><path d="M-11 -5l11 8l11 -8" fill="none" stroke="{NIGHT}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    belt = (f'<clipPath id="belt"><rect x="22" y="70" width="238" height="110"/></clipPath><g clip-path="url(#belt)">'
            f'<path class="run" d="M22 121h250" stroke="{HAZE}" stroke-width="3" stroke-dasharray="10 8"/>'
            + "".join(f'<g class="env" style="animation-delay:-{d}s"><g transform="translate(0 104)">{env(CREAM)}</g></g>' for d in (2, 4))
            + f'<g class="lost"><g transform="translate(0 104)">{env(CREAM)}<g class="bad">{env(CORAL)}</g></g></g></g>')
    # Paper: a train of thought that keeps circling and does not reach the answer.
    spiral = []
    for k in range(141):
        a = k / 140 * 3.4 * 2 * math.pi
        rad = 46 - 32 * k / 140
        spiral.append((84 + rad * 1.28 * math.cos(a), 122 + rad * math.sin(a)))
    think = (f'<polyline points="{pts(spiral)}" fill="none" stroke="{HAZE}" stroke-width="3" opacity=".55" stroke-linecap="round"/>'
             f'<polyline class="think" pathLength="1" points="{pts(spiral)}" fill="none" stroke="{CORAL}" stroke-width="5" stroke-linecap="round"/>'
             f'<circle class="ans" cx="208" cy="122" r="18" fill="none" stroke="{CREAM}" stroke-width="3" stroke-dasharray="5 6"/>'
             + text("?", 208, 130, 23, CREAM, "display", "middle"))
    css = ("@keyframes dot{0%,12%{transform:translate(var(--x),var(--y))}42%,88%{transform:none}100%{transform:translate(var(--x),var(--y))}}.dot{animation:dot 9s ease-in-out infinite}"
           "@keyframes run{to{stroke-dashoffset:-18}}.run{animation:run .5s linear infinite}"
           "@keyframes env{0%{transform:translateX(0);opacity:0}16%{opacity:1}80%{opacity:1}90%,100%{opacity:0}100%{transform:translateX(290px)}}.env{transform:translateX(70px);animation:env 6s linear infinite}"
           "@keyframes lost{0%{transform:translate(0,0);opacity:0}8%{opacity:1}24%{transform:translate(140px,0)}32%{transform:translate(166px,48px) rotate(20deg)}40%{transform:translate(140px,54px)}"
           "58%{transform:translate(64px,54px)}66%{transform:translate(74px,0)}93%{opacity:1}98%{opacity:0}100%{transform:translate(290px,0);opacity:0}}.lost{transform:translate(140px,54px);animation:lost 12s linear infinite}"
           "@keyframes bad{0%,22%{opacity:0}27%,56%{opacity:1}64%,100%{opacity:0}}.bad{animation:bad 12s linear infinite}"
           "@keyframes think{from{stroke-dashoffset:1.16}to{stroke-dashoffset:0}}.think{stroke-dasharray:.16 1;stroke-dashoffset:.5;animation:think 4.5s linear infinite}"
           "@keyframes ans{50%{opacity:.35}}.ans{animation:ans 3s ease-in-out infinite}")
    panels("so-far", [
        ("Top 10 in India", "Amazon ML Challenge 2026", "".join(dots), ["10 million records matched", "to 1.7 million businesses"]),
        ("Accenture", "Software intern, 2026", belt, ["Java services that rescue", "failed messages"]),
        ("Research", "Paper in preparation", think, ["Why a trimmed LLM can", "think and never answer"])],
        css, "Top 10 in India in the Amazon ML Challenge 2026: 10 million records matched to 1.7 million businesses. "
             "Accenture software intern 2026: Java services that rescue failed messages. Research paper in preparation: why a trimmed LLM can think and never answer.",
        1, None, [NIGHT, "#111E62", "#1A2E8E"])


# ---------------------------------------------------------------- tools
def night_sky(groups):
    """Every tool is a star. Each kind of work is one constellation, over a small camp."""
    for narrow in (False, True):
        w, h = (NARROW, 492) if narrow else (WIDE, 388)
        rng = random.Random(8)
        floor = h - (62 if narrow else 74)
        out = [f'<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".7" stop-color="#1A2C8C"/><stop offset="1" stop-color="#3A5BE0"/></linearGradient></defs>'
               f'<rect width="{w}" height="{h}" fill="url(#s)"/>', "SKY"]
        css = ["@keyframes line{from{stroke-dashoffset:1}}.line{stroke-dasharray:1;animation:line 2.6s ease-in-out both}"
               "@keyframes pop{50%{transform:scale(1.45) rotate(45deg)}}.pop{transform-box:fill-box;transform-origin:center;animation:pop 4s ease-in-out infinite}"
               "@keyframes meteor{0%{transform:none;opacity:0}2%{opacity:1}9%{transform:translate(-260px,120px);opacity:0}100%{transform:translate(-260px,120px);opacity:0}}"
               ".meteor{opacity:0;animation:meteor 9s ease-in 1s infinite}"
               "@keyframes fire{50%{transform:scale(.86,1.22)}}.fire{transform-box:fill-box;transform-origin:50% 100%;animation:fire .7s ease-in-out infinite}" + TWINKLE]
        for d, x, y in ((0, w * .86, 14), (4.6, w * .5, 6)):
            out.append(f'<g class="meteor" style="animation-delay:{d + 1}s"><path d="M{x:.0f} {y}l44 -20" stroke="{CREAM}" stroke-width="2.5" stroke-linecap="round"/></g>')
        size = 15.5 if narrow else 18.5
        taken = []
        y = 34
        for g, (names, colour) in enumerate(groups):
            rows = [names[:3], names[3:]] if narrow else [names]
            points, lines = [], []
            for ri, names_in_row in enumerate(rows):
                widths = [measure(n, size, "strong") for n in names_in_row]
                pad = 20 if narrow else 36
                gap = (w - 2 * pad - sum(widths)) / max(1, len(widths) - 1)
                if len(names_in_row) == 2:
                    gap, pad = 46, (w - sum(widths) - 46) / 2
                x = pad
                row_pts = []
                for k, (n, nw) in enumerate(zip(names_in_row, widths)):
                    lift = (5 if narrow else [12, 8, 13, 9][g]) * (1 if k % 2 else -1)
                    row_pts.append((x + nw / 2, y + lift, n))
                    x += nw + gap
                points += row_pts
                lines.append(row_pts)
                y += 51 if narrow else 73
            for row_pts in lines:
                out.append(f'<polyline class="line" style="animation-delay:{g * .5:.1f}s" pathLength="1" fill="none" stroke="{colour}" '
                           f'stroke-width="1.6" opacity=".5" points="{pts([(a, b) for a, b, _ in row_pts])}"/>')
            for k, (x, yy, n) in enumerate(points):
                s = 6.5 if narrow else 8.5
                out.append(f'<path class="pop" style="animation-delay:-{rng.uniform(0, 4):.1f}s" fill="{colour}" '
                           f'd="M{x:.1f} {yy - s:.1f}Q{x + 1:.1f} {yy - 1:.1f} {x + s:.1f} {yy:.1f}Q{x + 1:.1f} {yy + 1:.1f} {x:.1f} {yy + s:.1f}Q{x - 1:.1f} {yy + 1:.1f} {x - s:.1f} {yy:.1f}Q{x - 1:.1f} {yy - 1:.1f} {x:.1f} {yy - s:.1f}z"/>')
                half = measure(n, size, "strong") / 2 + 6
                taken.append((x - half, yy - 14, x + half, yy + 36))
                out.append(text(n, x, yy + (22 if narrow else 28), size, colour, "strong", "middle"))
        dots = []
        while len(dots) < (60 if narrow else 110):          # small stars, kept clear of the names
            sx, sy = rng.uniform(8, w - 8), rng.uniform(8, floor - 20)
            if not any(ax < sx < bx and ay < sy < by for ax, ay, bx, by in taken):
                dots.append(f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" cx="{sx:.0f}" cy="{sy:.0f}" '
                            f'r="{rng.choice([1, 1.3, 1.7])}" fill="{CREAM}" opacity=".7"/>')
        out[1] = "".join(dots)
        # the camp
        ridge = [(0, floor + 26)]
        x = 0
        while x < w:
            x += rng.uniform(26, 60)
            ridge.append((x, floor + rng.uniform(4, 34)))
        out.append(f'<polygon fill="{DEEP}" points="{pts(ridge + [(w + 60, h), (0, h)])}"/>')
        out.append(f'<path fill="{NIGHT}" d="M0 {h - 26}Q{w * .3:.0f} {h - 44} {w * .62:.0f} {h - 27}T{w} {h - 32}V{h}H0z"/>')
        tx, ty = w * .7, h - 27
        out.append(f'<circle cx="{tx + 52:.0f}" cy="{ty - 4}" r="46" fill="{CORAL}" opacity=".14"/><circle cx="{tx + 52:.0f}" cy="{ty - 4}" r="26" fill="{CORAL}" opacity=".2"/>'
                   f'<path d="M{tx - 30:.0f} {ty}L{tx:.0f} {ty - 37}L{tx + 30:.0f} {ty}z" fill="{CORAL}"/><path d="M{tx - 9:.0f} {ty}L{tx:.0f} {ty - 37}L{tx + 9:.0f} {ty}z" fill="#FFD9A0"/>'
                   f'<path class="fire" d="M{tx + 52:.0f} {ty - 20}q10 11 6 17q-6 6 -12 0q-4 -6 6 -17z" fill="#FFD9A0"/>'
                   f'<path d="M{tx + 42:.0f} {ty + 1}l20 -4m-20 0l20 4" stroke="{CREAM}" stroke-width="3" stroke-linecap="round"/>')
        svg(f"scene-tools{'-narrow' if narrow else ''}.svg", w, h, "".join(out), "".join(css),
            "Tools: " + ", ".join(n for names, _ in groups for n in names), R)


def draw_all():
    merged()
    infer_engine()
    raft_kv()
    nightjar()
    chaar_minute()
    so_far()
    night_sky([
        (["Python", "C++", "Go", "Java", "TypeScript"], CREAM),
        (["PyTorch", "vLLM", "CUDA", "Triton", "Transformers"], "#FF8A6A"),
        (["gRPC", "FastAPI", "Spring Boot", "ClickHouse", "DynamoDB"], "#9DB5FF"),
        (["AWS", "Docker", "Linux", "OpenTelemetry", "Prometheus"], "#DCE4FF")])
