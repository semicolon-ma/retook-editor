"""One picture hands a thing to the next, the mascot acts with the whole body, and the build says what is missing. Part of `Mascot`: `from mascot import *` brings all of it. The rules: STYLE.md, "One picture becomes the next".

    D.scene("b", D.at(3), D.at(5), hold("b-p0", phone) + me("b-d0", "stand", 246), under=OV)      # hold() = a thing that will travel; under = it stays that long under the next picture
    D.bye("a-d1", D.at(3)); D.becomes("#a-card", "#b-p0", D.at(3), CARD, PHONE)                    # the old mascot goes in that frame; the card travels and turns into the phone
A box = (middle x, middle y, width, height) on the page, 1080 x 1920."""
import json, os, re
from shapes import *  # noqa: F401,F403
from colours import ON
O, OV = 5, .6                                                                                # outline; how long an old picture stays under the new one


def hold(id, *svg):
    """a thing that travels from one picture to the next, drawn where it stands. Two layers, #id for the place and #id-z for the size: on one layer GSAP works the origin out again after a move, and misses"""
    return f'<g id="{id}"><g id="{id}-z">{"".join(svg)}</g></g>'
def blank(id): return f'<g id="{id}"><rect id="{id}-r" fill="{WHITE}" stroke="{INK}" stroke-width="{O}"/></g>'
def wiped(id, x, y, w, h, inner): return f'<clipPath id="{id}-k"><rect id="{id}-c" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/></clipPath><g clip-path="url(#{id}-k)">{inner}</g>'
def label(t, x, y, size=36, c=WHITE, id=None, pad=26, w=None):
    """a name on a small plate; c=LIME: it is what matters now"""
    W_ = w or tw(t) * size + 2 * pad; h = size * 1.72; return g(solid(rr(-W_/2, -h/2, W_, h, 16), c, O * .9, 3, -3, None, 4) + txt(t, 0, size * .355, size, "middle", 700, ON if c == LIME else INK), x, y, id=id)
def field(q, word="Guide", ask="Comment…", seen=True):
    """the comment the viewer writes, 530 x 108, its corner at 0,0: a person's picture (never the mascot's face: it is the viewer who writes). D.comment(q, ...) types and sends it. seen: once it is sent, the arrow turns into a tick and stays: a button that only gives way for a moment is not noticed"""
    return (solid(rr(0, 0, 530, 108, 54), WHITE, O, 4, -4, None, 7) + ring(56, 54, 30, 4, INK, "gy") + dot(56, 46, 9.5, SOFT) + pa("M38 71 Q40 59 56 59 Q72 59 74 71 Q56 85 38 71 Z", SOFT) + g(txt(ask, 104, 68, 40, "start", 500, "#A3AE93"), id=f"{q}-ph")
            + wiped(f"{q}-type", 100, 20, max(260, tw(word) * 44 + 24), 70, txt(word, 104, 69, 44, "start", 700)) + g(ball(472, 54, 34, LIME, 4) + line("M472 70 V40 M459 52 L472 39 L485 52", 6.5, ON), id=f"{q}-send")
            + (g(ball(472, 54, 34, LIME, 4) + line("M456 55 L467 66 L488 43", 7.5, ON), id=f"{q}-sent") if seen else ""))


_FIG = re.compile(r'<g id="([\w-]+)"><g id="\1-s"><g id="\1-b"><g transform="translate\((-?[\d.]+) ')


