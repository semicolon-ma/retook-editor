"""Full movement: how things move in the studio styles.
What it does by itself, what you choose, and the rules: MOTION.md in this folder. The curves are the measured ones of the skill motionmaxxing by Tejas Makwana (Apache-2.0): ../CREDITS.md.

    K = RedStage(P)                         # full movement; motion="calm" (or MOTION=calm studio/look ...) gives the quiet look
    K.email("m1", ..., via="dive")          # how a picture arrives: push (the next point), dive (closer, into it), back (a step back: the whole), rise, fall, fade, none (this video has a handover of its own)
    K.fx.slam("#m1stamp", 4.06, hit=["#m1_pg"])                       # any element, by its selector: comes down hard, what it hits gives way
    K.fx.stamp("ماشي نتا", 4.06, 520, 985, until=5.38, hit=["#m1_pg"])  # the same with a stamp made for you
    K.fx.cover(4.98, "أتمنى أن تكون بخير", (46, 666, 988, 190))       # a line grows until it fills the screen, then lifts off
    K.fx.slice("أتمنى أن تكون بخير", 23.58, 24.5, 540, 590)           # it lands, it is cut in two
    K.fx.roll(12.24, [(12.24, 4), (13.14, 1)], until=14.4)            # a big number that rolls
A time of a landing is the moment it hits: the way there starts before it, the sound sits on it."""
import json, os, re

CURVES = """(() => { const g = f => t => (t <= 0 ? 0 : t >= 1 ? 1 : f(t)), out = p => t => 1 - Math.pow(1 - t, p), inn = p => t => Math.pow(t, p),
    expo = k => { const d = 1 - Math.exp(-k); return t => (1 - Math.exp(-k * t)) / d; }, snap = (w, u) => { const n = w * (1 - Math.exp(-1 / u)) + 1 - w; return t => (w * (1 - Math.exp(-t / u)) + (1 - w) * t) / n; },
    spring = (c, o) => { const f = t => 1 - Math.exp(-c * t) * (Math.cos(o * t) + (c / o) * Math.sin(o * t)), n = f(1); return t => f(t) / n; }, sm = p => t => { const a = Math.pow(t, p), b = Math.pow(1 - t, p); return a / (a + b); };
    const E = { softLand: expo(3.41), snapSettle: snap(.942, .118), whip: out(2.52), glide: out(1.7), cruise: t => t, softInOut: sm(1.42), gentleIn: inn(2.07), accelExit: inn(2.6), crashOut: inn(3.97), popOver: spring(2.67, 4.36) };
    for (const k in E) gsap.registerEase(k, g(E[k])); })();"""
# the eases the styles are written with, and what they become. Nothing springs back: a spring lands at once instead
EASES = ((r"(back|elastic|bounce)\.(out|inOut)", "snapSettle"), (r"power[234]\.out", "softLand"), (r"power[234]\.inOut", "softInOut"), (r"(power[234]|back|elastic|bounce)\.in(?!O)", "accelExit"))
# how a part of a drawing enters: (what it starts from, its curve, its seconds)
HOW = {"pop": ({"opacity": 0, "scale": .55}, "snapSettle", .36), "fade": ({"opacity": 0}, "none", .12), "clear": ({"opacity": .34}, "none", .12), "drop": ({"opacity": 0, "y": -230}, "softLand", .42), "fall": ({"opacity": 0, "y": -320}, "softLand", .46), "rise": ({"opacity": 0, "y": 200}, "softLand", .42),
       "slam": ({"opacity": 0, "scale": 2.1}, "gentleIn", .14), "swing": ({"opacity": 0, "rotation": -14}, "softLand", .5), "left": ({"opacity": 0, "x": -180}, "softLand", .42), "right": ({"opacity": 0, "x": 180}, "softLand", .42), "growx": ({"scaleX": 0}, "softLand", .5), "growy": ({"scaleY": 0}, "softLand", .5)}
