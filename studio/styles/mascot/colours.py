"""The colours of a reel, without touching a drawing: every working colour of the finished page is moved to a new family.

    D = Mascot("name")                                   # sky blue, yellow marker and window light
    D = Mascot("name", color="blue")                     # another palette of PAL
    D = Mascot("name", color=brand("#E4572E"))           # your own colour; brand("#E4572E", mark="#FFD35C") with a marker of its own
    MASCOT_COLOR=soft studio/look <name>                 # to try one

The accent keeps its light edge, its face and its deep side; the greys become cool or warm with it; the ink becomes navy."""
import math, re
ON, MARK = "#11160E", "#C8F53B"                                                               # the same to the eye as INK and LIME: writing on the accent, and the marker behind the words
#          accent: (lightness, chroma, hue) of its face; deep = its shaded side; grey hue; on = writing on the accent; mark = the marker; glow = (hue, strength) of the lit window, if another one
PAL = {
    "sky":  dict(face=(.775, .136, 224), deep=(.62, .132, 234), grey=242, on=None, mark="#6FD3F7"),
    "blue": dict(face=(.555, .190, 264), deep=(.42, .165, 266), grey=262, on="#FFFFFF", mark="#BCD0FF", glow=(262, .42)),
    "soft": dict(face=(.865, .075, 230), deep=(.70, .098, 236), grey=242, on=None, mark="#AEE0FA"),
    "warm": dict(face=(.775, .136, 224), deep=(.62, .132, 234), grey=242, on=None, mark="#FFD35C", glow=(88, .78)),
}
GLOW = {"#F8FFD9", "#D8F871", "#E4FF7C", "#DBFB6E", "#D6F86A", "#C3E851", "#E9FF9E", "#B9E62F"}   # what gives light: a window, the sun, the moon


def lch(h):
    r, g, b = (((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    l, m, s = ((.4122214708*r + .5363325363*g + .0514459929*b) ** (1/3), (.2119034982*r + .6806995451*g + .1073969566*b) ** (1/3), (.0883024619*r + .2817188376*g + .6299787005*b) ** (1/3))
    L, a, b = .2104542553*l + .793617785*m - .0040720468*s, 1.9779984951*l - 2.428592205*m + .4505937099*s, .0259040371*l + .7827717662*m - .808675766*s
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
def hexa(L, C, H):
    while True:                                                                              # too strong for a screen: less colour, same light
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H)); l, m, s = (L + .3963377774*a + .2158037573*b) ** 3, (L - .1055613458*a - .0638541728*b) ** 3, (L - .0894841775*a - 1.291485548*b) ** 3
        rgb = (4.0767416621*l - 3.3077115913*m + .2309699292*s, -1.2684380046*l + 2.6097574011*m - .3413193965*s, -.0041960863*l - .7034186147*m + 1.707614701*s)
        if C < .002 or all(-.002 <= v <= 1.002 for v in rgb): break
        C *= .96
    return "#" + "".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1/2.4) - .055)):02X}" for v in (min(1, max(0, v)) for v in rgb))
def mix(x, pts):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if x <= b: return p + (q - p) * max(0, (x - a) / (b - a))
    return pts[-1][1]


def one(h, P):
    h = h.upper()
    if h == ON: return P["on"] or one("#11160F", P)
    if h == MARK: return P["mark"]
    if h == "#FFFFFF" or h == "#000000": return h
    L, C, H = lch(h); (fl, fc, fh), (dl, dc, dh) = P["face"], P["deep"]
    if h in GLOW and P.get("glow"): return hexa(min(.985, L * .985), C * P["glow"][1], P["glow"][0])
    if C > .062 or (L > .97 and C > .035):                                                    # the accent
        hi = 1 - (1 - fl) * .28; L2 = mix(L, [(0, 0), (.69, dl), (.905, fl), (.975, hi), (1, .99)]); k = min(1.08, C / .205)
        return hexa(L2, mix(L, [(0, dc * .5), (.69, dc), (.905, fc), (.975, fc * .5), (1, fc * .1)]) * (k if L <= .93 else 1), mix(L, [(.69, dh), (.905, fh), (1, fh)]))
    if L < .6: return hexa(mix(L, [(0, 0), (.2, .222), (.6, .6)]), mix(L, [(0, .02), (.2, .070), (.42, .058), (.6, .036)]), mix(L, [(.2, 277), (.6, P["grey"] + 12)]))
    return hexa(L, C * (1.15 if C > .03 else .8), P["grey"] - 6 if C > .03 else P["grey"])   # greys, and the shade on white
def brand(face, mark=None, glow=None, on=None):
    """a palette from one colour: its shaded side, and white or dark writing on it. Greys stay cool and neutral. mark = the marker behind the words, else a pale version; glow = the light in a window, else yellow"""
    L, C, H = lch(face); dark = L < .62; g = lch(glow) if glow else (0, .16, 88)
    return dict(face=(L, C, H), deep=(max(.3, L - .15), C * .95, H + 8), grey=242, on=on or ("#FFFFFF" if dark else None), mark=(mark or hexa(.88, min(C, .09), H)).upper(), glow=(g[2], g[1] / .205))


def recolour(page, name):
    """name: a palette of PAL, or one made by brand()"""
    P, seen = name if isinstance(name, dict) else PAL[name], {}
    page = re.sub(r"#[0-9A-Fa-f]{6}(?=[0-9A-Fa-f]{2}\b|\b)", lambda m: seen.setdefault(m[0], one(m[0], P)), page)
    return re.sub(r"rgba\((\d+), ?(\d+), ?(\d+),", lambda m: "rgba(%d, %d, %d," % tuple(int(one("#%02X%02X%02X" % tuple(map(int, m.groups())), P)[i:i + 2], 16) for i in (1, 3, 5)), page)
