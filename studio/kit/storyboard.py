"""One page that stays: graphics are added to it, make room, hide, come back and turn to colour, while the view comes closer, slides on and goes back out.
Shared by the studio styles (styles/red-stage, red-stage-podcast, daylight, mascot). The plan and the rules: STORYBOARD.md in this folder.

    B = K.story("p1", 13.9, 27.7, {"a": (svg, 312, 460), "b": (svg, 312, 460), "card": (svg, 800, 420)})      # a part = its drawing around 0,0, its width and its height; drawn in this order, the last one on top
    B.put("a", 540, 372, 1.2)                        # there when the page opens
    B.row(14.4, "a", "b")                            # b comes beside a; a makes room first (names in reading order)
    B.room(17.1, "a", "b", new="card")               # a and b become a small row at the top, the card comes up in the same movement
    B.hide("n0"); B.reveal("n0", 19.5)               # there, but out of focus; sharp on its word
    B.look(18.6, "card"); B.look(21.5, "b"); B.look(26.3)      # closer on the card, on to b, back out to the whole page
    K.push("p0", "p1")                               # from one storyboard to the next

Times are seconds or word refs, like everywhere. Inside a drawing, a piece that moves or shows by itself gets a name: bit("n0", svg), or id="@n0".
What never moves: the title, the captions, the speaker and the ground. Rules and when to use it: STYLE.md of each style, "One page that stays"."""
import json, math, re

REST = .45                                                    # at least this much of a storyboard stands still (half is a good value)
CLOSE, FAR = 1.6, .55                                         # the view never comes closer nor goes farther than this
SMOOTH = {"power2.inOut": lambda u: 2 * u * u if u < .5 else 1 - (2 - 2 * u) ** 2 / 2, "power3.inOut": lambda u: 4 * u ** 3 if u < .5 else 1 - (2 - 2 * u) ** 3 / 2, "sine.inOut": lambda u: (1 - math.cos(math.pi * u)) / 2}


def bit(name, *svg): return f'<g id="@{name}">{"".join(svg)}</g>'
def r2(v): return round(v, 2)


class View:
    """the view over one page, in the drawing's own px. mid = the middle of its window, room = the size of a group of parts as it is laid out, frame = the largest a part may become when the view comes closer.
    seen(t) tells the style that something new happens. follow = what goes with the view in its own way: [(selector, function of the view, its origin)]"""
    def __init__(self, reel, sid, t0, t1, mid=(540, 345), room=(880, 600), frame=(1100, 680), sgn=1, seen=None, follow=(), sounds=True):
        self.K, self.sid, self.t0, self.t1, self.mid, self.size, self.frame, self.sgn, self.follow, self.sounds = reel, sid, t0, t1, mid, room, frame, sgn, follow, sounds
        self.seen = seen or (lambda t: None); self.now, self.moves, self.free, self._first = (1.0, mid), [], {}, True

    # ---- small things all moves need
    def error(self, text): raise type(self.K).Broken(f"{self.sid}: {text}")
    def when(self, t):
        t = self.K.t(t)
        if not self.t0 - .6 <= t <= self.t1 + .01: self.error(f"{t:.2f} s is outside the page ({self.t0:.2f} to {self.t1:.2f})")
        return t
    def busy(self, key, t, d, what):
        """one thing is moved by one move at a time: the next one starts from where the last one ended"""
        if t < self.free.get(key, -9) - .012: self.error(f"{what} at {t:.2f} s, but the move before it ends at {self.free[key]:.2f}")
        self.free[key] = t + d; self.moves.append((t, t + d, what)); self.seen(t)
    def noise(self, fam, t, why, db=-3):
        if fam and self.sounds: self.K.sfx(fam, t, why, db=db)

    # ---- the view
    def _at(self, z, p): return {"x": r2(self.mid[0] - p[0] * z), "y": r2(self.mid[1] - p[1] * z), "scale": round(z, 4)}
    def _place(self, z, p):
        """(selector, what it gets) for the page and for all that goes with it (the light far behind, a floor)"""
        v = self._at(z, p); return [(f"#{self.sid}cam", v, {"svgOrigin": "0 0"})] + [(sel, fn(v), org) for sel, fn, org in self.follow]
    def _aim(self, what, z, at): return (z or 1.0, what) if isinstance(what, tuple) else (1.0, self.mid) if what is None else self.error("give a point of the drawing: look(t, (x, y), 1.3)")
    def _start(self):
        if not self._first: return
        self._first = False
        for sel, v, org in self._place(*self.now): self.K.base.append(f'gsap.set("{sel}", {json.dumps(org)});'); self.K.st(sel, v, 0)
    def open(self, what=None, z=None, at=(0, 0)):
        """the view the page opens on (without it: the whole page)"""
        if not self._first: self.error("open() comes before the first look()")
        self.now = self._aim(what, z, at); self._start()
    def look(self, t, what=None, z=None, d=None, at=(0, 0)):
        """the view goes to a part, to several (["a", "b"]) or to a point (x, y), at the size z; without z: as large as it fits. Nothing = the whole page as it was laid out. at = a place inside that part, from its middle.
        The slide and the zoom are one movement. d: without it, as long as the way needs (1 to 1.9 s)"""
        self._start(); t = self.when(t); z1, p1 = self._aim(what, z, at); z1 = max(FAR, min(CLOSE, z1)); z0, p0 = self.now
        way = math.dist((p0[0] * z1, p0[1] * z1), (p1[0] * z1, p1[1] * z1)); d = d or max(1.0, min(1.9, .9 + .9 * abs(math.log(z1 / z0)) + way / 4000)); e = {"duration": r2(d), "ease": "sine.inOut"}
        if t + d > self.t1 + .02: self.error(f"the view is still moving when the page goes: look at {t:.2f} s needs {d:.2f} s")
        self.busy("view", t, d, "the view")
        for (sel, a, _), (_, b, _) in zip(self._place(z0, p0), self._place(z1, p1)): self.K.tween(sel, a, {**b, **e}, t)
        self.now = (z1, p1); return t + d

    small = ("sharp", "shows", "goes", "drawn")                # one word turns sharp, a line is drawn: new, but the page stands still
    def rest(self):
        """the share of the page's time in which it stands still: the view and the parts"""
        end, still = self.t0, 0.0
        for a, b, w in sorted(self.moves):
            if w.split()[-1] in self.small: continue
            still += max(0, min(a, self.t1) - end); end = max(end, min(b, self.t1))
        return (still + max(0, self.t1 - end)) / (self.t1 - self.t0)
    def report(self):
        n = sum(w == "the view" for *_, w in self.moves); r = self.rest(); out = [f"  storyboard {self.sid}: {self.t1 - self.t0:.1f} s, {n} moves of the view, at rest {100 * r:.0f} % of the time"]
        if r < REST - .005: out.append(f"  MOVES TOO MUCH: {self.sid} stands still for {100 * r:.0f} % of its time, half is right: leave a move out, or let two happen together")
        return out


