"""Mascot: a small figure explains one thing on a pale wall. Voice only, nobody is filmed. Read STYLE.md first.

    import sys, os; sys.path.insert(0, os.environ["STUDIO"] + "/styles/mascot"); from mascot import *
    D = Mascot("my-reel")
    D.say(0, D.at(2), "Two people,", "one [same night].")                      # exactly what the voice says; [ ] = the marker
    D.scene("a", 0, D.at(2), hold("a-card", my_card) + me("a-m", "point", 246))   # drawings on a page of 1080 x 1920
    D.live("a-m", 0, D.at(2)); D.stills(); D.done()
Page: words from y 356, graphics in x 140..940 and about 700 high, feet on GROUND = 1400, the mascot 280 px tall (S = 1.37), taller only on the last picture.
me = the figure that is drawn: the stand-in robot, until you give it yours (figure.py)."""
from shapes import *  # noqa: F401,F403
from colours import ON, MARK, brand, recolour  # noqa: F401
from storyboard import Board, Stories, bit, trace_  # noqa: E402,F401  one page that stays: kit/STORYBOARD.md
import motion as MO  # noqa: E402  how everything moves: kit/MOTION.md
from handover import *  # noqa: E402,F401,F403  one picture becomes the next, the mascot acts, and what the build finds missing
from handover import Acts  # noqa: E402
from figure import Figure, Picture, ROBOT  # noqa: E402,F401
O, S, GROUND, WAIT = 5, 1.37, 1400, "#B9C0AF"                                                # outline, the size of the mascot, floor, a word that is not said yet
me = ROBOT


