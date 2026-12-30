"""The page of the Mascot style: its colours, small words for drawing, and the moves every picture uses. A reel imports mascot.py, never this file. Read STYLE.md first.

It stands on kit/ar_kit.py like the other studio styles."""
import json, math, os, re, sys
if "ar_kit" not in sys.modules: sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), "kit"))
from ar_kit import *  # noqa: E402,F403
import facereel as FR  # noqa: E402
# Drawings are written in these working colours. When the page is finished, colours.py moves every one of them to the palette of the reel (sky blue and yellow, or yours)
BG, FLOOR, INK, LIME, WHITE = "#ECEFE6", "#DDE3D0", "#11160F", "#C8F53C", "#FFFFFF"           # LIME = the accent: what matters now
G1, G2, SOFT, SHADE, LIME2 = "#F2F4EC", "#DDE2D4", "#566050", "#DCE6C6", "#A6D01F"       # pale cell, closed cell, second text, shade on white, shade on the accent
TOP, GROUND, RIGHT, SAFE = 236, 1400, 930, (88, 992)                                      # feet stand on GROUND; nothing important further right than RIGHT in the lower half; words stay between SAFE
_n = [0]


def uid(p="i"): _n[0] += 1; return f"u{p}{_n[0]}"
def curly(s): return FR.esc(s).replace("'", "\u2019")
def f(v): return f"{v:.1f}".rstrip("0").rstrip(".")
def g(inner, x=0, y=0, s=1, rot=0, id=None, about=None):
    """a group: placed by the outer one, moved by the inner one (its id), so that an animation never fights with the place"""
    a = f' transform="translate({f(x)} {f(y)})' + (f' rotate({f(rot)}{" " + f(about[0]) + " " + f(about[1]) if about else ""})' if rot else "") + (f" scale({s:.3f})" if s != 1 else "") + '"'
    return f'<g{a}>' + (f'<g id="{id}">{inner}</g>' if id else inner) + "</g>"
def txt(t, x, y, size, anchor="start", w=800, c=INK, more=""):
    return f'<text x="{f(x)}" y="{f(y)}" font-family="Rubik" font-weight="{w}" font-size="{f(size)}" text-anchor="{anchor}" fill="{c}" {more}>{FR.esc(t)}</text>'