class Acts:
    # ---- the script: when things are said
    def at(self, n):
        """the picture or phrase of spoken line n starts here: up to .3 s before its first word, so that it waits in grey. D.at(last + 1) = the end"""
        L = self.lines; return 0 if n <= 1 else self.T if n > len(L) else max(L[n-1]["a"] - .3, L[n-2]["b"] + .02)
    def word(self, n, word, k=1):
        """when the k-th `word` of spoken line n is said"""
        l = self.lines[n-1]; q = [x["s"] for x in self.words if l["a"] - .02 <= x["s"] <= l["b"] and self._norm(x["raw"]) == self._norm(word)]
        if len(q) < k: raise self.Broken(f"line {n} has no {word!r} number {k}: {l['text']}")
        return q[k-1]

    # ---- one picture hands a thing to the next
    def _map(self, sel, t, at0, at1, mid, d, ease, call):
        """at0, at1 = (x, y, scaleX, scaleY, rotation) around mid"""
        if self.fx.full and ease == "power2.inOut": ease = "whip"                       # off at once, then it brakes
        o = {"svgOrigin": f"{f(mid[0])} {f(mid[1])}"}; a, b = ({"x": round(q[0], 2), "y": round(q[1], 2)} for q in (at0, at1)); y, z = ({"scaleX": round(q[2], 4), "scaleY": round(q[3], 4), "rotation": q[4], **o} for q in (at0, at1))
        call(sel, a, {**b, "duration": d, "ease": ease}, t); call(sel + "-z", y, {**z, "duration": d, "ease": ease}, t); self._hands.append((t, sel))
    def comes(self, sel, t, old, new, d=.55, wait=.08, fade=.2, rot=0, ease="power2.inOut", now=None):
        """a hold() drawn in the box `new` starts in the box `old`, where the last picture had something. now = there at once, from that moment, for a thing the old picture already shows"""
        self._map(sel, t, (old[0] - new[0], old[1] - new[1], old[2] / new[2], old[3] / new[3], rot), (0, 0, 1, 1, 0), new, d, ease, self.ft); self.st(sel, {"opacity": 0}, 0)
        if now: self.st(sel, {"opacity": 1}, now)
        else: self.ft(sel, {"opacity": 0}, {"opacity": 1, "duration": fade, "ease": "none"}, t + wait)
    def goes(self, sel, t, old, new, d=.55, wait=.2, fade=.2, rot=0, ease="power2.inOut"):
        """a hold() of the last picture, drawn in the box `old`, ends in the box `new` and fades on the way"""
        self._map(sel, t, (0, 0, 1, 1, 0), (new[0] - old[0], new[1] - old[1], new[2] / old[2], new[3] / old[3], rot), old, d, ease, self.tween); self.tween(sel, {"opacity": 1}, {"opacity": 0, "duration": fade, "ease": "none"}, t + wait)
    def becomes(self, old_sel, new_sel, t, old, new, d=.55, out=(.3, .12), into=(.12, .2)):
        """the old thing travels and turns into the new one: both go the same way, one fades over the other. The two should be alike in shape: a card and a phone, a clock and a lens. out, into = (after, how long)"""
        self.goes(old_sel, t, old, new, d, *out); self.comes(new_sel, t, old, new, d, *into)
    def turns(self, id, t, old, new, r0, r1, out, d=.5):
        """two things of another shape: a white sheet, blank(id), covers the old one (`out` goes under it), takes the shape of the new one, and the new one is faded in on it from t + .44. r0, r1 = the corners.
        Never leave the sheet empty: let one to three signs of the new picture stand on it from the start"""
        q = lambda b, r: {"attr": {"x": round(b[0] - b[2] / 2, 1), "y": round(b[1] - b[3] / 2, 1), "width": b[2], "height": b[3], "rx": r}}
        self.ft(f"#{id}-r", q(old, r0), {**q(new, r1), "duration": d, "ease": "power2.inOut"}, t + .06); self.st(f"#{id}", {"opacity": 0}, 0); self.tween(f"#{id}", {"opacity": 0}, {"opacity": 1, "duration": .12, "ease": "none"}, t)
        self.st(out, {"opacity": 0}, t + .13); self.st(f"#{id}", {"opacity": 0}, t + d + .16); self._hands.append((t, id))
    def pull_back(self, sel, t, old, new, z, d=.75):
        """the view goes back: hold(sel) starts z times as large, with its point `new` lying on the point `old` of the last picture, and shrinks to its drawn size. What was the whole picture is one small part of the new one"""
        self._map(sel, t, (old[0] - new[0], old[1] - new[1], z, z, 0), (0, 0, 1, 1, 0), new, d, "power2.inOut", self.ft)
    def _shadows(self, id):
        """the shadow on the floor belongs to the first pose of a picture"""
        svg = next(s for _, _, _, s in self.pics if f'id="{id}-b"' in s); return ["#" + q for q in [m[1] for m in _FIG.finditer(svg)] if f'id="{q}-w"' in svg]
    def bye(self, id, t):
        """the old mascot goes, with the shadow, in the frame where the new one starts from the same place"""
        self.st(f"#{id}", {"opacity": 0}, t); [self.st(q + "-w", {"opacity": 0}, t) for q in self._shadows(id)]

    # ---- the mascot acts with the whole body. A short arm that points up ends at the chin and looks like thinking: walk there, bump, push
    def walk(self, id, t, a, b, d=.4, ease="power2.inOut"): [self.tween(q, {"x": a}, {"x": b, "duration": d, "ease": ease}, t) for q in [f"#{id}"] + [q + "-w" for q in self._shadows(id)]]
    def bump(self, id, t, h=58):
        """a jump, its top on t: the head reaches what stands above, and that changes in the same moment"""
        if self.fx.full: h *= 1.35; self.to(f"#{id}-b", t + .2, {"scaleX": 1.06, "scaleY": .9}, {"scaleX": 1, "scaleY": 1}, .24, "softLand", "50% 100%")
        self.to(f"#{id}-s", t - .17, {"y": 0}, {"y": -h}, .17, "sine.out"); self.to(f"#{id}-s", t, {"y": -h}, {"y": 0}, .2, "sine.in")
        for s_, a_ in (("l", 62), ("r", -62)): self.arm(id, s_, t - .17, 0, a_, .17, "power2.out"); self.arm(id, s_, t, a_, 0, .24, "power2.inOut")
    def flip(self, sel, t, show, o="0 0"):
        """a flat thing turns round: thin, its other side, wide again. show = {"#its-back": 1}; o = the middle of its foot, in its own units"""
        self.tween(sel, {"scaleX": 1, "svgOrigin": o}, {"scaleX": .05, "duration": .15, "ease": "power1.in"}, t); self.tween(sel, {"scaleX": .05, "svgOrigin": o}, {"scaleX": 1, "duration": .19, "ease": "power2.out"}, t + .15)
        for q, v in show.items(): self.st(q, {"opacity": v}, t + .15)
    def comment(self, q, typed, sent, d=.22):
        """what the viewer does, on the words: the comment is typed, then sent"""
        self.off(f"#{q}-ph", typed - .14, .08); self.wipe(f"{q}-type", typed - .08, d, "none"); self.to(f"#{q}-send", sent, {"scale": 1}, {"scale": .8}, .09, "power2.out", "50% 50%"); self.to(f"#{q}-send", sent + .09, {"scale": .8}, {"scale": 1}, .14, "power2.out", "50% 50%")
        if any(f'id="{q}-sent"' in h for h in self.html): self.st(f"#{q}-sent", {"opacity": 0}, 0); self.st(f"#{q}-sent", {"opacity": 1}, sent + .09); self.st(f"#{q}-send", {"opacity": 0}, sent + .3); self.tween(f"#{q}-sent", {"scale": .8, "transformOrigin": "50% 50%"}, {"scale": 1, "duration": .22, "ease": "power2.out"}, sent + .09)

    # ---- every movement is written down, so that the build can say what is missing
    def _note(self, sel, t, d, a, b):
        if not self._quiet: self._did.append((sel, round(t, 3), d, a, b))
    def ft(self, sel, frm, to, at): self._note(sel, at, to.get("duration", 0), frm, to); super().ft(sel, frm, to, at)
    def tween(self, sel, frm, to, at): self._note(sel, at, to.get("duration", 0), frm, to); super().tween(sel, frm, to, at)
    def st(self, sel, props, at): self._note(sel, at, 0, None, props); super().st(sel, props, at)
    def live(self, *a, **k): self._quiet = True; super().live(*a, **k); self._quiet = False                   # breathing and nodding answer no word
    def push(self, old, new, t=None, **k): super().push(old, new, t, **k); self._hands.append((self.boards[new].t0 if t is None else self.t(t), new))
    def scene(self, id, t0, t1, svg, under=0):
        """under: how long the picture stays below the next one while its things travel; end it yourself with bye, off, goes"""
        self.pics.append((id, t0, t1, svg)); self._until[id] = min(t1 + under, self.T); super().scene(id, t0, min(t1 + under, self.T), svg)
    def stills(self):
        """for ./look: every picture at its end and before each new phrase in it, and each handover in the middle, three moments side by side"""
        starts = sorted({round(t, 3) for t, _ in self._phrases})
        for n, (id, a, b, _) in enumerate(self.pics):
            if n: self.beat(f"{id}0", "handover", a, a + .7, f"{self.pics[n-1][0]} becomes {id}", [a + .12, a + .3, a + .5])
            for k, t in enumerate([t for t in starts if a + .5 < t < b - .5]): self.still(f"{id}{k + 1}", t - .12, f"{id}, before the next phrase")
            self.still(id, min(b, self.T - .1) - .1, f"end of {id}")

    # ---- what a viewer would miss
    def _inside(self, id):
        """the drawing of a group, from its opening to its closing tag"""
        for h in self.html:
            i = h.find(f'<g id="{id}"')
            if i < 0: continue
            n = 0
            for m in re.finditer(r"<g[ >]|</g>", h[i:]):
                n += -1 if m[0] == "</g>" else 1
                if n == 0: return h[i:i + m.end()]
        return ""
    def missing(self):
        """mistakes a first version makes, one line each. A note, not a stop: a person who looks may keep one on purpose"""
        out, P = [], self.pics; figs = {m[1]: float(m[2]) for _, _, _, s in P for m in _FIG.finditer(s)}; mine = lambda sel: any(sel[1:] == q or sel.startswith(f"#{q}-") for q in figs)
        did = [x for x in self._did if not re.match(r"#(w|mk|pg)\d", x[0])]; things = [x for x in did if not mine(x[0])]
        for (o, *_), (n, t, *_) in zip(P, P[1:]):
            if not any(t - .15 <= h <= t + .4 for h, _ in self._hands): out.append(f"NO HANDOVER {o} -> {n} at {t:.2f} s: nothing of the old picture becomes part of the new one (D.becomes, comes, goes, turns, pull_back)")
        goes_only = lambda a, b: a is not None and set(b) - {"duration", "ease", "opacity", "transformOrigin"} == set() and b.get("opacity") == 0
        for a, b, w, end in self._marks:
            if not any((a - .35 <= t <= min(b + .3, end - .02) or t <= a and t + d >= b) and not goes_only(x, y) and not (x is None and y.get("opacity") == 0) for _, t, d, x, y in things): out.append(f"NOTHING ANSWERS [{w}] at {a:.2f} s: a marked word changes something in the picture, on that word")
        for id, t0, t1, svg in P:                                                               # what is written must stay long enough to be read
            for sel, t, d, x, y in did:
                q = sel[1:]
                if t0 <= t < t1 and x and x.get("opacity") == 0 and y.get("opacity") == 1 and f'id="{q}"' in svg and not mine(sel):
                    words = [w for w in re.findall(r"<text[^>]*>([^<]+)</text>", self._inside(q)) if len(w) > 2]
                    end = min([t1 if t1 < self.T - .05 else self.T] + [u for s_, u, _, x2, y2 in did if s_ == sel and u > t + .05 and y2.get("opacity") == 0]); need = .45 + .2 * max(0, len(" ".join(words).split()) - 2)
                    later = [h for h, s_ in self._hands if end == t1 and -.4 < h - t1 < 2 and words and words[0] in self._inside(s_.lstrip("#"))]; taken = bool(later); end = max([end] + later)      # the next picture still shows it until it travels on
                    if words and end - t - d / 2 < (.4 if taken else min(need, 1.5)): out.append(f"TOO SHORT TO READ {words[0]!r} (#{q}): there for {end - t - d / 2:.1f} s at {t:.2f} s, bring it earlier")
        for id, t0, t1, svg in P:                                                               # what a marked word is about must be large at that moment (one page that stays: a part at half size is small)
            for sel, t, d, x, y in did:
                m = re.match(rf"#({id}__\w+?)(?:_l)?$", sel)
                if not (m and x and x.get("opacity") == 0 and any(a - .3 <= t <= b + .3 for a, b, *_ in self._marks)): continue
                for part in re.findall(rf'<g id="({id}__\w+?)"><g id="\1_l">', svg):
                    if f'id="{m[1]}"' not in self._inside(part): continue
                    size = [y2["scale"] for s_, u, _, _, y2 in did if s_ == "#" + part and "scale" in y2 and u <= t + .02]; view = [y2["scale"] for s_, u, _, _, y2 in did if s_ == f"#{id}cam" and "scale" in y2 and u <= t + .02]
                    k = (size or [1])[-1] * (view or [1])[-1]
                    if k < .7 and not any(q.startswith(f"SMALL WHEN NAMED: {part.split('__')[1]} ") for q in out): out.append(f"SMALL WHEN NAMED: {part.split('__')[1]} stands at {k:.0%} of its size at {t:.2f} s, when a marked word is said: bring it large first")
        for id, t0, t1, svg in P:                                                               # a phone shows the page at about a third of its size: under 32 px nobody reads a word
            size, small = [1.0], {}
            for m in re.finditer(r"<(/?)(g|svg|text|clipPath|mask|defs)\b([^>]*)>(?:([^<]*)</text>)?", svg):
                if m[1]: size = size[:-1] or [1.0]; continue
                if m[3].endswith("/"): continue
                k = re.search(r"scale\((-?[\d.]+)", m[3]); z = size[-1] * (abs(float(k[1])) if k else 1)
                if m[2] != "text": size.append(z); continue
                px = float(re.search(r'font-size="([\d.]+)"', m[3])[1]) * z
                if px < 31.5 and len(re.sub(r"[^\w]", "", m[4] or "")) > 2: small[m[4]] = px
            if small: out.append(f"TOO SMALL TO READ in {id}: " + ", ".join(f"{t!r} {px:.0f} px" for t, px in list(small.items())[:5]) + ": 32 px at least, or leave it out")
        here, last = None, None
        for n, (id, t0, t1, svg) in enumerate(P):                                              # one mascot, in one place
            mine_ = [m[1] for m in _FIG.finditer(svg)]
            if not mine_: continue
            state = lambda q, t: ([v for u, _, v in sorted((u, i, y["opacity"]) for i, (s_, u, _, _, y) in enumerate(self._did) if s_ == "#" + q and "opacity" in y and u <= t + .02)] or [1])[-1]
            if last:
                keep = [q for q in last[1] if state(q, t0) != 0]
                if last[2] > t0 + .05 and keep: out.append(f"TWO {self.who}S at {t0:.2f} s: {keep[0]} is still there while {mine_[0]} starts (D.bye)")
                x1 = figs[mine_[0]]; moved = [(x["x"], u) for s_, u, _, x, _ in self._did if s_ == "#" + mine_[0] and x and "x" in x and abs(u - t0) < .06]
                if abs(x1 - here) > 30 and not moved: out.append(f"{self.who} JUMPS at {t0:.2f} s from x {here:.0f} to {x1:.0f}: D.travel, or stay in one place")
                if abs(x1 - here) > 400: out.append(f"{self.who} CROSSES THE PAGE at {t0:.2f} s, from x {here:.0f} to {x1:.0f}, through what the viewer looks at: build the picture around the place the mascot has")
            on = [q for q in mine_ if state(q, t1 - .05) != 0] or mine_; walks = [y["x"] for s_, u, _, _, y in self._did if s_ == "#" + on[-1] and "x" in y and u < t1]
            here = figs[on[-1]] + (walks[-1] if walks else 0); last = (id, mine_, self._until.get(id, t1))
        seen = {}
        for sel, t, d, x, y in did:                                                             # GSAP sets the start of a selector only the first time: opacity 0 in a later call shows the thing too early
            if t < .001 or (x is not None and sel not in seen): seen.setdefault(sel, set()).update((x if x is not None else y) or {})
            elif x and x.get("opacity") == 0 and "opacity" not in seen.get(sel, {"opacity"}): out.append(f'SHOWS TOO EARLY {sel}: it is there before {t:.2f} s; D.st("{sel}", {{"opacity": 0}}, 0)')
        return list(dict.fromkeys(out))
    def write_judge(self):
        """what judge.py needs to know about the video"""
        json.dump({"T": self.T, "pictures": [[i, round(a, 3), round(b, 3)] for i, a, b, _ in self.pics], "marks": [[round(a, 3), round(b, 3), w, round(e, 3)] for a, b, w, e in self._marks], "said": [[l["a"], l["b"], l["text"]] for l in self.lines], "phrases": [round(t, 3) for t, _ in self._phrases]}, open(os.path.join(self.P, "build", "pictures.json"), "w"), ensure_ascii=False, indent=0)