class Mascot(Acts, Stories, Page):  # noqa: F405
    Broken = BuildError; _norm = staticmethod(FR.norm)  # noqa: F405
    def __init__(self, project, color="warm", motion=None, **k):
        """motion: "full" or "calm" (the quiet movement). color: a palette of colours.py, or brand("#RRGGBB"); warm = sky blue, yellow marker and window light; "" = the working colours"""
        self.pics, self._did, self._hands, self._marks, self._phrases, self._until, self._quiet = [], [], [], [], [], {}, False
        super().__init__(project, **k); self.color = os.environ.get("MASCOT_COLOR", color)
        self.fx = MO.Fx(self, motion, 1, font="Rubik", weight=800, main=(LIME, LIME), ok=(LIME, LIME), on=ON, z=16)      # D.fx: a stamp, a line that fills the screen, a landing. Its colour is the accent
        self.add_css(".pg{top:356px;font-weight:700;letter-spacing:-.02em} .pg .ln{line-height:1.24} .pg .mk{left:-.1em;right:-.1em;top:.12em;bottom:.06em;border-radius:.1em} .pg .mk b{background:" + MARK + "}")
        self.add_html(GDEFS + f'<svg style="position:absolute;inset:0" viewBox="0 0 1080 1920" width="1080" height="1920">{spot(560, 960, 640, 600)}</svg>')
    def say(self, t0, t1, *lines, size=68, now=False):
        """the whole phrase waits in grey; each word turns black when it is said. [ ] = the marker, drawn softly under its words"""
        n = self._pages; self._pages += 1; h, wi = "", 0; self._phrases.append((t0, t1))
        need = max((b[0] + b[1]) / 100 for b in self.measure([(re.sub(r"[\[\]]", "", x), "Rubik", 700) for x in lines])); size = min(size, (SAFE[1] - SAFE[0]) / need)      # the longest line stays between the margins
        if size < 58: raise BuildError(f"a line is too long to stay readable ({size:.0f} px): break it, {lines}")
        for ln in lines:
            out = ""
            for tok in re.findall(r"[^\s\[]*\[[^\]]+\]\S*|\S+", ln):
                keyed = "[" in tok; pre, inn, tail = (tok[:tok.index("[")], tok[tok.index("[") + 1:tok.index("]")], tok[tok.index("]") + 1:]) if keyed else ("", tok, ""); hs, first = [], None
                for j, w in enumerate(inn.split()):
                    sign = not FR.norm(w)                                                         # ? and : turn black with the word before them
                    if not sign:
                        sw = self.words[self._said]; self._said += 1; at = max(t0, sw["s"] - .05)
                        if FR.norm(sw["raw"]) != FR.norm((pre if j == 0 else "") + w): raise BuildError(f"the words on screen are not what is said: {w!r} against {sw['raw']!r} at {sw['s']:.2f} s")
                    first = at if first is None else first; i = f"w{n}_{wi}"; wi += 1
                    hs.append(f'<span class="w" id="{i}">{curly((pre if j == 0 and not keyed else "") + w)}</span>'); self.ft(f"#{i}", {"color": WAIT}, {"color": INK, "duration": .14, "ease": "power1.out"}, at)
                x = " ".join(hs)
                if keyed:
                    self._marks.append((first, sw["e"], inn, t1))
                    for part, z, when in ((pre, "p", first), (tail, "q", at)):
                        if part: self.ft(f"#mk{n}_{wi}{z}", {"color": WAIT}, {"color": INK, "duration": .14, "ease": "power1.out"}, when)
                    side = lambda part, z: f'<span id="mk{n}_{wi}{z}" style="position:relative;z-index:1">{curly(part)}</span>' if part else ""
                    self.ft(f"#mk{n}_{wi}", {"clipPath": "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": .4, "ease": "power2.out"}, first)
                    x = f'{side(pre, "p")}<span class="k"><i class="mk"><b id="mk{n}_{wi}"></b></i>{x}</span>{side(tail, "q")}'
                out += x + " "
            h += f'<span class="ln" style="font-size:{size:.1f}px">{out.strip()}</span>'
        self.html.append(f'<div class="pg" id="pg{n}">{h}</div>'); self.vis(f"#pg{n}", t0, t1)
        if self.fx.full:                                                              # the phrase rises in line by line and leaves upwards; the mascot and the floor stay
            q = [f"#pg{n} .ln:nth-child({i + 1})" for i in range(len(lines))]; end = t1 > self.T - .05
            for i, a in enumerate(q):
                if not now and t0 > .05: self.fx.init(a, y=58, opacity=0); self.fx.mv(a, t0 + .06 * i, .38, "softLand", y=0); self.fx.mv(a, t0 + .06 * i, .1, "cruise", opacity=1)
                if not end: self.fx.mv(a, t1 - .2 + .03 * i, .17, "accelExit", y=-46, opacity=0)
        elif not now and t0 > .05: self.ft(f"#pg{n}", {"opacity": 0}, {"opacity": 1, "duration": .2, "ease": "power1.out"}, t0)

    def done(self):
        self.story_notes(); self.write_judge(); bad = self.missing(); r = super().done(); c = self.color
        print("\n".join([f"WHAT A VIEWER WOULD MISS: {len(bad)}"] + ["  " + x for x in bad]) if bad else "nothing a viewer would miss was found; now look at the handovers yourself (studio/look)")
        if c: p = os.path.join(self.P, "index.html"); x = open(p).read(); open(p, "w").write(recolour(x, c))                                    # colours.py: the page is drawn in the working colours, then moved to the palette
        return r
    # ---- one page that stays (kit/storyboard.py: every move is explained there)
    def story(self, id, t0, t1, parts, front="", over=(), sounds=False, under=0, **k):
        """one page that stays, on the wall behind the mascot: parts = {"name": (its drawing around 0,0, width, height)}. The view moves over the parts only; the words, the floor and `front` (the mascot) stand still.
        Its window: y 612 to 1322, free between the words and the mascot's head: y 650 to 1110, its middle at (540, 880). The sounds are yours, with D.sfx; sounds=True lets each move bring its own"""
        t0, t1 = self.t(t0), min(self.t(t1), self.T); B = Board(self, id, t0, t1, parts, rise=(46, .42, .22), low=1322, over=over, sounds=sounds, **{**dict(mid=(540, 880), room=(820, 390), frame=(960, 450), sgn=1), **k})
        self.scene(id, t0, t1, f'<defs><linearGradient id="{id}mg" gradientUnits="userSpaceOnUse" x1="0" y1="612" x2="0" y2="1322"><stop offset="0" stop-color="#000"/><stop offset=".055" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                   f'<mask id="{id}m" maskUnits="userSpaceOnUse" x="-1080" y="0" width="3240" height="1920"><rect x="-1080" y="612" width="3240" height="710" fill="url(#{id}mg)"/></mask></defs><g id="{id}w"><g mask="url(#{id}m)"><g id="{id}cam">{B.svg()}</g></g></g>{front}', under)
        if t0 > .05: self.ft(f"#{id}w", {"opacity": 0}, {"opacity": 1, "duration": .25, "ease": "power2.out"}, t0)
        return self._board(B)

    # ---- movement: nothing springs back, nothing shakes. A picture stands still for a third of its time
    def ft(self, sel, frm, to, at): super().ft(sel, frm, self.fx.ease(to), at)
    def tween(self, sel, frm, to, at): super().tween(sel, frm, self.fx.ease(to), at)
    def fade(self, sel, at, d=.25, **frm):
        """appears where it stands, or from a few px away (x=, y=, scale=); with full movement it comes from further away and brakes"""
        if self.fx.full: frm = {k: 1 + max(-.45, min(.6, (v - 1) * 2.6)) if k == "scale" else max(-190, min(190, v * 2.8)) for k, v in frm.items()}; d = max(d, .36) if frm else .14
        ends = {k: (1 if k == "scale" else 0) for k in frm}
        for q in (sel, sel + "-w"):
            if q == sel or any(f'id="{q[1:]}"' in h for h in self.html): m = {k: v for k, v in frm.items() if q == sel or k == "x"}; self.ft(q, {"opacity": 0, **m, "transformOrigin": "50% 50%"}, {"opacity": 1, **{k: ends[k] for k in m}, "duration": d, "ease": "power2.out"}, at)
    def off(self, sel, at, d=.2, **to): self.tween(sel, {"opacity": 1, **{k: (1 if k == "scale" else 0) for k in to}}, {"opacity": 0, **to, "duration": d, "ease": "power1.in"}, at)
    def swap(self, old, new, at):
        """the same figure with another face or pose. By opacity: an inner "visible" would outlive its hidden scene"""
        self.st(new, {"opacity": 0}, 0); self.st(new, {"opacity": 1}, at); self.st(old, {"opacity": 0}, at)
    def wipe(self, id, at, d=.45, ease="power2.inOut"):
        """a drawing made with wiped() is uncovered from left to right"""
        self.ft(f"#{id}-c", {"scaleX": .001, "transformOrigin": "0% 50%"}, {"scaleX": 1, "duration": d, "ease": ease}, at)
    def travel(self, new, at, frm, here, d=.5):
        """the mascot goes from the last picture's place to this one's: (x, y, size) each. The only thing that crosses the page"""
        (x0, y0, s0), (x1, y1, s1) = frm, here
        for q in (new, new + "-w"):
            if any(f'id="{q}"' in h for h in self.html): self.ft(f"#{q}", {"x": x0 - x1, "y": (y0 - y1) if q == new else 0, "scale": s0 / s1, "svgOrigin": f"{x1} {y1}", "smoothOrigin": False}, {"x": 0, "y": 0, "scale": 1, "svgOrigin": f"{x1} {y1}", "smoothOrigin": False, "duration": d, "ease": "power2.inOut"}, at)
    def lift(self, sel, at, h=16, d=.4):
        if self.fx.full: h, d = h * 1.8, d * .85
        self.to(sel, at, {"y": 0}, {"y": -h}, d * .5, "sine.out"); self.to(sel, at + d * .5, {"y": -h}, {"y": 0}, d * .5, "sine.in")
