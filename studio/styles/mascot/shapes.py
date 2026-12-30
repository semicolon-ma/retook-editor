"""The finish of the drawings: light, volume, thickness, gloss. Every new drawing goes through these words, then a set of drawings by different hands still looks like one.

Every shape is lit from the top right, has a soft shade at its lower left, an edge you can see (deep=) and a gloss. slim() gives every outline the same 5 px on the page whatever the size of the thing.
Dark is only for lines and writing: "ink" as a material is a light grey. What gives light (a window, the sun) has gradients of its own, which colours.py turns yellow.
Gradients are named in GRAD: "c" runs from the top right corner to the bottom left one, "v" down, "h" to the right, "r" round."""
from sheet import *  # noqa: F401,F403
from sheet import _n  # noqa: F401
W = 7.5                                                                                     # the outline of a thing drawn at s=1
GRAD = {
    "lm": ("c", ((0, "#EEFFA6"), (.36, "#CFF950"), (1, "#A6D21E"))), "wh": ("c", ((0, "#FFFFFF"), (.48, "#FDFEFA"), (1, "#DAE4C8"))), "ik": ("c", ((0, "#F1F4EA"), (.5, "#DCE2D1"), (1, "#BDC7AC"))), "gy": ("c", ((0, "#F1F4EA"), (.5, "#DCE2D1"), (1, "#BDC7AC"))),
    "pl": ("v", ((0, "#F7F9F2"), (1, "#EDF0E5"))), "lv": ("v", ((0, "#DDFE68"), (1, "#B9E62E"))), "wv": ("v", ((0, "#FFFFFF"), (1, "#F1F4E9"))), 
    "mt": ("h", ((0, "#8E9983"), (.28, "#DDE4D1"), (.6, "#FFFFFF"), (.82, "#BAC5AB"), (1, "#808B75"))), "lc": ("h", ((0, "#8FBA1A"), (.34, "#C5F239"), (.68, "#F2FFB8"), (.84, "#CDF84A"), (1, "#A4D01F"))),
    "wc": ("h", ((0, "#C3CEAF"), (.34, "#F5F8EF"), (.68, "#FFFFFF"), (1, "#DEE6CF"))), "kc": ("h", ((0, "#A3AE93"), (.36, "#CDD6BD"), (.7, "#EEF2E6"), (.84, "#D3DBC5"), (1, "#AEB99D"))),
    "nt": ("v", ((0, "#68755F"), (1, "#97A38A"))), "dy": ("v", ((0, "#D9F67F"), (1, "#F6FFD6"))), "wm": ("v", ((0, "#F8FFD9"), (1, "#D8F871"))), "gs": ("v", ((0, "#FFFFFF", .8), (1, "#FFFFFF", 0))), "gd": ("v", ((0, "#3A4A2A", .42), (1, "#3A4A2A", 0))),
    "ga": ("h", ((0, "#8E9983", .34), (1, "#3A4A2A", 0))), "gb": ("h", ((0, "#8E9983", 0), (1, "#8E9983", .38))),
    "fl": ("v", ((0, "#E9FF9E", .95), (1, "#E9FF9E", 0))), "gn": ("c", ((0, "#FFFFFF", .5), (.4, "#FFFFFF", .06), (1, "#FFFFFF", .16))), "gc": ("c", ((0, "#FFFFFF", .92), (.45, "#F4F8EC", .38), (1, "#C9D6B4", .55))),
    "gl": ("r", ((0, "#2A3520", .9), (.55, "#2A3520", .5), (1, "#2A3520", 0)), .5, .5, .5), "gw": ("r", ((0, "#E4FF7C", .95), (.45, "#DBFB6E", .5), (1, "#D6F86A", 0)), .5, .5, .5), "hl": ("r", ((0, "#FFFFFF", 1), (.5, "#FFFFFF", .6), (1, "#FFFFFF", 0)), .5, .5, .5),
    "hd": ("r", ((0, "#FFFFFF"), (.52, "#FFFFFF"), (.82, "#EDF2E2"), (1, "#D5E0C0")), .62, .34, .78), "ls": ("r", ((0, "#F4FFC2"), (.4, "#D2FA58"), (1, "#9CC91B")), .64, .3, .8), "ws": ("r", ((0, "#FFFFFF"), (.55, "#F9FBF4"), (1, "#CBD7B6")), .64, .3, .85), "ks": ("r", ((0, "#E9EEDF"), (.4, "#B7C1A8"), (1, "#7F8B72")), .66, .26, .85),
    "ys": ("r", ((0, "#F8FFD9"), (.45, "#DBFB6E"), (1, "#B9E62F")), .64, .3, .8), "yl": ("c", ((0, "#F8FFD9"), (.4, "#DBFB6E"), (1, "#B9E62F"))),
}
SIDE = {WHITE: "#B9C5A2", LIME: "#83AC16", INK: "#9FAA8D", G2: "#9FAA8D", G1: "#B9C5A2", BG: "#B9C5A2"}
_F = {WHITE: "wh", LIME: "lm", INK: "ik", G2: "gy", G1: "pl", BG: "pl"}
_SH = {WHITE: "#CBD8B3", LIME: "#93BE1B", INK: "#ABB699", G2: "#ABB699", G1: "#D5DDC6", BG: "#D5DDC6"}