class Board(View):
    """a storyboard: named parts on one page"""
    def __init__(self, reel, sid, t0, t1, parts, rise=(90, .42, .1), low=720, over=(), **k):
        """rise = how a new part comes: from how far below, in how long, seen after. low = the lower edge of the window: what waits below it is out of sight. over = parts that may lie on others"""
        super().__init__(reel, sid, t0, t1, **k); self.RISE, self.low, self.over = rise, low, set(over); self.parts = {n: (v if isinstance(v, tuple) else (v, 0, 0)) for n, v in parts.items()}
        bad = [n for n in self.parts if not re.fullmatch(r"[a-z]\w*", n)]
        if bad: self.error(f"these names cannot be used for a part: {bad}")
        self._bits = {b for d, *_ in self.parts.values() for b in re.findall(r'id="@([^"]+)"', d)}
        self.pos, self.on, self.light_, self._hid, self._born, self._still = {}, set(), {}, {}, {}, []

    def svg(self):
        """each part in three layers, so that no move fights with another: where it stands and how large, its light and focus, and how it comes up"""
        own = lambda s: s.replace('id="@', f'id="{self.sid}__'); return "".join(f'<g id="{self.sid}__{n}"><g id="{self.sid}__{n}_l"><g id="{self.sid}__{n}_r">{own(s)}</g></g></g>' for n, (s, *_) in self.parts.items())
    def id(self, n):
        if n[0] == "#": return n
        if n not in self.parts and n not in self._bits: self.error(f"nothing is called {n!r}. Parts: {', '.join(self.parts)}. Bits: {', '.join(sorted(self._bits)) or 'none'}")
        return f"#{self.sid}__{n}"
    def _l(self, n): return self.id(n) + "_l" if n in self.parts else self.id(n)
    def _r(self, n): return self.id(n) + "_r" if n in self.parts else self.id(n)
    def _known(self, n):
        if n not in self.parts: self.error(f"no part {n!r}. There are: {', '.join(self.parts)}")
        if n not in self.pos: self.put(n, *self.mid)

    # ---- where a part stands
    def put(self, n, x, y, z=1):
        """where a part stands before it is moved for the first time; what is never put anywhere and never comes up later stands in the middle"""
        if n not in self.parts: self.error(f"no part {n!r}. There are: {', '.join(self.parts)}")
        if n in self.pos: self.error(f"{n} is already placed: move it with to()")
        self.pos[n] = (x, y, z); s = self.id(n); self.K.base.append(f'gsap.set("{s}", {{"svgOrigin": "0 0"}});'); self.K.st(s, {"x": r2(x), "y": r2(y), "scale": round(z, 4)}, 0)

    def to(self, n, t, x=None, y=None, z=None, d=None, ease=None):
        """a part goes from where it is to somewhere else, and changes its size on the way"""
        self._known(n); t = self.when(t); a = self.pos[n]; b = tuple(p if q is None else q for p, q in zip(a, (x, y, z)))
        if b == a: return t
        way = max(math.dist(a[:2], b[:2]), 260 * abs(math.log(b[2] / a[2]))); d = d or max(.45, min(1.1, .4 + way / 850)); e = ease or ("power3.inOut" if d > .9 else "power2.inOut"); q = {k: (r2(u), r2(v) if k != "scale" else round(v, 4)) for k, u, v in zip(("x", "y", "scale"), a, b) if u != v}
        self.busy(n, t, d, f"{n} moves"); self.K.tween(self.id(n), {k: v[0] for k, v in q.items()}, {**{k: v[1] for k, v in q.items()}, "duration": r2(d), "ease": e}, t); self.pos[n] = b; return t + d

    def rise(self, n, t, y=None, d=None, sound="pop"):
        """a new part comes up from just below, sharp at once, and brakes. Also for a bit of a part"""
        if n in self.parts: self._known(n)
        t = self.when(t); Y, D, o = self.RISE; y, d = Y if y is None else y, d or D; s = self._r(n)
        if n in self._born: self.error(f"{n} comes up twice: hide it with gone() and bring it back with back()")
        self.busy(n + " up", t, d, f"{n} comes up"); self._born[n] = t
        self.K.ft(s, {"opacity": 0}, {"opacity": 1, "duration": o, "ease": "none"}, t); self.K.tween(s, {"y": y}, {"y": 0, "duration": d, "ease": "power3.out"}, t); self.noise(sound, t, f"{n} comes up"); return t + d

    def row(self, t, *names, y=None, gap=36, z=None, d=.55, wait=.32, sound="paper"):
        """these parts stand side by side, in reading order, as large as they fit. The ones that are there make room first, the new ones come up when the way is free"""
        t = self.when(t); w = [self.parts[n][1] for n in names]; h = [self.parts[n][2] for n in names]
        if not all(w): self.error(f"row needs the width and height of {names}")
        z = z or min(1.24 if len(names) == 1 else 1.06, (self.size[0] - gap * (len(names) - 1)) / sum(w), self.size[1] / max(h)); y = self.mid[1] if y is None else y; x = self.mid[0] - self.sgn * (sum(w) * z + gap * (len(names) - 1)) / 2; there = [n for n in names if n in self.pos and self._seen(n, t)]; end = t
        for n, q in zip(names, w):
            c = x + self.sgn * q * z / 2; x += self.sgn * (q * z + gap)
            if n in there: end = max(end, self.to(n, t, c, y, z, d))
            else: self.put(n, c, y, z); end = max(end, self.rise(n, t + (wait if there else 0), sound=sound))
        return end

    def room(self, t, *small, new=None, z=.4, gap=62, d=1.1, sound="whoosh-soft"):
        """make room: the parts `small` shrink and rise to a row at the top; the part `new` comes up from below in the same movement (or moves over, when it is already there)"""
        if not all(self.parts[n][1] for n in small + ((new,) if new else ())): self.error("room needs the width and height of every part: (drawing, width, height)")
        t = self.when(t); w = [self.parts[n][1] for n in small]; h = max(self.parts[n][2] for n in small) * z; H2, W2 = (self.parts[new][2], self.parts[new][1]) if new else (0, 0); room = self.size[1] + 70; z2 = min(1.0, (room - h - gap) / H2, (self.size[0] + 60) / W2) if new else 1
        top = self.mid[1] + 8 - (h + (gap + H2 * z2 if new else 0)) / 2; g = min(47, (self.size[0] - sum(w) * z) / max(1, len(small))); x = self.mid[0] - self.sgn * (sum(w) * z + g * (len(small) - 1)) / 2
        for n, q in zip(small, w): self.to(n, t, x + self.sgn * q * z / 2, top + h / 2, z, d, "power3.inOut"); x += self.sgn * (q * z + g)
        if new:
            there = new in self.pos
            if not there: self.put(new, self.mid[0], self.low + H2 * z2 / 2 + 60, z2); self._born[new] = t
            self.to(new, t, self.mid[0], top + h + gap + H2 * z2 / 2, z2, d, "power3.inOut")
        self.noise(sound, t + .2, "the page makes room"); return t + d

    # ---- light and focus
    def hide(self, *names, blur=13, light=.55):
        """there from the start, but out of focus: one sees that something is written, and waits for it"""
        for n in names: self._hid[n] = (blur, light); self.K.st(self._l(n), {"filter": f"blur({blur}px)", "opacity": light}, 0)
    def reveal(self, n, t, d=.26, sound="tick"):
        """it turns sharp, on its word"""
        if n not in self._hid: self.error(f"{n} was not hidden: hide({n!r}) first")
        t = self.when(t); (b, l), s = self._hid.pop(n), self._l(n); self.busy(n + " light", t, d, f"{n} turns sharp"); self.K.tween(s, {"filter": f"blur({b}px)", "opacity": l}, {"filter": "blur(0px)", "opacity": 1, "duration": d, "ease": "power2.out"}, t); self.K.st(s, {"filter": "none"}, t + d + .01); self.noise(sound, t, f"{n} is named", -4); return t + d
    def _light(self, t, names, o, blur, d, ease):
        t = self.when(t)
        for n in names:
            a = self.light_.get(n, (1, 0)); s = self._l(n); b = (o, blur); self.light_[n] = b
            if a == b: continue
            self.busy(n + " light", t, d, f"{n} changes its light"); f = {"filter": f"blur({a[1]}px)"} if a[1] or blur else {}; g = {"filter": f"blur({blur}px)"} if f else {}
            self.K.tween(s, {"opacity": a[0], **f}, {"opacity": o, **g, "duration": d, "ease": ease}, t)
            if a[1] and not blur: self.K.st(s, {"filter": "none"}, t + d + .01)
        return t + d
    def dim(self, t, *names, to=.4, d=.6): """not now: it steps back while the eye is somewhere else"""; return self._light(t, names, to, 0, d, "sine.inOut")
    def light(self, t, *names, d=.5): """full light again"""; return self._light(t, names, 1, 0, d, "sine.inOut")
    def gone(self, t, *names, d=.4): """its work is done: out of focus and away"""; return self._light(t, names, 0, 12, d, "power1.in")
    def back(self, t, *names, d=.5): """what was hidden is shown again"""; return self._light(t, names, 1, 0, d, "power1.out")
    def show(self, n, t, d=.2, sound=None):
        """a bit appears where it stands: the coloured version of something grey, on its word; it stays"""
        t = self.when(t); self.busy(n + " light", t, d, f"{n} shows"); self.K.ft(self._l(n), {"opacity": 0}, {"opacity": 1, "duration": d, "ease": "none"}, t); self.noise(sound, t, f"{n} shows", -4); return t + d
    def off(self, n, t, d=.3):
        t = self.when(t); self.busy(n + " light", t, d, f"{n} goes"); self.K.tween(self._l(n), {"opacity": 1}, {"opacity": 0, "duration": d, "ease": "none"}, t); return t + d
    def trace(self, n, t, d=.45, sound="marker"):
        """a line drawn with trace_() draws itself"""
        t = self.when(t); self.busy(n + " line", t, d, f"{n} is drawn"); self.K.ft(self.id(n), {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": d, "ease": "power2.inOut"}, t); self.noise(sound, t, f"{n} is drawn", -4); return t + d

    # ---- the view knows the parts
    def _seen(self, n, t): return n in self.pos and self._born.get(n, -1) <= t + .001 and self.light_.get(n, (1, 0))[0] > .05
    def box(self, names):
        """the space some parts take on the page, where they stand now"""
        b = [(x - w * z / 2, y - h * z / 2, x + w * z / 2, y + h * z / 2) for n in names for (x, y, z), (_, w, h) in [(self.pos[n], self.parts[n])]]; return min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    def _aim(self, what, z, at):
        if what is None: return 1.0, self.mid
        if isinstance(what, tuple): return z or 1.0, what
        names = [what] if isinstance(what, str) else list(what); [self._known(n) for n in names]; a, b, c, e = self.box(names); k = self.pos[names[0]][2] if len(names) == 1 else 1
        if not c - a: self.error(f"look needs the width and height of {names}")
        return z or min(1.35, self.frame[0] / (c - a), self.frame[1] / (e - b)), ((a + c) / 2 + at[0] * k, (b + e) / 2 + at[1] * k)
    def everything(self, t, d=None):
        """back out until every part that is lit is in the picture"""
        t = self.when(t); return self.look(t, [n for n in self.parts if self.parts[n][1] and self._seen(n, t)], d=d)
    def look(self, t, what=None, z=None, d=None, at=(0, 0)):
        end = super().look(t, what, z, d, at); self._still.append((end, dict(self.pos), {n: self.light_.get(n, (1, 0))[0] for n in self.parts if self._seen(n, end)}, self.now, what)); return end
    def report(self):
        out = super().report(); end = self.t1; lit = {n: self.light_.get(n, (1, 0))[0] for n in self.parts if self._seen(n, end)}; seen = set()
        for t, pos, on, (z, p), what in self._still + [(end, dict(self.pos), lit, self.now, None)]:
            b = {n: (x - w * k / 2, y - h * k / 2, x + w * k / 2, y + h * k / 2) for n, (x, y, k) in pos.items() for _, w, h in [self.parts[n]] if w and n in on and n not in self.over}; ns = sorted(b)
            for i, n in enumerate(ns):
                for m in ns[i + 1:]:
                    u, v = b[n], b[m]; ox, oy = min(u[2], v[2]) - max(u[0], v[0]), min(u[3], v[3]) - max(u[1], v[1])
                    if ox > 4 and oy > 4 and (n, m) not in seen: seen.add((n, m)); out.append(f"  ONE ON THE OTHER: {n} and {m} of {self.sid} overlap by {ox:.0f} x {oy:.0f} px at {t:.1f} s (over=(...) if it is meant so)")
        late = [(a + d, w) for a, d, w in ((x, y - x, w) for x, y, w in self.moves) if w not in ("the view", "goes out") and a + d > self.t1 - .35 and self.t1 < self.K.T - .05]
        if late: out.append(f"  TOO LATE: on {self.sid}, {late[-1][1]} until {late[-1][0]:.2f} s and the page goes at {self.t1:.2f}: earlier, or a longer page")
        return out


def trace_(name, d, color, w=6): return f'<path id="@{name}" d="{d}" pathLength="1" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1;stroke-dashoffset:1"/>'


class Stories:
    """what a style's builder gets: story() and camera() are its own, push() and the checks are the same for all. slab(sid) = the element that is thrown out and comes in"""
    Broken = RuntimeError
    def slab(self, sid): return f"#{sid}w"
    def _board(self, B): self.__dict__.setdefault("boards", {})[B.sid] = B; return B
    def push(self, old, new, t=None, far=560, out=.17, into=.46, sound="whoosh-soft"):
        """from one storyboard to the next: the old page is thrown out sideways, out of focus in that direction only, the new one is already coming in and brakes. It goes on in the reading direction: in Arabic the new page comes from the left.
        Only between two storyboards; t = the start of the new one. Any other page is changed as the style always does it"""
        B = self.boards[new]; t = B.t0 if t is None else self.t(t); q = -B.sgn
        if getattr(self, "fx", None): self.fx.own(old, new)          # the way in and out of these two is made here
        self.add_html("".join(f'<svg width="0" height="0" style="position:absolute"><filter id="mb-{i}" x="-20%" y="-5%" width="140%" height="110%"><feGaussianBlur id="mbg-{i}" stdDeviation="0 0"/></filter></svg>' for i in (old, new)))
        for i, a, d, e, x0, x1, b0, b1, k in ((old, t - out, out, "power2.in", 0, far * q, 0, 34, out), (new, t, into, "power3.out", -far * q, 0, 34, 0, .24)):
            s = self.slab(i); self.st(s, {"filter": f"url(#mb-{i})"}, max(.001, a)); self.tween(s, {"x": x0}, {"x": x1, "duration": d, "ease": e}, a)
            self.tween(f"#mbg-{i}", {"attr": {"stdDeviation": f"{b0} 0"}}, {"attr": {"stdDeviation": f"{b1} 0"}, "duration": k, "ease": "power1.in" if i == old else "power2.out"}, a); self.st(s, {"filter": "none"}, a + k + .01)
        self.st(self.slab(old), {"opacity": 0}, t + .001)          # out is out: some styles let an old page fade for a moment
        B.moves.append((t, t + into, "comes in"))
        if old in self.boards: self.boards[old].moves.append((t - out, t, "goes out"))
        if sound: self.sfx(sound, t, "to the next storyboard")
    def story_notes(self):
        bs = self.__dict__.get("boards", {}); self.notes += [x for B in bs.values() for x in B.report()]; return bs
