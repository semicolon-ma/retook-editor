"""Red Stage Podcast: the normal look. premium.py does the editing (face, captions, camera, sound);
the pages are drawn by the style Red Stage itself (../red-stage/): near-black with fine dots, white, greys, red for the one thing to look at, green only for what is right.

    from vectors import *
    K = Vector("ep12-clip", lang="en", music=...)                 # one theme per video: theme="dark" (default) or "light"
    K.red("rows", 8.2, 12.4, [("Short", 8.4), ("Clear", 9.1)])    # a scene of Red Stage, same arguments as in ../red-stage/STYLE.md, without the id
    K.red("pic", 8.2, 12.4, "open-lock", times=[8.9, 9.6])        # one of its 36 ready pictures
    K.red("move", 12.6, 16.2, "startup-iceberg", times=[13.4, 14.2])   # one of its 54 moving graphics
    B = K.story(13.8, 21.8, {"a": (svg, 312, 460), ...})          # one page that stays: parts are added, make room, hide and come back while the view moves (../red-stage/STYLE.md, "One page that stays")
    K.stairs(...) K.roots(...) K.paper(...) K.heroes(...) K.bulb(...) K.lasts(...)      # drawings made for podcast lines; K.vec(t0, t1, draw, "label") for a new one"""
import os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.environ.get("STUDIO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."), "styles", "red-stage")]
from premium import *            # noqa: F401,F403
import redstage as BL
import drawings as DW
import pictures as PC
from drawings import C, E, G as GR, L, P as PA, R, iso, ok as tick, pen, rot

RED, RED2, GREEN, LIT = BL.RED, BL.RED2, BL.GREEN, "#FF3038"
RED_LOOK = {"bright": "#FF5A5F", "main": RED, "dark": RED2, "white": "#FFFFFF", "black": "#060606"}
burst = BL.burst                                          # the mark that some scenes put in their middle: K.red("orbit", t0, t1, burst(170), [...])
CX, CY, UP = BL.CX, BL.CY, 96                             # a clip has no title over its pages, so the drawings stand 96 px higher than in a Red Stage video: middle 540, 736


class _Stage(BL.RedStage):
    """Red Stage's drawing tools and scenes, working on a page of the clip. What is not a drawing (times, voice, fonts, page, sounds) is asked from the clip"""
    def __init__(self, clip, theme):
        self.h, self.theme, self._orgs, self._defs, self._map, self._hold, self._now, self._pgs, self._land = clip, theme, {}, set(), [], [], True, [], []
        ar = clip.ar; self.sgn = -1 if ar else 1; self.al, self.op = ("right", "left") if ar else ("left", "right"); self.org = "100% 50%" if ar else "0% 50%"
        self.F, self.FA, self.WM, self.WA = clip.F, "Aref Ruqaa" if ar else "Playfair Display", 700 if ar else 800, 700 if ar else 500
        self.ink, self.ink2, self.chip = ("#FFFFFF", "#111114", "rgba(255,255,255,.13)") if theme == "dark" else ("#0B0B0B", "#FFFFFF", "rgba(0,0,0,.08)"); DW.FONT.update(main=self.F, accent=self.FA, wm=self.WM, wa=self.WA)
        if clip.fx.full: self.HOW, self.NEAR = BL.MO.HOW, BL.MO.NEAR

    def __getattr__(self, n):
        if n == "h": raise AttributeError(n)
        return getattr(self.h, n)

    # the clip keeps the time line, the sounds and the pages
    def ft(self, sel, frm, to, at): self.h.ft(sel, *self._origin(sel, frm, self._soft(to)), at)
    def tween(self, sel, frm, to, at): self.h.tween(sel, *self._origin(sel, frm, self._soft(to)), at)
    def st(self, sel, props, at): self.h.st(sel, *self._origin(sel, props), at)
    def sfx(self, family, at, why="", db=0.0, maxlen=None, gap=.3): self.h.sfx(self.ALIAS.get(family, family), at, why, db=db, maxlen=maxlen)

    def scene(self, sid, t0, t1, inner, label, push=1, keys=None, origin=None, dy=0, big=None, stay=False, back=False, dark=False, via=None):
        c = self.h; self.last = c.page(t0, t1, "@@", label, self.theme, keys=keys, blobs=False, push=push, via=via)
        if c.fx.full: c.fx.pages[sid] = c.fx.pages[self.last]                         # the same page under the name its drawing uses
        self.__dict__.setdefault("_page", {})[sid] = self.last; self._pgs.append((sid, t0, t1)); inner = inner.replace("@", "&#64;")      # an @ in a text is not the clip's sign for the page
        c._fill(self.last, f'<div class="sc bot {"dk" if dark or self.theme == "dark" else "lt"}"><div class="scw" style="top:{dy - UP}px;transform:scale({big or 1});transform-origin:{CX}px {CY}px">{inner}</div></div>')


    def slab(self, sid): return f"#{self._page[sid]}w"           # what push() throws out and brings in