def grad_svg(k):
    v = GRAD[k]; stop = "".join(f'<stop offset="{s[0]}" stop-color="{s[1][:7]}"' + (f' stop-opacity="{s[2]}"' if len(s) > 2 else "") + "></stop>" for s in v[1])
    if v[0] == "r": return f'<radialGradient id="{k}" cx="{v[2]}" cy="{v[3]}" r="{v[4]}">{stop}</radialGradient>'
    x1, y1, x2, y2 = {"c": (1, 0, 0, 1), "v": (0, 0, 0, 1), "h": (0, 0, 1, 0)}[v[0]]; return f'<linearGradient id="{k}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stop}</linearGradient>'
def grad_css(k):
    v = GRAD[k]; rgba = lambda c, o: f"rgba({int(c[1:3], 16)}, {int(c[3:5], 16)}, {int(c[5:7], 16)}, {o})"; st = ", ".join(f"{rgba(s[1], s[2]) if len(s) > 2 else s[1][:7]} {round(s[0] * 100)}%" for s in v[1])
    return f"radial-gradient({v[4]*100:.0f}% {v[4]*100:.0f}% at {v[2]*100:.0f}% {v[3]*100:.0f}%, {st})" if v[0] == "r" else f"linear-gradient({ {'c': 'to bottom left', 'v': 'to bottom', 'h': 'to right'}[v[0]]}, {st})"
GDEFS = '<svg width="0" height="0" style="position:absolute"><defs>' + "".join(map(grad_svg, GRAD)) + "</defs></svg>"
def fl(c): return f"url(#{_F[c]})" if c in _F else f"url(#{c})" if c in GRAD else c


# ---- how wide a line is on the page
_line = line
def line(d, w=9, c=INK, more=""): return _line(d, w, c, more + (' data-k="c"' if w > 9.6 and "data-k" not in more else ""))   # a broad line is a thing of its own, not an outline
def tube(d, w, c="#E3E9D7"): return line(d, w, INK, 'data-k="t"') + line(d, w * .4, c, f'data-k="ti" data-b="{f(w)}"')   # something round and long: a handle, a pole
def stroke(d, w, c=INK): return line(d, w, c, 'data-k="c"')                                    # a sign that is all line (a tick, a cross): it keeps its width
_TAG = re.compile(r"""<(/?)([a-zA-Z]+)((?:\s+[\w:-]+=(?:"[^"]*"|'[^']*'))*)\s*(/?)>"""); _SW = re.compile(r'stroke-width="([\d.]+)"')
def _soft(x, top): return x if x < top else top + (x - top) * .45
def width(kind, b, w, s, ink):
    """a line drawn w wide, at the scale s: how wide it must be drawn."""
    e = w * s
    if kind in ("t", "c"): return w
    if kind == "ti": return max(.5, b - 9 / s)
    if kind == "e": return w * _soft(b * s * .88, 5.8) / (b * s)
    if kind == "d": return w * min(.95, 3.65 / s * max(1, s / 1.37) ** .5) / 1.1
    return min(e * .8, (5 if w >= 6 else 4.2 if w >= 4.5 else 3.4) if ink else 3) / s