def line(d, w=9, c=INK, more=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
def rect(x, y, w, h, r=0, c=WHITE, more=""): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="{c}" {more}/>'


DEFS = ('<svg width="0" height="0" style="position:absolute"><defs><filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="24" stdDeviation="26" flood-color="#2A3520" flood-opacity=".19"/><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#2A3520" flood-opacity=".12"/></filter>'
        '<filter id="ss" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="11" stdDeviation="12" flood-color="#2A3520" flood-opacity=".22"/></filter><filter id="bl" x="-60%" y="-300%" width="220%" height="700%"><feGaussianBlur stdDeviation="12"/></filter></defs></svg>')


class Page(ArReel):  # noqa: F405
    who, label, lang = "MASCOT", "Mascot", None                                              # the name in the notes of the build, the name of the style, the language of the page (None = the one of script.json)
    def __init__(self, project, tail=0.5, **k):
        if os.path.isabs(project): P = project
        else: import where; P = where.project(project)
        if not os.path.exists(os.path.join(P, "build", "lines.json")): raise SystemExit(f"no voice yet: write {P}/script.json, then run voice.py (STYLE.md, Making a reel)")
        json.dump({"samples": []}, open(os.path.join(P, "build", "face.json"), "w"))                 # nobody is filmed
        super().__init__(P, plate="assets/blank.mp4", tail=tail, **k)
        self._said, self._pages, self.scenes = 0, 0, []
        self.add_css(f"""#room{{position:absolute;inset:0;background:{BG}}} #room i{{position:absolute;left:0;right:0;top:1322px;bottom:0;background:linear-gradient({FLOOR},#E7EBDD 60%)}}
.sc{{position:absolute;inset:0;visibility:hidden;overflow:visible}} .pg{{position:absolute;left:0;width:1080px;top:{TOP}px;text-align:center;visibility:hidden;z-index:20;font-family:Rubik;font-weight:800;color:{INK};letter-spacing:-.015em}}
.pg .ln{{display:block;white-space:nowrap;line-height:1.18}} .pg .w{{display:inline-block;position:relative}} .pg .k{{display:inline-block;position:relative;isolation:isolate}}
.pg .mk{{position:absolute;z-index:-1;left:-.13em;right:-.13em;top:.1em;bottom:.03em;transform:rotate(-1.1deg) skewX(-3deg)}} .pg .mk b{{position:absolute;inset:0;background:{LIME};border-radius:.07em}}""")
        self.add_html(f'{DEFS}<div id="room"><i></i></div>')

    def _lang(self):
        s = os.path.join(self.P, "script.json"); return json.load(open(s)).get("lang", "en") if os.path.exists(s) else "en"

    # ---- scenes and moves
    def vis(self, sel, t0, t1=None):
        if t0 > .001: self.st(sel, {"visibility": "hidden"}, 0)
        self.st(sel, {"visibility": "visible"}, max(0, t0))
        if t1 and t1 < self.T - .01: self.st(sel, {"visibility": "hidden"}, t1)
    def scene(self, id, t0, t1, svg):
        self.html.append(f'<svg class="sc" id="{id}" viewBox="0 0 1080 1920" width="1080" height="1920">{svg}</svg>'); self.vis(f"#{id}", t0, t1); self.scenes.append((id, t0, t1))
    def move(self, sel, at, frm, d=.32, ease="back.out(1.5)", o="50% 100%"):
        """arrives from `frm` to its drawn place"""
        self.ft(sel, {**frm, "transformOrigin": o}, {**{k: (1 if k in ("opacity", "scale", "scaleX", "scaleY") else 0) for k in frm}, "duration": d, "ease": ease}, at)
        w = sel + "-w"                                                             # its shadow comes with it, never before
        if any(f'id="{w[1:]}"' in h for h in self.html): self.ft(w, {"x": frm["x"]} if "x" in frm else {"opacity": 0}, {"x": 0, "duration": d, "ease": ease} if "x" in frm else {"opacity": 1, "duration": d, "ease": "power2.in"}, at)
    def sfx(self, fam, t, why="", db=0.0, **k):
        """every sound asked for is placed; the builder stops when one cannot be"""
        if not super().sfx(fam, t, why, db=db, **{"gap": .05, **k}): raise BuildError(f"no room for the sound {fam!r} at {t:.2f} s ({why})")
    def pop(self, sel, at, d=.3, frm=None, ease="back.out(1.8)", o="50% 50%"): self.move(sel, at, frm or {"scale": .6, "opacity": 0}, d, ease, o)
    # ---- the mascot acts
    def to(self, sel, at, frm, to, d=.2, ease="power2.inOut", o=None, **k): self.tween(sel, {**frm, **({"transformOrigin": o} if o else {})}, {**to, "duration": d, "ease": ease, **k}, at)
    def shake(self, sel, t0, t1, a, b=None, step=.08, o="50% 100%"):
        """back and forth between -a and a (or a and b), and still again at the end"""
        b = b or {k: -v for k, v in a.items()}; n = max(1, int((t1 - t0 - step) / step) // 2 * 2); z = {k: 0 for k in a}
        self.to(sel, t0, z, a, step / 2, "none", o); self.to(sel, t0 + step / 2, a, b, step, "sine.inOut", o, repeat=n, yoyo=True); self.to(sel, t0 + step / 2 + step * (n + 1), b, z, step, "power2.out", o)
    def live(self, id, t0, t1, blink=True, nod=1.0):
        """breathes, blinks, and nods on the words"""
        n = int((t1 - t0) / .52); self.to(f"#{id}-b", t0, {"scaleX": 1, "scaleY": 1}, {"scaleX": .99, "scaleY": 1.02}, .52, "sine.inOut", "50% 100%", repeat=n, yoyo=True)
        t = t0 + .55
        while blink and t < t1 - .2:
            self.to(f"#{id}-e", t, {"scaleY": 1}, {"scaleY": .08}, .06, "power2.in", "50% 50%"); self.to(f"#{id}-e", t + .06, {"scaleY": .08}, {"scaleY": 1}, .09, "power2.out", "50% 50%"); t += 1.7
        prev, k = {"rotation": 0, "y": 0}, 0
        for w in self.words:
            if t0 + .05 <= w["s"] < t1 - .1 and len(w["n"]) > 2:
                big = min(len(w["n"]), 9) / 9 * nod; nx = {"rotation": round((-1) ** k * (1.6 + 3 * big), 2), "y": round(2 + 4 * big, 2)}; k += 1
                self.to(f"#{id}-h", w["s"] - .04, prev, nx, .15, "power2.out", "50% 100%"); prev = nx
        if k: self.to(f"#{id}-h", min(t1 - .02, self.words[-1]["e"]) if t1 >= self.T - .05 else t1 - .02, prev, {"rotation": 0, "y": 0}, .2, "sine.inOut", "50% 100%")
    def hop(self, id, at, h=40, d=.34):
        self.to(f"#{id}-b", at, {"y": 0}, {"y": -h}, d * .45, "power2.out"); self.to(f"#{id}-b", at + d * .45, {"y": -h}, {"y": 0}, d * .55, "power2.in")
        self.to(f"#{id}-s", at + d, {"scaleX": 1, "scaleY": 1}, {"scaleX": 1.05, "scaleY": .93}, .07, "power2.out", "50% 100%"); self.to(f"#{id}-s", at + d + .07, {"scaleX": 1.05, "scaleY": .93}, {"scaleX": 1, "scaleY": 1}, .16, "back.out(2)", "50% 100%")
    def look(self, id, at, x, frm=0, d=.14): self.to(f"#{id}-k", at, {"x": frm}, {"x": x}, d)
    def arm(self, id, side, at, a, b=0, d=.2, ease="back.out(1.6)"):
        """turns the arm from a to b degrees around the shoulder; 0 = as drawn, - = further up on the right side. side: l or r"""
        x = next(re.search(rf'id="{id}-{side}" data-o="([^"]+)"', h) for h in self.html if f'id="{id}-{side}"' in h)[1]
        self.tween(f"#{id}-{side}", {"rotation": a, "svgOrigin": x}, {"rotation": b, "duration": d, "ease": ease}, at)
    def leave(self, sel, at, to, d=.28, ease="power2.in"): self.tween(sel, {k: (1 if k in ("opacity", "scale") else 0) for k in to}, {**to, "duration": d, "ease": ease}, at)
    def still(self, id, at, label): self.beat(id, "still", max(0, at - .4), min(self.T, at + .1), label, [at])

    def done(self):
        if self._said != len(self.words): raise BuildError(f"{len(self.words) - self._said} spoken words are not on screen, from {self.words[self._said]['raw']!r}")
        css = "#root *{box-sizing:border-box}\n" + "\n".join(self.css); page = "\n".join(self.html + self._audio()); ids = re.findall(r'\bid="([^"]+)"', page); twice = {i for i in ids if ids.count(i) > 1}
        if twice: raise BuildError(f"two things share a name: {sorted(twice)[:6]}")
        self.write_page(css, page, ["Rubik"], lang=self.lang or self._lang()); return self.finish(self.label)