NEAR = {"x": 260, "y": 320, "rotation": 26, "scale": .8}      # the farthest a part starts from its place (scale: .2 to 1.8)
HOME = {"x": 0, "y": 0, "scale": 1, "scaleX": 1, "scaleY": 1, "rotation": 0, "rotationX": 0, "rotationY": 0, "opacity": 1}
VIAS = ("push", "dive", "back", "rise", "fall", "fade", "none")
DRIFT = 1.03                                                  # a picture that stands comes 3 % closer until it goes


def level(v=None):
    v = v or os.environ.get("MOTION") or "full"
    if v not in ("full", "calm"): raise ValueError(f"motion={v!r}: it is 'full' or 'calm'")
    return v


class Fx:
    """the movement of one video. sgn = the reading direction (-1 in Arabic: the next picture comes from the left). look = {"font", "weight", "main", "ok", "z"} of the style, for what is drawn here"""
    def __init__(self, reel, motion=None, sgn=1, **look):
        self.K, self.full, self.sgn = reel, level(motion) == "full", sgn; self.S, self.pages, self._n, self._reg, self._floor, self.notes = {}, {}, 0, False, None, []
        self.look = {"font": "sans-serif", "weight": 900, "main": ("#F5262E", "#B00D14"), "ok": ("#34d673", "#0F8A3F"), "white": "#fff", "on": "#fff", "z": 40, "w": 1080, "h": 1920, **look}

    # ---- small tools: every element remembers where it is, so a move only names where it goes
    def _curves(self):
        if not self._reg: self._reg = True; self.K.base.append(CURVES)      # every line of the base runs before the time line
    def _seen(self, t):
        v = getattr(self.K, "vis", None)
        if isinstance(v, list): v.append(t)
    def raw(self, sel, frm, to, t):
        """a move with the curve it names, past the softening of the style"""
        self._curves(); self.K.tl.append(f'tl.fromTo("{sel}", {json.dumps(frm)}, {json.dumps({**to, "immediateRender": False})}, {max(0, t):.3f});'); n = getattr(self.K, "_note", None)
        if n: n(sel, t, to.get("duration", 0), frm, to)
    def init(self, sel, **p):
        """what it looks like before its first move. For a part of an SVG that grows or turns: svgOrigin="540 900" (once, here)"""
        self.S[sel] = {k: v for k, v in p.items() if k not in ("svgOrigin", "transformOrigin")}; self.K.base.append(f'gsap.set("{sel}", {json.dumps(p)});')
    def mv(self, sel, t, d, ease="softLand", new=True, **to):
        """from where it is to these values. new=False: nothing new for the eye (a slow drift, a second layer)"""
        s = self.S.setdefault(sel, {}); self.raw(sel, {k: s.get(k, HOME.get(k)) for k in to}, {**to, "duration": round(d, 3), "ease": ease}, t); s.update(to)
        if new: self._seen(t)
    def put(self, sel, t, **p): self.K.tl.append(f'tl.set("{sel}", {json.dumps(p)}, {max(.001, t):.3f});'); self.S.setdefault(sel, {}).update(p)
    def on(self, sel, t): self.put(sel, t, opacity=1); self._seen(t)
    def off(self, sel, t): self.put(sel, t, opacity=0)
    def sound(self, fam, t, why, db=0.0, **k):
        if fam: self.K.sfx(fam, t, why, db=db, **k)

    # ---- moves with a weight
    def jolt(self, sel, t, y=16, r=1.2, d=.34):
        """it was hit: it gives way at once and comes back"""
        s = self.S.setdefault(sel, {}); y0, r0 = s.get("y", 0), s.get("rotation", 0); self.raw(sel, {"y": y0 + y, "rotation": r0 + r}, {"y": y0, "rotation": r0, "duration": d, "ease": "softLand"}, t)
    def shock(self, sel, t):
        """something of a page came down on it: the whole page gives way (not while it is still coming in or already leaving)"""
        for i, p in self.pages.items():
            if re.match(re.escape("#" + i) + r"(?![0-9])", sel) and p["t0"] + .5 < t < p["t1"] - .6: self.jolt(p["sel"], t, 14, .7, .4)
    def squash(self, sel, t, k=1.0):
        """something fell into it or on it"""
        self.raw(sel, {"scaleX": 1 + .05 * k, "scaleY": 1 - .09 * k}, {"scaleX": 1, "scaleY": 1, "duration": .3, "ease": "softLand"}, t)
    def land(self, sel, t, frm="below", d=.42, r=None, far=None, sound="whoosh-soft", why="it lands", **o):
        """an object comes in and lands at t + d. frm: below, above, left, right (from outside), near (from the camera), deep (from far behind)"""
        w, h = self.look["w"], self.look["h"]; a = {"below": {"y": far or h * .42}, "above": {"y": -(far or h * .42)}, "left": {"x": -(far or w * .9)}, "right": {"x": far or w * .9}, "near": {"scale": far or 1.8}, "deep": {"scale": far or .4}}[frm]
        r = {"below": 12, "above": -10, "left": -18, "right": 18}.get(frm, 0) if r is None else r; self.init(sel, **{**a, **({"rotation": r} if r else {}), "opacity": 0, **o}); self.on(sel, t); self.mv(sel, t, d, "softLand", new=False, **{k: HOME[k] for k in a}, **({"rotation": 0} if r else {})); self.sound(sound, t + .08, why, db=-3); return t + d
    def throw(self, sel, t, to="left", d=.3, r=None, sound="swipe", why="thrown out"):
        """it leaves, faster and faster, and is gone"""
        w, h = self.look["w"], self.look["h"]; z = {"left": ("x", -w * 1.1, -10), "right": ("x", w * 1.1, 10), "up": ("y", -h * .8, 4), "down": ("y", h * .6, -4)}[to]; self.mv(sel, t, d, "accelExit", **{z[0]: round(z[1]), "rotation": z[2] if r is None else r}); self.off(sel, t + d + .01); self.sound(sound, t + .06, why, db=-2); return t + d
    def slam(self, sel, t, z=2.6, r=-22, to=0, hit=(), sound="stamp", why="it comes down", db=2, o=None, weight=True):
        """it comes down and hits at t: small moment before, everything it hits gives way. The point of a video is one of these; more than two and none counts"""
        self.init(sel, scale=z, rotation=r, opacity=0, **({"svgOrigin": f"{o[0]:g} {o[1]:g}"} if o else {})); self.on(sel, t - .13); self.mv(sel, t - .13, .13, "gentleIn", new=False, scale=1, rotation=to); self.mv(sel, t, .06, "cruise", new=False, scale=.93); self.mv(sel, t + .06, .3, "softLand", new=False, scale=1)
        for q in hit: self.jolt(q, t, 28, 1.6, .5)
        self.sound(sound, t, why, db=db); self.sound("bass" if weight else None, t + .01, "its weight", gap=.01)
    def press(self, sel, t, to=.86, sound="click", why="pressed", o=None):
        """a button gives way under a finger at t"""
        if o: self.init(sel, svgOrigin=f"{o[0]:g} {o[1]:g}")
        self.mv(sel, t - .06, .07, "cruise", scale=to); self.mv(sel, t + .02, .26, "softLand", new=False, scale=1); self.sound(sound, t, why)
    def write(self, sel, t, d=.36, sound="marker", why="written by hand", rtl=None):
        """handwriting: it is uncovered from the side one starts to write. Whole words, never letter by letter"""
        rtl = self.sgn < 0 if rtl is None else rtl; a = "inset(-30% -5% -30% 105%)" if rtl else "inset(-30% 105% -30% -5%)"; self.init(sel, clipPath=a); self.mv(sel, t, d, "softInOut", clipPath="inset(-30% -5% -30% -5%)"); self.sound(sound, t + .04, why, db=-2)
    def turn(self, old, new, t, sound="success", why="it turns round"):
        """one thing turns over and shows the other one in its place"""
        self.init(old, rotationX=0); self.init(new, rotationX=-90, opacity=0); self.mv(old, t - .09, .09, "gentleIn", rotationX=90); self.off(old, t); self.put(new, t, opacity=1); self.mv(new, t, .24, "softLand", rotationX=0); self.sound(sound, t + .02, why)
    def drift(self, sel, t0, t1, to=DRIFT): self.mv(sel, t0, max(.1, t1 - t0), "cruise", new=False, scale=to)

    # ---- things drawn here, in the colours and the font of the style
    def layer(self, inner, z=None, css=""):
        self.K.add_html(f'<div style="position:absolute;inset:0;z-index:{self.look["z"] if z is None else z};pointer-events:none;{css}">{inner}</div>')
    def _name(self, p): self._n += 1; return f"fx{p}{self._n}"
    def _fill(self, tone): return self.look[tone] if tone in ("main", "ok") else tone if isinstance(tone, (tuple, list)) else (tone, tone)
    def _size(self, text, size, w): b = self.K.measure([(text, self.look["font"], self.look["weight"])])[0]; return min(size, w / (b[0] + b[1]) * 100)
    def _type(self, size, c=None): c = c or self.look["on"]; return f'font-family:\'{self.look["font"]}\';font-weight:{self.look["weight"]};font-size:{size:.0f}px;color:{c};white-space:nowrap;direction:{"rtl" if self.sgn < 0 else "ltr"};display:flex;align-items:center;justify-content:center'
    def stamp(self, text, t, x, y, tone="main", until=None, size=150, w=560, r=-9, hit=(), z=None, why="the stamp", db=3):
        """a rubber stamp comes down on the word, its middle at x, y"""
        i = self._name("s"); f = self._size(text, size, w); c = self._fill(tone)[1]; q = "#" + i
        ink = '<svg width="0" height="0" style="position:absolute"><filter id="fxink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -9 5.6" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter></svg>' if not getattr(self, "_ink", False) else ""; self._ink = True
        self.layer(ink + f'<div id="{i}" style="position:absolute;left:{x}px;top:{y}px;opacity:0"><div style="position:absolute;transform:translate(-50%,-50%);padding:{f * .1:.0f}px {f * .36:.0f}px {f * .22:.0f}px;border-radius:{f * .16:.0f}px;background:rgba(255,255,255,.92)"><div style="filter:url(#fxink);padding:{f * .02:.0f}px {f * .22:.0f}px {f * .1:.0f}px;border:{f * .1:.0f}px solid {c};border-radius:{f * .12:.0f}px;line-height:1.25;{self._type(f, c)}">{text}</div></div></div>', z)
        self.slam(q, t, 2.7, r - 14, r, hit, "stamp", why, db)
        if until: self.off(q, until)
        return q
    def cover(self, t, text, box, tone="main", hold=.04, d=.4, up=True, r=20, z=None, sound="whoosh-big"):
        """a line that is already on the screen (box = x, y, w, h) grows until it fills the whole screen, and lifts off what comes next. Change the picture under it at the time this returns"""
        W, H = self.look["w"], self.look["h"]; i = self._name("c"); a, b = self._fill(tone); x, y, w, h = box; f = self._size(text, h * .56, w * .9); full = t + d + hold
        self.layer(f'<div id="{i}" style="position:absolute;inset:0;opacity:0;background:linear-gradient(180deg,{a},{b})"></div><div id="{i}w" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:0;{self._type(f)}">{text}</div>', self.look["z"] + 4 if z is None else z)
        q, u = "#" + i, f"#{i}w"; self.init(q, clipPath=f"inset({y}px {W - x - w}px {H - y - h}px {x}px round {r}px)", y=0, opacity=0); self.init(u, scale=1, y=0, opacity=0)
        self.on(q, t); self.put(u, t, opacity=1); self.mv(u, t, d, "crashOut", new=False, scale=1.1); self.mv(q, t, d, "crashOut", new=False, clipPath="inset(0px 0px 0px 0px round 0px)"); self.sound("riser", t + d - .02, "the line fills the screen", db=-4, maxlen=.8)
        for s in (q, u): self.mv(s, full, .4, "whip", new=s == q, y=-H - 40 if up else H + 40); self.off(s, full + .42)
        self.sound(sound, full + .06, "it lifts off", db=-2); return full
    def slice(self, text, t, cut, x, y, w=780, h=140, size=74, tone="main", until=None, z=None):
        """a line lands at t and is cut in two at `cut`: what one never says, what is over"""
        i = self._name("k"); a, b = self._fill(tone); f = self._size(text, size, w - 84); half = lambda n, p: f'<div id="{i}{n}" style="position:absolute;inset:0;clip-path:polygon({p})"><div style="position:absolute;inset:0;border-radius:19px;background:linear-gradient(180deg,{a},{b});padding-bottom:8px;{self._type(f)}">{text}</div></div>'
        self.layer(f'<div id="{i}" style="position:absolute;left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w}px;height:{h}px;opacity:0">{half("a", "-60% -60%,160% -60%,160% 40%,-60% 62%")}{half("b", "-60% 62%,160% 40%,160% 160%,-60% 160%")}</div><div id="{i}l" style="position:absolute;left:{x - w / 2 - 60:.0f}px;top:{y - 5:.0f}px;width:{w + 120}px;height:9px;border-radius:5px;background:{self.look["white"]};transform-origin:100% 50%"></div>', z)
        q = "#" + i; self.init(q, scale=1.6, y=130, opacity=0); self.on(q, t); self.mv(q, t, .26, "snapSettle", new=False, scale=1, y=0); self.sound("impact", t + .05, "the line lands", db=-3); l = q + "l"; self.init(l, scaleX=0, rotation=-3); self.mv(l, cut - .05, .09, "cruise", scaleX=1); self.put(l, cut + .04, transformOrigin="0% 50%"); self.mv(l, cut + .05, .1, "cruise", new=False, scaleX=0)
        for n, s in (("a", -1), ("b", 1)): self.init(q + n); self.mv(q + n, cut, .3, "softLand", new=False, x=11 * s, y=5 * s, rotation=.7 * s); self.put(q + n, cut + .05, filter="grayscale(1) brightness(.62)")
        self.sound("tear", cut, "cut in two", db=1)
        if until: self.off(q, until)
        return q
    def roll(self, t, steps, until, x=540, y=825, size=640, fill="linear-gradient(180deg,#fff 22%,#8d8d98 82%)", z=None):
        """a big number that rolls: steps = [(when, number), ...]; the first one comes up from below at t"""
        i = self._name("n"); H = round(size * 1.08); ns = sorted({n for _, n in steps}); at = lambda n: -ns.index(n) * H; pad = H * .06; m = f"linear-gradient(transparent {pad:.0f}px,#000 {H * .2:.0f}px,#000 {H * .84:.0f}px,transparent {H * .98:.0f}px)"
        self.layer(f'<div id="{i}" style="position:absolute;left:{x - size:.0f}px;top:{y - H / 2:.0f}px;width:{size * 2}px;height:{H}px;overflow:hidden;opacity:0;-webkit-mask-image:{m};mask-image:{m}"><div id="{i}c">' + "".join(f'<div style="height:{H}px;line-height:{H}px;text-align:center;font-family:\'{self.look["font"]}\';font-weight:{self.look["weight"]};font-size:{size}px;background:{fill};-webkit-background-clip:text;background-clip:text;color:transparent">{n}</div>' for n in ns) + "</div></div>", z)
        q, c = "#" + i, f"#{i}c"; n0 = steps[0][1]; self.init(q, opacity=0); self.init(c, y=at(n0) + H * .9); self.on(q, t); self.mv(c, t, .36, "softLand", new=False, y=at(n0)); self.sound("impact", t + .12, f"{n0}", db=-3)
        for w, n in steps[1:]: self.mv(c, w, .34 + .08 * abs(ns.index(n) - ns.index(n0)), "softInOut", y=at(n)); self.sound("tick", w + .16, f"rolls to {n}"); n0 = n
        self.mv(q, until - .22, .22, "accelExit", new=False, scale=1.3, opacity=0); return q

    # ---- titles: the lines rise in one after the other and leave upwards
    def lines(self, sels, under, t0, t1, now=False, stay=False, step=.07, y=70, away="up"):
        out = {"y": -round(y * .85)} if away == "up" else {"x": -90 * self.sgn}
        for n, q in enumerate(sels):
            if not now: self.init(q, y=y, opacity=0); self.mv(q, t0 + step * n, .4, "softLand", new=False, y=0); self.mv(q, t0 + step * n, .1, "cruise", new=False, opacity=1)
            if not stay: self.mv(q, t1 - .24 + .04 * n, .2, "accelExit", new=False, **out, opacity=0)
        if under:
            if not now: self.init(under, scaleX=0); self.mv(under, t0 + .2, .34, "softLand", new=False, scaleX=1)
            if not stay: self.mv(under, t1 - .24, .18, "accelExit", new=False, scaleX=0)

    def caps_wait(self, caps, changes):
        """while the speaker's picture grows or shrinks no caption stands on the face: the old one goes when it starts, the new one comes `wait` later. changes = [(time, wait), ...]"""
        line = lambda c, o, t: f'tl.set("#{c["id"]}", {{"opacity": {o}}}, {t:.3f});'; tl = self.K.tl
        for c in caps:
            for t, w in changes:
                a, b = line(c, 1, c["t0"]), line(c, 0, c["t1"])
                if abs(c["t0"] - t) < .12 and c["t1"] > t + w + .14 and a in tl: tl[tl.index(a)] = line(c, 1, t + w)
                if abs(c["t1"] - t) < .12 and c["t0"] < t - .3 and b in tl: tl[tl.index(b)] = line(c, 0, t - .08)

    # ---- from one picture to the next
    def via(self, **how):
        """K.fx.via(s0="dive", h2="back"): how these pictures come in, for scenes that take no via of their own"""
        for i, v in how.items():
            if i not in self.pages or v not in VIAS: raise ValueError(f"via({i}={v!r}): the pictures are {', '.join(self.pages)}; the ways are {', '.join(VIAS)}")
            self.pages[i]["via"] = v
    def page(self, sid, sel, t0, t1, via=None, drift=True, root=None, stay=False):
        """a picture whose way in and out is made at the end, when its neighbours are known. sel = the layer that moves, root = the element that is shown and hidden"""
        if via not in VIAS + (None,): raise ValueError(f"{sid}: via={via!r}. There are: {', '.join(VIAS)}")
        self.pages[sid] = {"sel": sel, "t0": t0, "t1": t1, "via": via, "drift": drift, "root": root or sel, "stay": stay, "in": None, "out": None}
    def own(self, old, new):
        """this change is made by somebody else (K.push between two storyboards)"""
        if old in self.pages: self.pages[old]["out"] = "own"
        if new in self.pages: self.pages[new]["in"] = "own"
    def floor(self, sel): """a ground larger than the frame: it goes a little of the way with every change"""; self._floor = sel; self.init(sel, x=0, y=0, scale=1)
    IN = {"push": lambda s: {"x": 960 * s}, "dive": lambda s: {"scale": .5}, "back": lambda s: {"scale": 1.7}, "rise": lambda s: {"y": 640}, "fall": lambda s: {"y": -640}}
    OUT = {"push": lambda s: {"x": -1120 * s}, "dive": lambda s: {"scale": 2.1}, "back": lambda s: {"scale": .5}, "rise": lambda s: {"y": -640}, "fall": lambda s: {"y": 640}}
    GROUND = {"push": lambda s: {"x": -90 * s}, "dive": lambda s: {"scale": 1.14}, "back": lambda s: {"scale": 1}, "rise": lambda s: {"y": -80}, "fall": lambda s: {"y": 80}}
    SOUND = {"push": "swipe", "dive": "zoom", "back": "zoom", "rise": "whoosh-soft", "fall": "whoosh-soft"}
    def finish(self, covered=lambda t: False, opened=lambda t: False, end=None):
        """makes the ways in and out. covered(t): the speaker's picture grows over the page at t, so it stays until it is covered. opened(t): the speaker has just stepped back at t"""
        if not self.full: return
        P = sorted(self.pages.items(), key=lambda q: q[1]["t0"]); run = []; g = {"x": 0, "y": 0, "scale": 1}; end = end or self.K.T
        for n, (sid, p) in enumerate(P):
            prev = P[n - 1][1] if n else None; nxt = P[n + 1][1] if n + 1 < len(P) else None; joined = bool(prev and abs(prev["t1"] - p["t0"]) < .25); q, t0, t1 = p["sel"], p["t0"], p["t1"]
            v = p["via"] or ("rise" if opened(t0) or not joined else "push"); s = self.sgn; self.S.setdefault(q, {})
            if p["in"] != "own" and v != "none" and t0 > .05:
                a = t0 - (.05 if joined else 0); self.put(p["root"], a, opacity=1)
                if v == "fade": self.mv(q, a, .2, "cruise", new=False, opacity=1) if self.S[q].get("opacity") == 0 else self.raw(q, {"opacity": 0}, {"opacity": 1, "duration": .2, "ease": "cruise"}, a)
                else:
                    w = self.IN[v](s); self.K.base.append(f'gsap.set("{q}", {json.dumps(w)});'); self.S[q].update(w); self.mv(q, a, .46 if v in ("push", "rise", "fall") else .4, "softLand", new=False, **{k: HOME[k] for k in w})
                    if v in ("dive", "back"): self.raw(q, {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "cruise"}, a)
                    self.sound(self.SOUND[v], t0 + .04, "the next picture", db=-5)
                    if self._floor:
                        k = self.GROUND[v](s); k = {"scale": k["scale"]} if "scale" in k else {a_: (g[a_] + b_ if abs(g[a_] + b_) < 280 else b_) for a_, b_ in k.items()}
                        if any(g[a_] != b_ for a_, b_ in k.items()): self.mv(self._floor, a, .5, "whip", new=False, **k); g.update(k)
                run.append((t0, v))
            if p["stay"] or t1 > end - .05: self.drift(q, t0 + .46, end) if p["drift"] else None; continue
            out = "own" if p["out"] == "own" else "cover" if covered(t1) else (nxt["via"] or "push") if nxt and nxt["in"] != "own" and abs(nxt["t0"] - t1) < .25 else "fall"; d = .2; b = t1 - d + .03
            if p["drift"] and b - t0 > 1: self.drift(q, t0 + .46 if t0 > .05 else 0, t1 + .3 if out == "cover" else b)
            if out == "own": continue
            if out == "cover": self.put(p["root"], t1 + .34, opacity=0); continue
            if out == "none": self.put(p["root"], t1, opacity=0); continue
            if out == "fade": self.raw(q, {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "cruise"}, t1 - .14)
            else:
                self.mv(q, b, d, "accelExit", new=False, **self.OUT[out](s))
                if out in ("dive", "back"): self.raw(q, {"opacity": 1}, {"opacity": 0, "duration": .12, "ease": "gentleIn"}, t1 - .09)
            self.put(p["root"], t1 + .04, opacity=0)
        same = 1
        for (_, a), (t, b) in zip(run, run[1:]):
            same = same + 1 if a == b else 1
            if same == 4: self.notes.append(f"  FOUR TIMES THE SAME CHANGE: '{b}' again at {t:.1f} s. Say what the picture does: via='dive' (into it), 'back' (the whole), 'rise', 'fall', or a handover of its own with via='none'")

    # ---- what the styles ask when they draw
    def ease(self, to):
        """the movement of a style, written with GSAP's names, on the measured curves"""
        if not self.full: return to
        e = str(to.get("ease", "")); n = next((v for k, v in EASES if re.match(k, e)), None)
        if n is None: return to
        self._curves(); return {**to, "ease": n}