def slim(svg, s=1, say=None):
    """every outline 5 px wide on the page, details thinner, whatever the size of the thing. s = the scale the drawing gets later"""
    st = [s]; say = say or (lambda *a: f(round(width(*a), 2)))
    def one(m):
        close, tag, at, end = m.groups()
        if close: st.pop(); return m[0]
        k = st[-1]
        for a, b in re.findall(r"scale\((-?[\d.]+)(?:[ ,]+(-?[\d.]+))?\)", (re.search(r'transform="([^"]*)"', at) or ("", ""))[1]): k *= math.sqrt(abs(float(a) * float(b or a)))
        if not end: st.append(k)
        w = _SW.search(at)
        if not w: return m[0]
        kind = (re.search(r' data-k="(\w+)"', at) or ("", ""))[1]; b = (re.search(r' data-b="([\d.]+)"', at) or ("", "0"))[1]; ink = f'stroke="{INK}"' in at
        return re.sub(r' data-[kb]="[^"]*"', "", m[0].replace(w[0], f'stroke-width="{say(kind, float(b), float(w[1]), k, ink)}"'))
    return _TAG.sub(one, svg)


# ---- shapes
def rr(x, y, w, h, r): return f"M{f(x+r)} {f(y)} H{f(x+w-r)} Q{f(x+w)} {f(y)} {f(x+w)} {f(y+r)} V{f(y+h-r)} Q{f(x+w)} {f(y+h)} {f(x+w-r)} {f(y+h)} H{f(x+r)} Q{f(x)} {f(y+h)} {f(x)} {f(y+h-r)} V{f(y+r)} Q{f(x)} {f(y)} {f(x+r)} {f(y)} Z"
def cir(x, y, r, ry=None): ry = ry or r; return f"M{f(x-r)} {f(y)} A{f(r)} {f(ry)} 0 1 1 {f(x+r)} {f(y)} A{f(r)} {f(ry)} 0 1 1 {f(x-r)} {f(y)} Z"
def pa(d, c="none", more=""): return f'<path d="{d}" fill="{c}" {more}/>'
def edge(d, w=W, c=INK): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(w)}" stroke-linejoin="round" stroke-linecap="round"/>'
def outl(d, c, w=W): return f'<path d="{d}" fill="{c}" stroke="{INK}" stroke-width="{f(w)}" stroke-linejoin="round"/>'
def inside(d, *b): k = uid("o"); return f'<clipPath id="{k}"><path d="{d}"/></clipPath><g clip-path="url(#{k})">' + "".join(b) + "</g>"
def thick(d, c, deep, w=W, v=(-.55, .84)):
    """the edge of a thing: it goes down to the left, away from the light"""
    if not deep: return ""
    at = lambda n: "".join(f'<path d="{d}" transform="translate({f(v[0]*deep*i/n)} {f(v[1]*deep*i/n)})"/>' for i in range(n, 0, -1))
    return f'<g fill="{INK}" stroke="{INK}" stroke-width="{f(w)}" stroke-linejoin="round">{at(max(1, math.ceil(deep / 3.5)))}</g><g fill="{SIDE.get(c, c)}">{at(max(1, math.ceil(deep / 2)))}</g>'
def solid(d, c=WHITE, w=W, dx=6, dy=-5, c2=None, deep=0, inn="", v=(-.55, .84), fill=None):
    """a lit shape: shade at the lower left, ink outline. deep = its thickness; inn = drawn inside it, under the outline"""
    return thick(d, c, deep, w, v) + inside(d, pa(d, c2 or _SH.get(c, c)), pa(d, fl(fill or c), f'transform="translate({f(dx)} {f(dy)})"'), inn) + edge(d, w)