NOT_HERE = {"title": "the captions carry the words", "layout": "the clip cuts between face and pages by itself", "caps": "use K.caps", "broll": "use K.broll", "finish_style": "use K.finish_style"}


class Vector(Premium):
    one_theme = True

    def __init__(self, project, theme="dark", **k):
        super().__init__(project, accent=RED_LOOK, **k); self.theme, self.S, self._k = theme, _Stage(self, theme), 0; f = self.F; d = "position:absolute;inset:0;"
        self.add_css(f""".pg.dark{{background-color:#060606;background-image:radial-gradient(60% 34% at 50% 38%,rgba(255,255,255,.07),transparent 100%),radial-gradient(circle,rgba(255,255,255,.085) 1.1px,transparent 1.7px);background-size:100% 100%,18px 18px}}
.pg.light{{background-color:#E4E4E4;background-image:radial-gradient(circle,rgba(0,0,0,.055) 1.6px,transparent 2.2px);background-size:9px 9px}} .pg.dark .tex,.pg.light .tex{{display:none}}
.sc{{{d}font-family:"{f}";font-weight:{self.S.WM}}} .scw{{{d}}} .scw>*,.abs{{position:absolute}} .bot{{-webkit-mask-image:linear-gradient(#000 1066px,transparent 1124px);mask-image:linear-gradient(#000 1066px,transparent 1124px)}}
.dk{{color:#fff;--ink:#fff;--mut:rgba(255,255,255,.34);--ln:rgba(255,255,255,.5)}} .lt{{color:#0B0B0B;--ink:#0B0B0B;--mut:rgba(0,0,0,.26);--ln:rgba(0,0,0,.5)}}
.pn{{position:absolute;border-radius:20px}} .dk .pn{{background:linear-gradient(180deg,#2b2b2e,#151517);border:2px solid rgba(255,255,255,.2);box-shadow:0 0 70px rgba(255,255,255,.07)}} .lt .pn{{background:#fff;border:2px solid rgba(0,0,0,.09);box-shadow:0 22px 60px rgba(0,0,0,.15)}}
.tx{{direction:{self.dir};unicode-bidi:isolate;line-height:1.28;white-space:nowrap}} .dk .gl{{text-shadow:0 0 30px rgba(255,255,255,.42)}} .rb{{{BL.REDBOX};color:#fff!important;border-radius:9px;box-shadow:0 0 44px rgba(227,19,27,.5)}} .rb.an{{{BL.OKBOX};box-shadow:0 0 48px rgba(34,197,94,.5)}}
.mid{{display:flex;align-items:center;justify-content:center}} .bar{{height:13px;border-radius:7px;background:var(--mut)}}
.sd{{position:absolute;inset:0;-webkit-mask-image:linear-gradient(90deg,transparent 40px,#000 116px,#000 964px,transparent 1040px);mask-image:linear-gradient(90deg,transparent 40px,#000 116px,#000 964px,transparent 1040px)}} .bd{{position:absolute;width:1080px;height:720px;transform-origin:0 0}} .bd>*{{position:absolute}} .cut{{position:absolute;left:0;top:0;width:1080px;height:1920px;clip-path:inset(536px 96px 814px 96px round 38px)}} .cut>.bd{{position:absolute}} .plt{{left:96px;top:536px;width:888px;height:570px;border-radius:38px;background:#0a0a0c;background-image:radial-gradient(circle,rgba(255,255,255,.085) 1.1px,transparent 1.7px);background-size:18px 18px;box-shadow:0 26px 60px rgba(0,0,0,.3)}}""")

    def _id(self): self._k += 1; return f"k{self._k}"

    def red(self, name, /, *a, **k):
        """a scene of Red Stage on a page of this clip: K.red("chips", t0, t1, ...), same arguments as in ../red-stage/STYLE.md, without the id"""
        if name in NOT_HERE: raise BuildError(f"red {name}: not in a podcast clip ({NOT_HERE[name]})")
        getattr(self.S, name)(self._id(), *a, **k); return self.S.last

    # ---- one page that stays (kit/storyboard.py). The drawings use Red Stage's tools: K.S.tx, panel, paper, bit ...
    def story(self, t0, t1, parts, label="storyboard", **k):
        """a storyboard: {"name": (its drawing around 0,0, width, height)} on the board of 1080 x 720. Returns the page with its moves"""
        B = self.S.story(self._id(), self.g(t0), self.g(t1), parts, label, **k); self.__dict__.setdefault("long_", set()).add(self.S.last); return B

    def camera(self, page, **k):
        """the view over a page that red() made: V = K.camera(K.red("pages", ...)); V.look(12.4, (700, 300), 1.35); V.look(14.6)"""
        i = next((i for i, p in getattr(self.S, "_page", {}).items() if p == page), None)
        if i is None: raise BuildError("camera(): give it the page that red() returned; the drawings made for the podcast only keep a still view")
        return self.S.camera(i, **k)

    def push(self, old, new, **k):
        """from one storyboard to the next; two pages that story() or camera() gave back"""
        self.S.push(old.sid, new.sid, **k)

    def vec(self, t0, t1, draw, label, **k):
        """a drawing of your own in HTML. draw(S, i): S = Red Stage's tools, i = the id to start every element's id with; returns the HTML, middle at 540, 736.
        For one in the look of the style: S, i, t0, t1 = K.new(t0, t1); S.art(i, t0, t1, <SVG in 1080 x 720>, "label"); S.into(f"#{i}x", when)"""
        i = self._id(); s = self.page(t0, t1, "@@", label, self.theme, blobs=False, **k); self._fill(s, f'<div class="sc {"dk" if self.theme == "dark" else "lt"}"><div class="scw">{draw(self.S, i)}</div></div>'); return s

    def new(self, t0, t1): return self.S, self._id(), self.t(t0), self.t(t1)

    def finish_style(self, names=True):
        S, h = self.S, "".join(self.html); S.story_notes(); self.notes += S.too_late(S._pgs); self.fonts += [f for f in (S.FA, "JetBrains Mono") if f'"{f}"' in h and f not in self.fonts]
        if S._defs: self.add_html('<svg width="0" height="0" style="position:absolute"><defs>' + "".join(DW.DEFS[n].replace(f'id="{n}"', f'id="bl-{n}"') for n in sorted(S._defs)) + "</defs></svg>")
        super().finish_style(names)

    # ---- drawings for podcast lines, made from the parts of Red Stage's pictures. The board is 1080 x 720. Every when = seconds or a word ref
    def stairs(self, t0, t1, climb, goal=None, t_goal=None, n=5, stop=None, **k):
        """climbing towards something. climb=(when it starts, when it ends); every step turns red when it is reached. goal: the text on the dashed line at the top; stop: how many steps are reached (default: all); n: 3 to 7 steps"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); a, b = (self.t(x) for x in climb); n = max(3, min(7, n)); m = min(stop or n, n); st = (b - a) / m
        mixc = lambda cs, q: (lambda u: mix(cs[int(u)], cs[min(len(cs) - 1, int(u) + 1)], u - int(u)))(q * (len(cs) - 1)); h = ""
        for j in reversed(range(n)):
            q = j / (n - 1); x, y = 300 + 424 * q, 640 - 404 * q; red = [mixc(c, q) for c in (("#5f5f69", "#6e5b61", "#8d4a4f", "#b9474c", "#FF6A6F"), ("#3a3a41", "#4a2d31", "#66191d", "#94131a", "#E3131B"), ("#1b1b1f", "#25161a", "#360c10", "#560b0f", "#8E0A10"))]
            h += iso(x, y, 270, 122, 760 - y, ("#4c4c55", "#2c2c32", "#17171a")) + g(f"r{j}", iso(x, y, 270, 122, 760 - y, red if n > 1 else "r"))
        pos = lambda j: {"x": round(-422 * (1 - j / (n - 1)), 1), "y": round(244 * (1 - j / (n - 1)), 1)}; tg = self.t(t_goal) if t_goal is not None else t0 + .2; line = ""
        if goal: line = g("g", L("M40,70H1040", "#fff", 6, stroke_dasharray="4 20")) + S.label_(f"{i}l", goal, 268, 70, 64, 440)
        S.art(i, t0, t1, g("w", PC.D["stairs"][0]) + line + g("s", h) + g("u", PC.D["stairs"][2]), "stairs", "r", fade=(34, 690), keys=[a + .3, b + .1, t1 - .25], **k)
        S.into(f"#{i}s", t0, "rise", None, "panel", "the stairs"); S.into(f"#{i}w", b if m == n else t1, "fade", None, None)
        if goal: S.into(f"#{i}g", tg, "fade", None, None); S.into(f"#{i}l", tg, "pop", None, "pop", goal)
        S.st(f"#{i}u", pos(0), 0); S.into(f"#{i}u", max(t0 + .12, a - .15), "fade", None, "pop", "somebody climbs")
        for j in range(m):
            t = a + st * j; S.into(f"#{i}r{j}", t, "fade", None, "tick", "one step up", d=.12, db=-3)
            if j: S.go(f"#{i}u", t - .06, pos(j - 1), pos(j), min(.45, st * .8), "power2.inOut")
        for j in range(m, n): S.st(f"#{i}r{j}", {"opacity": 0}, 0)
        if m == n: S.sfx("success", b, "at the top", db=-3)

    def roots(self, t0, t1, deep, wide, more=None, south=None, **k):
        """a tree whose roots go down (deep = when), to the sides (wide), further out (more), and the middle one to the very bottom (south)"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); p = PC.D["roots"]; a, b = self.t(deep), self.t(wide); c = self.t(more) if more is not None else b + .1; z = self.t(south) if south is not None else a + .45
        red = lambda n, s: GR(g(n, s), filter="url(#gr)"); main = L("M540,300C528,390 556,470 538,560C528,620 546,670 540,730", "#FF5A5F", 25) + L("M538,560C510,610 500,640 486,690M541,470C572,520 584,570 612,640M540,640C560,670 566,690 572,716", "#FF5A5F", 11)
        S.art(i, t0, t1, "".join(p[:72]) + g("c", "".join(p[72:127])) + "".join(red(f"r{j}", PC.ROOTS[j]) for j in range(6)) + red("z", main) + p[128], "roots", "r", fade=(34, 690), keys=[a + .5, c + .5, min(t1 - .2, z + .5)], **k)
        S.into(f"#{i}c", t0, "pop", (540, 306), "panel", "a tree")
        for t, js, how in ((a, (2, 3), "growy"), (b, (1, 4), "pop"), (c, (0, 5), "pop")):
            for q, j in enumerate(js): S.into(f"#{i}r{j}", t + .1 * q, how, (540, 306), "whoosh-soft" if q == 0 else None, "roots", d=.8, ease="power3.out")
        S.into(f"#{i}z", z, "growy", (540, 300), "impact", "the deepest root", d=.7, ease="power2.inOut")

    def paper(self, t0, t1, goal, got, t_goal=None, t_got=None, t_ok=None, ok="", head="", **k):
        """a marked test. goal ("100") is struck out when got ("88") lands in a red pen ring. t_ok: the test hangs on the fridge; then the ring turns green, a heart pins it and a tick comes (ok = a word under it). A mark left out (None) does not come"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); u, n, o = (self.t(x) if x is not None else None for x in (t_goal, t_got, t_ok)); ar = self.ar; dk = "#17171a"; body = ""
        if u is not None: body += g("g", S.tx(goal, 8, -90, 170, dk, maxw=360)) + S.dr(f"{i}k", "M-176,-44L186,-142", RED, 17)
        if n is not None: body += g("n", S.tx(got, 8, -90, 184, dk, maxw=330)) + GR(S.dr(f"{i}r", PC.RING, RED, 13), filter="url(#gr)")
        if o is not None: body += S.dr(f"{i}v", PC.RING, "#17A34A", 14)
        sheet = PC.test(body, S.tx(head, 206 if ar else -206, -262, 46, dk, "s", maxw=250) if head else ""); door = PC.D["marked-test-accepted"]
        if ar: sheet = sheet.replace('x="60" y="-280"', 'x="-210" y="-280"').replace('x="60" y="-256"', 'x="-210" y="-256"')
        if o is None: art = g("p", rot(440, 372, -7, sheet)) + (g("q", pen(604, 218, 40)) if n is not None else "")
        else: art = "".join(door[:7]) + g("p", rot(500, 410, 4, GR(sheet, transform="scale(.9)"))) + g("h", door[9]) + g("t", GR(tick(424 if ar else 584, 116, 46), filter="url(#s2)")) + (S.label_(f"{i}o", ok, 560, 612, 62, 520, "g") if ok else "")
        S.art(i, t0, t1, art, "a marked test", "r" if o is None else "g", fade=(34, 690), keys=[x + .5 for x in (u, n, o) if x is not None], **k); S.into(f"#{i}p", t0 + (.05 if o is not None else 0), "drop", None, "paper", "the test")
        if u is not None: S.into(f"#{i}g", u, "slam", None, "pop", goal)
        if n is not None:
            if u is not None: S.draw(f"#{i}k", n - .34, .2, "marker", "struck out"); S.go(f"#{i}g", n - .1, {"opacity": 1, "y": 0}, {"opacity": 0, "y": -70}, .16, "power2.in"); S.go(f"#{i}k", n - .08, {"opacity": 1}, {"opacity": 0}, .12, "none")
            S.into(f"#{i}n", n, "slam", None, "impact", got, db=-6); S.draw(f"#{i}r", n + .18, .42, "marker", "red pen ring")
            if o is None: S.into(f"#{i}q", n + .06, "fade", None, None, d=.3, ease="power2.out")
        if o is not None:
            S.go(f"#{i}r", o, {"opacity": 1}, {"opacity": 0}, .15, "none") if n is not None else None; S.draw(f"#{i}v", o, .3, None); S.into(f"#{i}h", o, "slam", None, "click", "pinned"); S.into(f"#{i}t", o + .12, "pop", None, "success", "it is fine", db=-3)
            if ok: S.into(f"#{i}o", o + .2, "pop", None, None)

    def heroes(self, t0, t1, a, b, off=None, **k):
        """two people seen as heroes, from behind on a roof, a full moon in front of them (left a woman, right a man). a, b: (name, when): the cape comes on the name. off: when both capes fall and two ordinary people are left, or (when a, when b)"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); O = [self.t(x) for x in (off if isinstance(off, (tuple, list)) else (off, off))] if off is not None else [None, None]; p = PC.D["two-heroes"]; h = names = ""; T_ = [self.t(a[1]), self.t(b[1])]; size = min(S.fit(x[0], 58, 380) for x in (a, b))
        for j, (x, s, w, arms, hair, cy) in enumerate((PC.HER, PC.HIM)):
            boots = lambda c: L("M-37,268L-42,334M37,268L42,334", c, 46) + L("M-42,338H-62M42,338H62", c, 26)
            h += g(f"f{j}", GR(PC.body(w, arms, "#101012") + g(f"b{j}", boots("#B00D14")) + g(f"k{j}", PC.cape(w, cy)) + (hair.replace(RED, "#17171a") + g("e0", L("M-40,-84H40", RED, 9)) if j == 0 else hair), transform=f"translate({x} {600 - 350 * s:.0f}) scale({s})"))
            names += g(f"n{j}", S.tx((a, b)[j][0], (330, 740)[j], 664, size))
        S.art(i, t0, t1, "".join(p[:5]) + h + "".join(p[6:8]) + names, "two heroes", "r", keys=[x + .4 for x in T_] + [x + .7 for x in O if x is not None], **k); top = {"transformOrigin": "50% 0%"}
        for j, t in enumerate(T_):
            parts = [f"#{i}b{j}"] + ([f"#{i}e0"] if j == 0 else []); cape = f"#{i}k{j}"; e = t0 + .03 + .07 * j
            S.into(f"#{i}f{j}", e, "rise", None, "whoosh-soft" if j == 0 else None, "two people")
            if t - t0 > .3:                                                         # two ordinary people wait on the roof; the cape comes on the name
                S.ft(cape, {"opacity": 0, "scaleY": .3, **top}, {"opacity": 1, "scaleY": 1, "duration": .45, "ease": "power2.out"}, t); S.vis.append(t); S.sfx("whoosh-fast", t, (a, b)[j][0], db=-4)
                for q in parts: S.into(q, t + .05, "fade", None, None, d=.2)
            S.into(f"#{i}n{j}", t + .06, "pop", None, "pop", (a, b)[j][0])
            if O[j] is not None:
                o = O[j]; S.tween(cape, {"y": 0, "rotation": 0, "opacity": 1, **top}, {"y": 90, "rotation": 5 if j else -5, "opacity": 0, "duration": .7, "ease": "power1.in"}, o); S.vis.append(o); S.sfx("whoosh-soft", o, "a cape falls", db=-2)
                for q in parts: S.go(q, o, {"opacity": 1}, {"opacity": 0}, .2, "none")
                S.go(f"#{i}n{j}", o + .1, {"opacity": 1}, {"opacity": .35}, .3, "none")

    def bulb(self, t0, t1, watts, t_on, dim=None, tired=None, **k):
        """a light. watts: "100 W". It goes on at t_on; tired: when a light that is too strong gets weak and goes down. dim=("30 W", when): the page is a dimmer: it stands at watts and is turned down to that"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); on = self.t(t_on); ti = self.t(tired) if tired is not None else None; two = lambda s: (re.match(r"\s*([\d.,]+)\s*(.*)", s) or [0, s, ""]); num = lambda s: float(re.sub(r"[^\d.]", "", two(s)[1]) or 0)
        if dim is None:
            p = PC.D["bright-bulb"]; v, un = two(watts)[1], two(watts)[2]
            S.art(i, t0, t1, g("g", "".join(p[:2])) + g("y", "".join(p[2:8])) + g("b", p[8]) + g("w", S.tx(v, 808, 330 if un else 380, 224, maxw=440), S.tx(un, 808, 498, 124, "#c9c9d2", maxw=400) if un else ""), "light bulb", None, keys=[on + .5, t1 - .25] + ([ti + .3] if ti else []), **k)
            S.into(f"#{i}b", t0, "drop", None, "panel", "a bulb"); S.vis.append(on); S.sfx("impact", on, "the light goes on", db=-6)
            if on - t0 > .2: S.go(f"#{i}b", max(t0 + .4, on - .02), {"filter": "brightness(.42)"}, {"filter": "brightness(1)"}, .08, "none"); S.st(f"#{i}b", {"filter": "brightness(.42)"}, 0)
            S.into(f"#{i}g", on, "fade", None, None, d=.06); S.into(f"#{i}y", on + .02, "pop", (330, 320), None, d=.24); S.into(f"#{i}w", on + .1, "pop", None, "pop", watts)
            if ti is not None:
                for dt, d, x, y in ((0, .22, 1, .45), (.3, .22, .45, .85), (.62, .5, .85, .12)):      # it dims, comes back once, and goes down: no flicker
                    if ti + dt < t1 - .05: [S.go(f"#{i}{q}", ti + dt, {"opacity": x}, {"opacity": y}, d, "sine.inOut") for q in "gy"]; S.go(f"#{i}b", ti + dt, {"filter": f"brightness({.42 + .58 * x:.2f})"}, {"filter": f"brightness({.42 + .58 * y:.2f})"}, d, "sine.inOut")
                S.vis.append(ti); S.sfx("glitch", ti, "the light gets tired", db=-7)
            return
        dm = self.t(dim[1]); keep = max(2, min(19, round(21 * num(dim[0]) / num(watts)))) if num(watts) and num(dim[0]) else 7; pol = lambda r, d: (540 + r * math.cos(math.radians(d)), 380 + r * math.sin(math.radians(d)))
        seg = lambda q, c: (lambda a, b: L(f"M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}", c, 15))(pol(300, 140 + 13 * q), pol(340, 140 + 13 * q)); val = lambda n, s: g(n, S.tx(two(s)[1], 540, 356, 170, maxw=330), S.tx(two(s)[2], 540, 476, 70, "#c9c9d2", maxw=240) if two(s)[2] else "")
        S.art(i, t0, t1, g("g", C(540, 380, 560, "url(#Lw)"), C(540, 380, 430, "url(#Lw)")) + "".join(seg(q, "#3a3a41") for q in range(21)) + GR(*[g(f"t{q}", seg(q, LIT)) for q in range(21)], filter="url(#gr)") + "".join(PC.D["dimmed-bulb"][23:100])
              + g("h", GR(L("M{:.0f},{:.0f}L{:.0f},{:.0f}".format(*pol(176, 140 + 13 * (keep - 1)), *pol(228, 140 + 13 * (keep - 1))), LIT, 20), filter="url(#gr)")) + val("w", watts) + val("x", dim[0]), "a dimmer turned down", "r", keys=[on + .3, dm + .3, min(t1 - .2, dm + .9)], **k)
        far = 13 * (21 - keep); S.vis.append(on); S.sfx("impact", on, "the light is full on", db=-8); S.into(f"#{i}g", on, "fade", None, None, d=.08); S.into(f"#{i}w", on, "pop", None, None)
        for q in range(21): S.into(f"#{i}t{q}", on + .004 * q, "fade", None, None, d=.05)
        S.st(f"#{i}h", {"rotation": far, "svgOrigin": "540 380"}, 0); S.go(f"#{i}h", dm, {"rotation": far}, {"rotation": 0}, .8, "power3.inOut", (540, 380)); S.sfx("rewind", dm, "the light goes down", db=-9)
        for n, q in enumerate(range(20, keep - 1, -1)): S.go(f"#{i}t{q}", dm + .16 + .5 * n / max(1, 20 - keep), {"opacity": 1}, {"opacity": 0}, .06, "none")
        S.go(f"#{i}g", dm + .1, {"opacity": 1}, {"opacity": .1}, .65, "power2.inOut"); S.go(f"#{i}w", dm + .4, {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": .7}, .12, "power2.in"); S.into(f"#{i}x", dm + .52, "pop", None, "pop", dim[0])

    def lasts(self, t0, t1, short, long, title=None, **k):
        """how long two lights last: two candles. short, long: (text, when it starts to burn, when it ends). The short one burns down and goes out, the long one stays on and gets the tick. No figures: it is a picture, not data"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); p = PC.D["which-one-lasts"]; (s, a, b), (l, c, d) = [(x[0], self.t(x[1]), self.t(x[2])) for x in (short, long)]
        S.art(i, t0, t1, p[0] + p[1] + g("m", p[2]) + g("q", p[3], PC.flame(300, 446, .62, "url(#w)", LIT, "url(#gr)")) + g("s", p[4]) + g("v", p[5]) + g("c", p[6], p[7], p[8], p[13], S.tx(l, 760, 508, 52, maxw=128)) + g("f", p[9]) + g("n", S.tx(s, 300, 110, 92, "#8e8e99", maxw=360)) + S.dr(f"{i}x", "M150,128L450,92", LIT, 11)
              + g("o", p[15]) + (S.tx(title, 540, 694, 46, maxw=900) if title else ""), "which light lasts", "g", keys=[b + .2, min(t1 - .15, d + .2)], **k); burn = max(.3, b - a)
        S.into(f"#{i}n", t0, "fade", None, None); S.into(f"#{i}c", t0 + .03, "rise", None, "panel", "two candles"); S.into(f"#{i}f", t0 + .3, "pop", (760, 226), None)
        S.st(f"#{i}m", {"scaleY": 1.7, "svgOrigin": "300 640"}, 0); S.go(f"#{i}m", a, {"scaleY": 1.7}, {"scaleY": 1}, burn, "none", (300, 640)); S.st(f"#{i}q", {"y": -92}, 0); S.go(f"#{i}q", a, {"y": -92}, {"y": 0}, burn, "none"); S.vis += [a, b, c, d]; S.sfx("swipe", a, s, db=-3)
        S.go(f"#{i}q", b, {"opacity": 1}, {"opacity": 0}, .06, "none"); S.into(f"#{i}s", b, "fade", None, None); S.draw(f"#{i}x", b, .2, "error", "burnt out")
        S.into(f"#{i}v", c, "fade", None, None, d=max(.2, d - c)); S.hit(f"#{i}f", c, 1.22, .14, 1, (760, 226)); S.into(f"#{i}o", min(d, t1 - .3), "pop", None, "success", "still on", db=-3)

    def under(self, t0, t1, goal, real, t_goal, t_real, **k):
        """what you aim for and where you land: a dashed line, and a mountain that rises and stops just under it"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); p = PC.D["under-the-line"]; a, b = self.t(t_goal), self.t(t_real); w = max(230, S.wd(real, 68) + 84); w = min(w, 420)
        S.art(i, t0, t1, g("b", p[0], p[1]) + g("m", p[2]) + g("l", p[3], S.tx(goal, S.X(1020), 72, 74, "#fff", "s", maxw=520)) + g("e", p[5]) + g("r", p[7], rot(622 + w / 2, 428, 0, GR(R(-w / 2, -52, w, 104, 20, "#fff"), S.tx(real, 0, 0, 68, "#B00D14", maxw=w - 60), filter="url(#sh)"))), "under the line", "r", fade=(34, 690), keys=[a + .4, b + .3, b + 1], **k)
        S.into(f"#{i}b", t0, "rise", None, None); S.into(f"#{i}l", a, "left" if not self.ar else "right", None, "whoosh-soft", goal); S.into(f"#{i}m", b - .3, "fade", None, "whoosh-soft", "reality climbs", y=260, d=.9, ease="power2.out", far=True); S.into(f"#{i}r", b + .3, "pop", (590, 260), "impact", real, db=-6); S.into(f"#{i}e", b + .6, "pop", None, "tick", "still a gap")

    def clock(self, t0, t1, t_ring, t_out=None, **k):
        """time runs out: an hourglass. The sand runs until t_ring, then it nods once; at t_out the last grain is down and the glass turns red"""
        S, i, a, t1 = self.new(t0, t1); g = S.gid(i); r = self.t(t_ring); o = self.t(t_out) if t_out is not None else r; p = PC.D["alarm-clock"]; m = re.findall(r"<path .*?/>", p[1]); run = max(.2, r - a - .1); glass = re.search(r' d="([^"]+)"', m[0])[1]
        S.art(i, a, t1, p[0] + g("s", g("x", PA(glass, "url(#r)", opacity=".62")), m[0], g("u", m[1]), g("d", m[2]), g("j", m[3]), m[4], m[5], *p[2:7]), "time runs out", "r", keys=[r + .2, o + .3], **k)
        S.into(f"#{i}s", a, "swing", (540, 354), "whoosh-soft", "an hourglass", rotation=-5, d=.45); top, low = (540, 352), (540, 604); mid = .12 if o - r > .15 else 0
        S.st(f"#{i}u", {"scale": 1.45, "svgOrigin": "540 352"}, 0); S.go(f"#{i}u", a + .1, {"scale": 1.45}, {"scale": .55 if mid else 0}, run, "none", top); S.st(f"#{i}d", {"scaleY": .3, "svgOrigin": "540 604"}, 0); S.go(f"#{i}d", a + .1, {"scaleY": .3}, {"scaleY": .88 if mid else 1}, run, "none", low)
        if mid: S.go(f"#{i}u", r, {"scale": .55}, {"scale": 0}, o - r, "none", top); S.go(f"#{i}d", r, {"scaleY": .88}, {"scaleY": 1}, o - r, "none", low)
        S.go(f"#{i}j", o, {"opacity": 1}, {"opacity": 0}, .06, "none"); S.into(f"#{i}x", o, "fade", None, None, d=.16)
        S.go(f"#{i}s", r, {"rotation": 0}, {"rotation": -2.4}, .22, "sine.inOut", (540, 354), yoyo=True, repeat=1); S.vis += [r, o]; S.sfx("notify", r, "the bell rings"); S.sfx("impact", o, "no more time", db=-8)

    def theone(self, t0, t1, t_pick, **k):
        """one person out of a crowd: a dark block of flats at night, and one window that lights up"""
        S, i, t0, t1 = self.new(t0, t1); S.pic(i, t0, t1, "the-one", times=[t_pick], **k)

    def weight(self, t0, t1, text, drops, **k):
        """two people under one weight that is too heavy: it lands on the left one, then on the right one. drops: (when, when)"""
        S, i, t0, t1 = self.new(t0, t1); g = S.gid(i); p = PC.D["too-heavy"]; tt = [self.t(x) for x in drops]; ds = lambda *q: GR(*[PC.disc3(*x) for x in q], filter="url(#gr)"); cr = ("M296,674l-26,22l22,16M366,674l14,24", "M714,674l-12,24M784,674l26,20l-16,18")
        S.art(i, t0, t1, p[0] + "".join(g(f"c{j}", L(cr[j], "#8e8e99", 5)) for j in (0, 1)) + g("b", p[2], g("u0", p[3]), g("u1", p[4])) + g("d0", ds((190, 280, 150, 1), (112, 300, 196, 1))) + g("d1", ds((890, 280, 150, -1), (968, 300, 196, -1))) + S.label_(f"{i}t", text, 540, 122, 88, 400), "too heavy", "r", fade=(34, 690), keys=[x + .4 for x in tt], **k)
        S.into(f"#{i}b", t0, "rise", None, "panel", "two people lift"); S.into(f"#{i}t", tt[0], "slam", None, None)
        for j, t in enumerate(tt):
            S.into(f"#{i}d{j}", t - .2, "fade", None, None, y=-120, d=.34, ease="power2.inOut", far=True); S.go(f"#{i}u{j}", t + .1, {"scaleY": 1}, {"scaleY": .96}, .2, "power2.out", ((366, 714)[j], 674)); S.into(f"#{i}c{j}", t + .08, "fade", None, None)
            S.vis.append(t); S.sfx("impact", t + .04, "a weight lands", db=-5 - j * 2)