def shine(d, w=6, o=.85): return f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def groove(d, c=WHITE, w=3): return line(d, w, _SH.get(c, c)) + f'<path d="{d}" transform="translate(-2.6 0)" fill="none" stroke="#FFFFFF" stroke-width="{f(w*.6)}" stroke-linecap="round" opacity=".7"/>'
def dot(x, y, r, c=INK, more=""): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fl(c) if c in GRAD else c}" {more}/>'
def ring(x, y, r, w=W, c=INK, fill="none"): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fl(fill) if fill != "none" else fill}" stroke="{c}" stroke-width="{f(w)}"/>'
def ball(x, y, r, c=LIME, w=W): return ring(x, y, r, w, INK, {LIME: "ls", WHITE: "ws", INK: "ks"}.get(c, c)) + f'<ellipse cx="{f(x+r*.34)}" cy="{f(y-r*.42)}" rx="{f(r*.24)}" ry="{f(r*.14)}" fill="#fff" opacity=".85" transform="rotate(32 {f(x+r*.34)} {f(y-r*.42)})"/>'
def spark(x, y, r=22, c=INK, id=None): q = r * .2; s = pa(f"M0 {-r} Q{f(q*.5)} {f(-q*.5)} {r} 0 Q{f(q*.5)} {f(q*.5)} 0 {r} Q{f(-q*.5)} {f(q*.5)} {-r} 0 Q{f(-q*.5)} {f(-q*.5)} 0 {-r} Z", c); return g(s, x, y, 1, 0, id)
def box(x, y, w, h, d, c=WHITE, lw=W, r=0, top=None, k=(.78, .46), front="", fill=None):
    """a block seen a little from its left and from above: front, left side in the shade, lit top. (x, y) = top left of the front"""
    a, b = d * k[0], d * k[1]; tp = top or {WHITE: "#FFFFFF", LIME: "#EEFFAE", INK: "#F4F6EE", G2: "#F4F6EE"}.get(c, "#fff"); F_ = rr(x, y, w, h, r) if r else f"M{f(x)} {f(y)} H{f(x+w)} V{f(y+h)} H{f(x)} Z"
    return (outl(f"M{f(x+r)} {f(y+r*.4)} L{f(x-a)} {f(y-b)} V{f(y+h-b)} L{f(x+r*.4)} {f(y+h)} Z", SIDE.get(c, c), lw) + outl(f"M{f(x+r)} {f(y+r*.6)} L{f(x-a)} {f(y-b)} H{f(x+w-a)} L{f(x+w-r*.4)} {f(y+r*.6)} Z", tp, lw)
            + inside(F_, pa(F_, fl(fill or c)), front) + edge(F_, lw))
def shadow(x, y, rx, o=.2): return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx*1.25)}" ry="{f(max(9, min(27, rx*.17)))}" fill="url(#gl)" opacity="{round(o*2.1, 2)}"/>'
def ln(d, w, id, c=INK): return f'<path id="{id}" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 2"/>'   # a line that draws itself: D.to("#id", t, {"strokeDashoffset": 1}, {"strokeDashoffset": 0})
def st(inner, x, y, s, rot, id, w=0): return (f'<g id="{id}-w">{shadow(x, y + 4, w * s)}</g>' if id and w else shadow(x, y + 4, w * s) if w else "") + g(inner, x, y, s, rot, id)
def card(x, y, w, h, r=44, c=WHITE, small=False):
    """a screen or a paper: no outline, a lit face, a thin edge, a soft shadow"""
    e = {WHITE: "#CDD6BD", INK: "#A9B49A", LIME: "#8DB71A"}.get(c, "#CDD6BD"); k = 5 if small else 8
    return rect(x, y + k, w, h, r, e, f'filter="url(#{"ss" if small else "sh"})"') + rect(x, y, w, h, r, {WHITE: "url(#wv)", LIME: "url(#lv)", INK: "url(#ik)"}.get(c, c))
def tw(t): return sum(.25 if c == " " else .29 if c in "iljI!|.,:;’'" else .4 if c in "tfr()-" else .88 if c in "mwMW" else .67 if c.isupper() else .6 for c in t)   # how wide Rubik writes it, in parts of its size
def spot(x, y, rx, ry=None, o=.85, c="hl"): return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry or rx)}" fill="url(#{c})" opacity="{o}"/>'
