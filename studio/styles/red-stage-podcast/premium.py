"""Red Stage Podcast: the engine (face, captions, camera, pages, sound). Rules, measurements and planning steps: STYLE.md next to this file. Read it first.
The normal look is `Vector` in vectors.py, built on this file; `Premium` alone gives the version in the shot's own colours.
The clip comes from podcast.py (cut).

    import sys, os; sys.path.insert(0, os.environ["STUDIO"] + "/styles/red-stage-podcast"); from premium import *
    K = Premium("ep12-first-clip")                                         # accent=0: first palette found in the shot (build/palettes.jpg), or "#C98A3C"
    K.bars(8.2, 12.4, [("قبل", .82, "82%"), ("دابا", .2, "20%")], at=["قبل", "دابا"])     # scenes: only where a line DESCRIBES something; everywhere else the face stays
    K.caps(["واش عندك / *سيت PHP؟*", ...])                               # every spoken word, in order. K.caps() writes a first version to build/caps.txt
    K.finish_style()

Captions: plain = thin, *big special*, +big white+, [pill], / = new line, ~said but not written~. One special word or phrase per caption.
Times are seconds or word refs (R.t grammar: "كلمة", "كلمة#2", "^كلمة" = its end, "كلمة+0.1"). Every scene: (t0, t1, ...).
tone: "light" | "dark" | "accent". enter: "zoom" (default: it fades in where it stands) | "whip" (it comes up 110 px) | "cut". cap: the height of the captions' middle in that scene, False = none.
Scenes: bars merge levels orbs number timeline graph obj pair photo person broll quick statement
"""
import glob, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.environ.get("STUDIO") or os.path.join(HERE, "..", ".."), "kit")]
from ar_kit import *            # noqa: F401,F403
G = where.HOME
import ar_kit as AK
import facereel as FR
import motion as MO             # how everything moves : kit/MOTION.md

TOP, FLOOR, LEFT, RIGHT = 232, 1434, 78, 930           # nothing above / below; in the lower half nothing right of 930 (the apps' buttons)
CAPY, ENTER, PALE = 1265, .45, .3                      # the captions' middle on the face; how long an incoming shot takes to settle; the strength of a word that waits to be said
_IC = {"user": '<circle cx="12" cy="7.8" r="4.3" fill="C"/><path d="M3.4 21c0-4.8 3.8-7.6 8.6-7.6s8.6 2.8 8.6 7.6z" fill="C"/>', "cart": '<path d="M2.8 4h2.6l2.4 10.6h10l2.3-7.6H6.2"/><circle cx="9" cy="19" r="1.4"/><circle cx="16.4" cy="19" r="1.4"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2.4"/><path d="M3.6 6.8 12 13l8.4-6.2"/>', "doc": '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>', "check": '<path d="M5 12.6 9.6 17 19 7.4"/>', "x": '<path d="M6 6l12 12M18 6 6 18"/>',
        "play": '<path d="M7 4.5v15l12-7.5z" fill="C"/>', "chat": '<path d="M4 5h16v11.4H10.4L6 20.4v-4H4z"/>', "bolt": '<path d="M13 2.4 5 13.8h6l-1 7.8 8-11.4h-6z" fill="C"/>', "clock": '<circle cx="12" cy="12" r="8.6"/><path d="M12 7v5.2l3.6 2.2"/>',
        "pen": '<path d="M4 20l1.1-4.3L16 4.8l3.2 3.2L8.3 18.9z"/>', "list": '<path d="M8.6 6H20M8.6 12H20M8.6 18H20M4 6h.4M4 12h.4M4 18h.4"/>', "folder": '<path d="M3 6h6.4l2 2.4H21V19H3z"/>', "voice": '<path d="M4 9.4v5.2h3.8L13 19V5L7.8 9.4zM16.4 9a4.4 4.4 0 0 1 0 6M18.8 6.6a8 8 0 0 1 0 10.8"/>',
        "calendar": '<rect x="3.6" y="5" width="16.8" height="15.4" rx="2"/><path d="M3.6 10h16.8M8 3v4M16 3v4"/>', "target": '<circle cx="12" cy="12" r="8.8"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1" fill="C"/>', "star": '<path d="M12 3l2.7 5.8 6.3.8-4.6 4.4 1.2 6.2L12 17.2 6.4 20.2l1.2-6.2L3 9.6l6.3-.8z" fill="C"/>',
        "money": '<rect x="2.6" y="6" width="18.8" height="12" rx="2"/><circle cx="12" cy="12" r="2.8"/>', "question": '<path d="M8.4 9a3.7 3.7 0 1 1 5.3 3.4c-1.2.6-1.7 1.3-1.7 2.6M12 18.6v.3"/>'}      # line icons, for the version in the shot's own colours only (the normal look uses the icons of Red Stage)
ICON = {**_IC, "server": '<rect x="3.5" y="4" width="17" height="6.6" rx="1.8"/><rect x="3.5" y="13.4" width="17" height="6.6" rx="1.8"/><path d="M7 7.3h.3M7 16.7h.3M11 7.3h6M11 16.7h6"/>', "lock": '<rect x="5" y="10.6" width="14" height="9.6" rx="2"/><path d="M8 10.6V7.8a4 4 0 0 1 8 0v2.8M12 14.4v2.2"/>',
        "unlock": '<rect x="5" y="10.6" width="14" height="9.6" rx="2"/><path d="M8 10.6V7.4a4 4 0 0 1 7.8-1.2M12 14.4v2.2"/>', "shield": '<path d="M12 2.8 4.6 5.6v5.8c0 4.6 3 8 7.4 9.8 4.4-1.8 7.4-5.2 7.4-9.8V5.6z"/><path d="M8.8 12l2.3 2.3 4.2-4.4"/>', "bug": '<rect x="7.6" y="8" width="8.8" height="11.4" rx="4.4"/><path d="M9 8a3 3 0 0 1 6 0M12 11v8M3.8 9.4l3.8 1.8M20.2 9.4l-3.8 1.8M3.4 14.4h4.2M20.6 14.4h-4.2M4.6 19.6l3.4-2.2M19.4 19.6 16 17.4"/>',
        "globe": '<circle cx="12" cy="12" r="8.8"/><path d="M3.2 12h17.6M12 3.2c5 5 5 12.600 0 17.600M12 3.200c-5 5-5 12.600 0 17.600"/>', "code": '<path d="M8.600 7 3.400 12l5.200 5M15.400 7l5.200 5-5.200 5M13.600 4.800l-3.200 14.400"/>', "eye": '<path d="M2.600 12S6 5.600 12 5.600 21.400 12 21.400 12 18 18.400 12 18.400 2.600 12 2.600 12z"/><circle cx="12" cy="12" r="2.900"/>',
        "key": '<circle cx="8" cy="15.600" r="4.400"/><path d="M11.200 12.400 20 3.600M16.400 7.200l2.800 2.800"/>', "update": '<path d="M19.800 12a7.800 7.800 0 1 1-2.300-5.500M19.800 3.600v4.200h-4.200"/>', "drop": '<path d="M12 3.200s6.400 6.800 6.400 11.200a6.400 6.400 0 0 1-12.800 0C5.600 10 12 3.200 12 3.200z"/>', "cloud": '<path d="M7 18.400a4.200 4.200 0 0 1-.4-8.400 5.800 5.800 0 0 1 11.200 1.400 3.600 3.600 0 0 1-.4 7z"/>',
        "heart": '<path d="M12 20S3.600 14.800 3.600 9a4.400 4.400 0 0 1 8.400-1.800A4.400 4.400 0 0 1 20.400 9c0 5.800-8.400 11-8.400 11z"/>', "brain": '<path d="M12 5a3 3 0 0 0-5.600-.8A3.400 3.400 0 0 0 4 9.600a3.600 3.600 0 0 0 .8 6.200A3.400 3.400 0 0 0 12 18zM12 5a3 3 0 0 1 5.600-.8A3.400 3.400 0 0 1 20 9.600a3.600 3.600 0 0 1-.8 6.200A3.400 3.400 0 0 1 12 18z"/>'}


def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def mix(a, b, k): return "#%02X%02X%02X" % tuple(round(x + (y - x) * k) for x, y in zip(rgb(a), rgb(b)))
def rgba(h, a): return "rgba({},{},{},{})".format(*rgb(h), a)
def icon(name, size=60, color="#fff", w=1.7): return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="display:block">{ICON[name].replace(chr(34) + "C" + chr(34), chr(34) + color + chr(34))}</svg>'


def shades(h):
    """one accent -> the five colours of the video. White and black are never pure: both lean to the accent"""
    import colorsys
    r, g, b = (x / 255 for x in rgb(h)); u, _, s = colorsys.rgb_to_hls(r, g, b); f = lambda s_, l: "#%02X%02X%02X" % tuple(round(255 * x) for x in colorsys.hls_to_rgb(u, l, s_))
    return {"bright": f(max(.55, s), .74), "main": f(max(.45, s * .9), .47), "dark": f(max(.45, s * .9), .24), "white": f(.30, .955), "black": f(.30, .055)}


class Premium(ArReel):
    def __init__(self, project, accent=0, lang=None, special=None, texture="dots", music=None, quiet=(), rate=12, soft=-5.0, motion=None, **k):
        """special: another font for the big words (Arabic: "Aref Ruqaa", "Lalezar"; Latin: "Playfair Display"). Default: the same family, bold.
        texture: "dots" | "cloth" | None, one per video. quiet: [(t0, t1), ...] windows without sounds. rate: sounds per 10 s at most. soft: dB added to every effect.
        motion: "full" (the normal movement ) or "calm" (the quiet look before it, exactly as it was)"""
        P = project if os.path.isabs(project) else os.path.join(G, "projects", project); super().__init__(P, music=music, **k); b = os.path.join(P, "build"); d = json.load(open(os.path.join(b, "shots.json")))
        self.shots, self.people, self.ar = d["shots"], d["people"], (lang or d["lang"]) == "ar"; pal = json.load(open(os.path.join(b, "palettes.json"))); self.C = accent if isinstance(accent, dict) else shades(accent) if isinstance(accent, str) else pal[accent]
        self.F = "Readex Pro" if self.ar else "Inter Tight"; self.FS = special or self.F; self.WT, self.WB = 300, {"Aref Ruqaa": 700, "Lalezar": 400}.get(self.FS, 700); self.fonts = [self.F] + ([self.FS] if self.FS != self.F else [])
        self.dir, self.texture, self.quiet, self.rate, self.soft = "rtl" if self.ar else "ltr", texture, quiet, rate, soft; self.scenes, self.vis, self._q, self._vid, self._caps, self._straps, self._n = [], [], [], [], None, None, 0
        self.fx = MO.Fx(self, motion, -1 if self.ar else 1, font=self.F, weight=700, main=(self.C["main"], self.C["dark"]), z=90000)      # K.fx: the big moments, and every move by hand
        if self.fx.full: self.add_css(".pg{box-shadow:0 0 110px rgba(0,0,0,.6)}")
        C = self.C; A = "position:absolute;inset:0;"; sh = f"0 34px 60px {rgba(C['black'], .42)}"
        self.add_css(f"""#shade{{{A}z-index:3;background:linear-gradient(180deg,transparent 48%,{rgba(C['black'], .52)} 66%,{rgba(C['black'], .9)} 100%)}}
.pg{{{A}z-index:10;opacity:0;overflow:hidden;font-family:"{self.F}"}} .pw{{{A}transform-origin:540px 720px}} .pw>*,.ab{{position:absolute}} .pg .tex{{{A}}}
.light{{background:linear-gradient(160deg,#fff,{mix(C['white'], C['bright'], .28)});--ink:{C['black']};--sub:{mix(C['black'], C['white'], .3)};--trk:{mix(C['white'], C['main'], .2)};--ln:{mix(C['white'], C['black'], .3)}}}
.dark{{background:radial-gradient(80% 46% at 50% 38%,{mix(C['black'], C['dark'], .62)},{C['black']} 100%);--ink:{C['white']};--sub:{mix(C['white'], C['black'], .3)};--trk:{rgba(C['white'], .09)};--ln:{rgba(C['white'], .4)}}}
.accent{{background:radial-gradient(90% 60% at 50% 34%,{mix(C['main'], C['bright'], .15)},{C['dark']} 100%);--ink:{C['white']};--sub:{mix(C['white'], C['main'], .22)};--trk:{rgba(C['black'], .2)};--ln:{rgba(C['white'], .5)}}}
.tex.dots{{background-image:radial-gradient(circle,var(--dot) 1.5px,transparent 2.1px);background-size:15px 15px;-webkit-mask-image:linear-gradient(150deg,#000,transparent 42%,transparent 60%,#000);mask-image:linear-gradient(150deg,#000,transparent 42%,transparent 60%,#000)}} .light{{--dot:{rgba(C['dark'], .2)}}} .dark,.accent{{--dot:{rgba(C['white'], .13)}}}
.tex.cloth{{background-image:repeating-linear-gradient(0deg,var(--dot) 0 1px,transparent 1px 5px),repeating-linear-gradient(90deg,var(--dot) 0 1px,transparent 1px 5px);opacity:.5}}
.blob{{position:absolute;width:620px;height:620px;border-radius:50%;filter:blur(90px)}} .t{{direction:{self.dir};unicode-bidi:isolate;white-space:nowrap;line-height:1.3;color:var(--ink)}} .c{{transform:translate(-50%,-50%)}} .f{{display:flex;align-items:center;justify-content:center}}
.ball{{border-radius:50%;background:radial-gradient(circle at 34% 26%,{mix(C['bright'], '#FFFFFF', .45)},{C['main']} 46%,{C['dark']} 100%);box-shadow:{sh},inset 0 -14px 34px {rgba(C['black'], .34)},inset 0 6px 14px rgba(255,255,255,.35)}} .ball.off{{background:radial-gradient(circle at 34% 26%,#fff,#B9B6B2 50%,#6E6A66 100%)}}
.tile{{border-radius:24%;background:linear-gradient(150deg,{mix(C['bright'], '#FFFFFF', .2)},{C['main']} 45%,{C['dark']});box-shadow:{sh},inset 0 3px 5px rgba(255,255,255,.5),inset 0 -12px 26px {rgba(C['black'], .3)}}} .tile.ink{{background:linear-gradient(150deg,{mix(C['black'], C['white'], .3)},{C['black']})}}
.tag{{display:flex;align-items:center;gap:14px;padding:12px 26px 14px;border-radius:40px;background:#fff;color:{C['black']};font-weight:600;font-size:38px;box-shadow:{sh};white-space:nowrap;direction:{self.dir}}} .tag i{{width:16px;height:16px;border-radius:50%;background:{C['main']}}}
.cp{{position:absolute;left:0;top:0;width:{W}px;height:0;opacity:0;direction:{self.dir}}} .cl{{position:absolute;white-space:nowrap;line-height:0}} .cl:before{{content:"";display:inline-block;height:240px;width:0}} .w{{display:inline-block;position:relative;line-height:0;white-space:pre;padding:1.1em .14em .9em;margin:-1.1em -.14em -.9em}}
.cp .th{{font-family:"{self.F}";font-weight:{self.WT}}} .cp .bg{{font-family:"{self.FS}";font-weight:{self.WB}}} .cp .wh,.cp .pl{{font-family:"{self.F}";font-weight:700}} .on .th{{color:{C['white']};text-shadow:0 2px 18px {rgba(C['black'], .7)}}} .on .wh{{color:#fff;text-shadow:0 3px 26px {rgba(C['black'], .6)}}} .lt .th{{color:{mix(C['black'], C['white'], .28)};font-weight:{self.WT + 60}}} .lt .wh{{color:{C['black']}}}
.gr{{-webkit-background-clip:text;background-clip:text;color:transparent}} .halo{{position:absolute;inset:0;padding:inherit;color:{C['bright']};filter:blur(24px);opacity:.6;z-index:-1}} .lt .halo{{display:none}} .pbx{{position:absolute;border-radius:20px;background:linear-gradient(180deg,{C['main']},{C['dark']});border:2.5px solid {C['bright']};box-shadow:0 14px 40px {rgba(C['black'], .45)}}} .cp .pl{{color:#fff}}
.strap{{position:absolute;top:1338px;z-index:30;opacity:0;color:#fff;font-family:"{self.F}";text-shadow:0 2px 14px {rgba(C['black'], .7)}}} .strap b{{display:block;font-weight:700;font-size:44px;line-height:1.15}} .strap u{{display:block;height:3px;background:{C['bright']};margin:7px 0 5px}} .strap span{{display:block;font-weight:300;font-size:32px;line-height:1.2}}""")

    # ---- fonts: the kit measures its Arabic files; lend it the skill's Latin ones
    def measure(self, items):
        lent = [f for f in {i[1] for i in items} if f not in FONTS]
        for fam in lent: stem, wt = FR.FACES[fam]; AK.FONTS[fam] = [{"weight": wt, "file": os.path.join(FR.FONTS, f"{stem}-latin.woff2"), "range": FR.RANGES["latin"]}]
        try: return ArReel.measure(self, items)
        finally:
            for fam in lent: AK.FONTS.pop(fam, None)

    def font_css(self, families): a, b = [f for f in families if f in FONTS], [f for f in families if f not in FONTS]; return ArReel.font_css(self, a) + "\n" + (FR.Reel.font_css(self, b) if b else "")
    def g(self, t): return r3(round(self.t(t) * 30) / 30)                                  # on a frame
    def sfx(self, family, at, why="", db=0.0, maxlen=None, gap=.3): self._q.append((family, at, why, db, maxlen))

    # ---- scenes: shared parts
    def page(self, t0, t1, inner, label, tone="light", cap=CAPY, enter="zoom", keys=None, blobs=True, push=1.012, sound=None, z=1.0, via=None):
        """a full-screen scene. From the face it comes up as a sheet and lifts off again; the next page pushes the last one away (via = "push", "dive", "back", "rise", "fall", "fade", "none": kit/MOTION.md).
        With motion="calm" it fades in where it stands, grows a very little until 60 % of its time, then rests"""
        t0, t1 = self.g(t0), min(self.g(t1), self.TV); self._n += 1; sid = f"s{self._n}"; self.scenes.append({"id": sid, "t0": t0, "t1": t1, "tone": tone, "cap": cap, "label": label, "enter": enter}); C = self.C
        b = "".join(f'<div class="blob" style="{p};background:{c};opacity:{o}"></div>' for p, c, o in ((("left:-300px;top:-260px", C["bright"], .5), ("right:-320px;bottom:-240px", C["main"], .34)) if tone == "light" else (("left:-340px;top:-300px", C["main"], .42), ("right:-340px;bottom:-300px", C["dark"], .8)))) if blobs else ""
        self.add_html(f'<div id="{sid}" class="pg {tone}" style="z-index:{10 + round(t0 * 30)}">{b}{f"<div class={chr(34)}tex {self.texture}{chr(34)}></div>" if self.texture and tone != "none" else ""}<div id="{sid}w" class="pw">{inner.replace("@", sid)}</div></div>')
        if self.fx.full:                                             # its way in and out is made in _sheets(), when the neighbours are known
            self.vis.append(t0); self.fx.page(sid, f"#{sid}w", t0, t1, via or {"cut": "none", "whip": "rise"}.get(enter), True, f"#{sid}"); self.fx.pages[sid].update(z=z, sound=sound, label=label)
            if z != 1: self.fx.init(f"#{sid}w", scale=z)
            self.beat(sid, "scene", t0, t1, label, keys or [t0 + (t1 - t0) * .4, t1 - .25]); return sid
        self.vis.append(t0); far = max(.4, (t1 - t0) * .6); self.st(f"#{sid}", {"opacity": 1}, t0) if enter == "cut" or t0 < .05 else self.ft(f"#{sid}", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "none"}, t0)
        if enter == "whip":
            self.tween(f"#{sid}w", {"y": 110}, {"y": 0, "duration": .45, "ease": "power3.out"}, t0); self.sfx(sound or "whoosh-soft", t0, f"{label}: comes up", db=-2)
        elif enter == "zoom":
            self.tween(f"#{sid}w", {"scale": z}, {"scale": push * z, "duration": far, "ease": "sine.inOut"}, t0) if push * z != z else self.st(f"#{sid}w", {"scale": z}, t0); self.sfx(sound or "whoosh-soft", t0, f"{label}: opens")
        else: self.tween(f"#{sid}w", {"scale": z}, {"scale": push * z, "duration": far, "ease": "sine.inOut"}, t0)
        self.beat(sid, "scene", t0, t1, label, keys or [t0 + (t1 - t0) * .4, t1 - .25]); return sid

    def come(self, sel, t, how="pop", sound="pop", why="", d=.48, db=-3.0):
        frm, to = {"pop": ({"opacity": 0, "scale": .94}, {"opacity": 1, "scale": 1, "ease": "power2.out"}), "rise": ({"opacity": 0, "y": 32}, {"opacity": 1, "y": 0, "ease": "power3.out"}),
                   "drop": ({"opacity": 0, "y": -36}, {"opacity": 1, "y": 0, "ease": "power3.out"}), "side": ({"opacity": 0, "x": 44 if self.ar else -44}, {"opacity": 1, "x": 0, "ease": "power3.out"}), "fade": ({"opacity": 0}, {"opacity": 1, "ease": "none"})}[how]
        if self.fx.full: a, e, d = MO.HOW[{"side": "right" if self.ar else "left"}.get(how, how)]; frm, to = a, {**{k: MO.HOME[k] for k in a}, "ease": e}
        self.ft(sel, frm, {**to, "duration": d}, t); self.vis.append(t); sound and self.sfx(sound, t, why or sel, db=db)

    def ft(self, sel, frm, to, at): super().ft(sel, frm, self.fx.ease(to), at)
    def tween(self, sel, frm, to, at): super().tween(sel, frm, self.fx.ease(to), at)

    def draw(self, sel, t, d=.75, sound="swipe", why="a line draws"): self.ft(sel, {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": d, "ease": "power2.inOut"}, t); self.vis.append(t); sound and self.sfx(sound, t, why, db=-4)
    def svg(self, inner, z=""): return f'<svg style="position:absolute;left:0;top:0;{z}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none"><defs><linearGradient id="@g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{self.C["bright"]}"/><stop offset="1" stop-color="{self.C["main"]}"/></linearGradient><linearGradient id="@f" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{self.C["main"]}" stop-opacity=".45"/><stop offset="1" stop-color="{self.C["main"]}" stop-opacity="0"/></linearGradient></defs>{inner}</svg>'
    def box(self, i, x, y, inner, cls="", css=""): return f'<div class="ab c" style="left:{x}px;top:{y}px"><div id="{i}" class="{cls}" style="{css}">{inner}</div></div>'            # x, y = its middle
    def label(self, i, x, y, text, size=44, weight=600, cls=""): return self.box(i, x, y, bidi(text), "t " + cls, f"font-size:{size}px;font-weight:{weight}")
    def tag(self, i, x, y, text): return self.box(i, x, y, f"<i></i><span>{bidi(text)}</span>", "tag")
    def art(self, what, size=420, ink=False):
        """an icon name -> a lit tile; "ball:icon" -> a ball; "cal:22" -> a calendar page; a file -> the picture; anything else is taken as ready HTML"""
        if what in ICON: return f'<div class="tile f{" ink" if ink else ""}" style="width:{size}px;height:{size}px">{icon(what, round(size * .56), w=1.35)}</div>'
        if what.startswith("cal:"): return f'<div class="tile" style="width:{size}px;height:{size}px;background:#fff;overflow:hidden;position:relative"><div style="height:{size * .25:.0f}px;background:linear-gradient(180deg,{self.C["main"]},{self.C["dark"]})"></div><div class="f" style="height:{size * .75:.0f}px;font-size:{size * .46:.0f}px;font-weight:700;color:{self.C["black"]};line-height:1">{bidi(what[4:])}</div></div>'
        if what.startswith("ball:"): n = what[5:]; return f'<div class="ball f" style="width:{size}px;height:{size}px">{icon(n, round(size * .5), w=1.4) if n else ""}</div>'
        if re.search(r"\.(png|jpe?g|webp)$", what, re.I): return f'<img src="{self._file(what)}" style="display:block;width:{size}px;height:auto">'
        return what

    def _file(self, f):
        """copies the user's file into the project"""
        import shutil
        f = os.path.expanduser(f); f = f if os.path.isabs(f) else os.path.join(self.P, f); d = os.path.join(self.P, "assets", "broll"); os.makedirs(d, exist_ok=True); o = os.path.join(d, os.path.basename(f))
        if os.path.realpath(o) != os.path.realpath(f): shutil.copy(f, o)
        return "assets/broll/" + os.path.basename(f)

    # ---- scenes: ideas drawn
    def bars(self, t0, t1, items, at=None, drop=None, tone="light", title=None, **k):
        """[(name, 0..1, "value"), ...] two or three columns that fill. drop=(index, when, new height, "new value"): that column falls and turns grey"""
        n = len(items); w, x0 = (230, 540 - (n - 1) * 165) if n < 4 else (170, 540 - (n - 1) * 115); step = 330 if n < 4 else 230; h, top, bot = [], 380, 990; s = self.page(t0, t1, "@@", "bars", tone, **k); at = at or [self.t(t0) + .35 + .35 * i for i in range(n)]; R = range(n)
        for i, (nm, v, val) in enumerate(items):
            x = x0 + step * (n - 1 - i if self.ar else i); a = self.t(at[i]); y = lambda q: -(bot - top) * q
            h.append(f'<div class="ab" style="left:{x - w / 2}px;top:{top}px;width:{w}px;height:{bot - top}px;border-radius:{w * .2}px;background:var(--trk);overflow:hidden"><div id="{s}b{i}" class="ab" style="left:0;right:0;bottom:0;height:0;border-radius:{w * .2}px;background:linear-gradient(180deg,{self.C["bright"]},{self.C["main"]} 55%,{self.C["dark"]})"></div></div>' + self.tag(f"{s}t{i}", x, bot, val) + self.label(f"{s}n{i}", x, bot + 52, nm, 44))
            self.ft(f"#{s}b{i}", {"height": 0}, {"height": (bot - top) * v, "duration": 1.0, "ease": "power2.out"}, a); self.ft(f"#{s}t{i}", {"opacity": 0, "y": 0}, {"opacity": 1, "y": y(v), "duration": 1.0, "ease": "power2.out"}, a); self.vis.append(a); self.sfx("swipe", a, f"column {nm}", db=-3)
        if drop:
            i, t, v2, val = drop; t = self.t(t); v = items[i][1]; self.tween(f"#{s}b{i}", {"height": (bot - top) * v, "filter": "grayscale(0)"}, {"height": (bot - top) * v2, "filter": "grayscale(1)", "duration": .6, "ease": "power3.inOut"}, t); self.tween(f"#{s}t{i}", {"y": -(bot - top) * v}, {"y": -(bot - top) * v2, "duration": .6, "ease": "power3.inOut"}, t); self.js(f'tl.set("#{s}t{i} span",{{textContent:{json.dumps(val, ensure_ascii=False)}}},{t + .3:.3f});'); self.vis.append(t); self.sfx("rewind", t, "the column falls", db=-6)
        if title: h.append(self.label(f"{s}h", 540, 300, title, 54, 700))
        self._fill(s, "".join(h)); return s

    def _fill(self, s, inner): i = next(i for i, x in enumerate(self.html) if f'id="{s}"' in x); self.html[i] = self.html[i].replace(s + s, inner.replace("@", s))

    def merge(self, t0, t1, a, b, result, at=None, meet=None, tone="dark", **k):
        """two things become one. a, b, result: (icon or None, name)"""
        s = self.page(t0, t1, "@@", "two become one", tone, **k); t0_, m = self.t(t0), self.t(meet) if meet is not None else self.t(t0) + 1.4; at = [self.t(x) for x in at] if at else [t0_ + .25, t0_ + .6]; h = []
        for i, ((ic, nm), x, dx) in enumerate(((a, 335 if not self.ar else 745, 205 if not self.ar else -205), (b, 745 if not self.ar else 335, -205 if not self.ar else 205))):
            h.append(self.box(f"{s}c{i}", x, 680, (icon(ic, 130, w=1.4) if ic else ""), "ball f", f"width:350px;height:350px;box-shadow:0 0 110px {rgba(self.C['bright'], .5)},inset 0 -14px 40px {rgba(self.C['black'], .4)}") + self.label(f"{s}l{i}", x, 925, nm, 50)); self.come(f"#{s}c{i}", at[i], "pop", "pop", nm); self.come(f"#{s}l{i}", at[i] + .08, "rise", None)
            self.tween(f"#{s}c{i}", {"x": 0, "opacity": 1}, {"x": dx, "opacity": .0, "duration": .42, "ease": "power3.in"}, m - .3); self.tween(f"#{s}l{i}", {"opacity": 1}, {"opacity": 0, "duration": .16, "ease": "none"}, m - .3)
        h.append(self.box(f"{s}r", 540, 680, (icon(result[0], 210, w=1.3) if result[0] else ""), "ball f", f"width:500px;height:500px;box-shadow:0 0 190px {rgba(self.C['bright'], .75)},inset 0 -20px 60px {rgba(self.C['black'], .4)}") + self.label(f"{s}rl", 540, 1000, result[1], 64, 700)); self.come(f"#{s}r", m + .06, "pop", "shimmer", "they become one", d=.44, db=-5); self.come(f"#{s}rl", m + .16, "rise", None); self._fill(s, "".join(h)); return s

    def levels(self, t0, t1, balls, line=None, y=640, breaks=None, tone="accent", **k):
        """balls that rise on trails of light. balls: [(icon, name, height on screen 1000 (low) .. 330 (high), when), ...]. line: the text on the dotted line they must cross; breaks: when it snaps"""
        s = self.page(t0, t1, "@@", "levels", tone, **k); n = len(balls); h, tr = [], ""; b = self.t(breaks) if breaks is not None else None
        for i, (ic, nm, yy, t) in enumerate(balls):
            t = self.t(t); x = 540 + (i - (n - 1) / 2) * min(300, 780 / max(1, n - 1) if n > 1 else 0) * (-1 if self.ar else 1); h.append(f'<div id="{s}t{i}" class="ab" style="left:{x - 46}px;top:{yy}px;width:92px;height:{1960 - yy}px;transform-origin:50% 100%;background:linear-gradient(180deg,{rgba(self.C["bright"], .75)},transparent 62%);-webkit-mask-image:linear-gradient(90deg,transparent,#000 40%,#000 60%,transparent);mask-image:linear-gradient(90deg,transparent,#000 40%,#000 60%,transparent)"></div>' + self.box(f"{s}b{i}", x, yy, icon(ic, 92, w=1.5) if ic in ICON else f'<span class="t" style="color:#fff;font-weight:700;font-size:62px">{bidi(ic)}</span>', "ball f", "width:184px;height:184px") + (self.label(f"{s}n{i}", x, yy + 138, nm, 40) if nm else ""))
            self.ft(f"#{s}t{i}", {"opacity": 0, "scaleY": .2}, {"opacity": 1, "scaleY": 1, "duration": .6, "ease": "power3.out"}, t); self.ft(f"#{s}b{i}", {"opacity": 0, "y": 160}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power3.out"}, t); nm and self.come(f"#{s}n{i}", t + .4, "fade", None, d=.2); self.vis.append(t); self.sfx("whoosh-fast", t, f"{nm or ic} rises", db=-5)
        if line:
            for i, (x1, x2) in enumerate(((60, 540), (540, 1020))): h.append(f'<div id="{s}d{i}" class="ab" style="left:{x1}px;top:{y}px;width:{x2 - x1}px;height:0;border-top:5px dashed var(--ink);transform-origin:{"0%" if i == 0 else "100%"} 0"></div>')
            h.append(self.tag(f"{s}dl", 540, y, line))
            if b is not None:
                for i, r in enumerate((13, -13)): self.tween(f"#{s}d{i}", {"rotation": 0, "opacity": 1}, {"rotation": r, "opacity": .25, "duration": .5, "ease": "power3.out"}, b)
                self.tween(f"#{s}dl", {"y": 0, "rotation": 0, "opacity": 1}, {"y": 110, "rotation": -4, "opacity": 0, "duration": .6, "ease": "power1.in"}, b); self.vis.append(b); self.sfx("impact", b, "the line breaks", db=-5)
        self._fill(s, "".join(h)); return s

    def orbs(self, t0, t1, items, tone="dark", **k):
        """a cascade of balls with names, for a list. items: [(icon, name, when), ...] (2 to 5)"""
        s = self.page(t0, t1, "@@", "list", tone, **k); n = len(items); h, y0, st = [], 700 - (n - 1) * min(230, 640 / max(1, n - 1)) / 2 if n > 1 else 700, min(230, 640 / max(1, n - 1)); sz = 178 if n < 5 else 140
        for i, (ic, nm, t) in enumerate(items):
            left = (i % 2 == 0) != self.ar; x = 330 if left else 750; y = y0 + i * st; t = self.t(t); tx = x + (sz / 2 + 34) * (1 if left else -1); h.append(self.box(f"{s}o{i}", x, y, icon(ic, round(sz * .5), w=1.5), "ball f", f"width:{sz}px;height:{sz}px") + f'<div class="ab" style="{"left" if left else "right"}:{tx if left else W - tx}px;top:{y - 40}px"><div id="{s}n{i}" class="t" style="font-size:56px;font-weight:600">{bidi(nm)}</div></div>')
            self.come(f"#{s}o{i}", t, "drop", "pop", nm); self.come(f"#{s}n{i}", t + .1, "side", None, d=.28)
        self._fill(s, "".join(h)); return s

    def number(self, t0, t1, value, unit="", at=None, start=0, sub=None, tone="light", ring=None, d=.9, **k):
        """one number that counts up inside a ring. ring: 0..1 how much of it fills (default all)"""
        s = self.page(t0, t1, "@@", f"number {value}", tone, **k); a = self.t(at) if at is not None else self.t(t0) + .3; r = 330 if ring is None else ring; f = 1 if ring is None else ring
        h = self.svg(f'<circle cx="540" cy="690" r="318" stroke="var(--trk)" stroke-width="34"/><circle id="@r" cx="540" cy="690" r="318" stroke="url(#@g)" stroke-width="34" stroke-linecap="round" pathLength="1" stroke-dasharray="1" transform="rotate(-90 540 690)"/>') + self.box(f"{s}v", 540, 660, f'<span id="{s}x">{start}</span>', "t", "font-size:300px;font-weight:700;line-height:1;direction:ltr") + (self.label(f"{s}u", 540, 838, unit, 72, 300) if unit else "") + (self.label(f"{s}s", 540, 1080, sub, 46, 400) if sub else "")
        self.ft(f"#{s}r", {"strokeDashoffset": 1}, {"strokeDashoffset": 1 - f, "duration": d, "ease": "power2.out"}, a); self.js(f'tl.fromTo("#{s}x",{{textContent:{start}}},{{textContent:{value},duration:{d},ease:"power2.out",snap:{{textContent:1}},immediateRender:false}},{a:.3f});'); self.vis += [a, a + d]; self.sfx("data", a, "the number counts", db=-5, maxlen=d + .1); self.sfx("notify", a + d, f"{value} lands", db=-6); self._fill(s, h); return s

    def timeline(self, t0, t1, marks, at, travel=None, tone="dark", **k):
        """years on a line. marks: [(name, note or None), ...] from old to new; at: when the light reaches each one"""
        s = self.page(t0, t1, "@@", "timeline", tone, **k); n = len(marks); xs = [170 + i * (740 / (n - 1)) for i in range(n)]; xs = xs[::-1] if self.ar else xs; y = 700; at = [self.t(x) for x in at]
        h = self.svg(f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="var(--trk)" stroke-width="12" stroke-linecap="round"/><path id="@p" d="M{xs[0]} {y}H{xs[-1]}" stroke="url(#@z)" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'.replace("url(#@z)", self.C["bright"]))
        for i, (nm, note) in enumerate(marks):
            big = i in (0, n - 1); h += self.box(f"{s}m{i}", xs[i], y, "", "ball", f"width:{74 if big else 46}px;height:{74 if big else 46}px;box-shadow:0 0 70px {rgba(self.C['bright'], .8)}") + self.label(f"{s}n{i}", min(max(xs[i], 230), 850), y - 118, nm, 74 if big else 48, 700) + (self.label(f"{s}o{i}", min(max(xs[i], 250), 830), y + 104, note, 42, 400) if note else "")
            self.come(f"#{s}m{i}", at[i], "pop", "pop", nm); self.come(f"#{s}n{i}", at[i] + .05, "rise", None); note and self.come(f"#{s}o{i}", at[i] + .15, "rise", None)
            if i: a = at[i - 1] + .2; self.tween(f"#{s}p", {"strokeDashoffset": 1 - (i - 1) / (n - 1)}, {"strokeDashoffset": 1 - i / (n - 1), "duration": max(.2, at[i] - a), "ease": "power1.inOut"}, a)
        self._fill(s, h); return s

    def graph(self, t0, t1, points, at=None, end=None, title=None, tone="light", d=1.1, **k):
        """a line that draws itself. points: heights 0..1 (no invented numbers on it); end: the tag on its last point"""
        s = self.page(t0, t1, "@@", "graph", tone, **k); a = self.t(at) if at is not None else self.t(t0) + .3; P = [(140 + i * 740 / (len(points) - 1), 1010 - 560 * v) for i, v in enumerate(points)]; p = f"M{P[0][0]:.0f} {P[0][1]:.0f}"
        for (x1, y1), (x2, y2) in zip(P, P[1:]): m = (x1 + x2) / 2; p += f"C{m:.0f} {y1:.0f} {m:.0f} {y2:.0f} {x2:.0f} {y2:.0f}"
        x, y = P[-1]; h = self.svg("".join(f'<path d="M120 {1030 - i * 145}H930" stroke="var(--trk)" stroke-width="3"/>' for i in range(5)) + f'<path id="@a" d="{p}V1030H{P[0][0]:.0f}Z" fill="url(#@f)"/><path id="@p" d="{p}" stroke="{self.C["main"]}" stroke-width="14" stroke-linecap="round" pathLength="1" stroke-dasharray="1"/>') + self.box(f"{s}e", x, y, "", "ball", "width:54px;height:54px") + (self.tag(f"{s}g", min(x, 800), y - 80, end) if end else "") + (self.label(f"{s}h", 540, 300, title, 54, 700) if title else "")
        self.draw(f"#{s}p", a, d, "swipe", "the line draws"); self.ft(f"#{s}a", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "none"}, a + d * .7); self.come(f"#{s}e", a + d - .08, "pop", None); end and self.come(f"#{s}g", a + d, "pop", "notify", end, db=-6); self._fill(s, h); return s

    # ---- scenes: things shown
    def obj(self, t0, t1, art, name=None, at=None, tone="light", size=430, how="drop", extra=(), y=680, ink=False, sound="pop", **k):
        """one object in the middle with its shadow. art: an icon name, "ball:icon", or a picture with a clear background. extra: [(text, x, y, when), ...] tags around it"""
        s = self.page(t0, t1, "@@", name or "object", tone, **k); a = self.t(at) if at is not None else self.t(t0) + .02; h = f'<div id="{s}sh" class="ab" style="left:{540 - size * .46}px;top:{y + size * .56}px;width:{size * .92}px;height:{size * .17}px;border-radius:50%;background:{rgba(self.C["black"], .42)};filter:blur(24px)"></div>' + self.box(f"{s}o", 540, y, self.art(art, size, ink)) + (self.label(f"{s}n", 540, y + size * .5 + 130, name, 58, 700) if name else "")
        self.ft(f"#{s}sh", {"opacity": 0, "scale": .9}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, a); self.come(f"#{s}o", a, how, sound, name or "object"); name and self.come(f"#{s}n", a + .12, "rise", None)
        for i, (tx, x, yy, t) in enumerate(extra): h += self.tag(f"{s}x{i}", x, yy, tx); self.come(f"#{s}x{i}", self.t(t), "pop", "click", tx)
        self._fill(s, h); return s

    def pair(self, t0, t1, a, b, at, strike=None, tone="light", size=300, **k):
        """two things next to each other. a, b: (art, name). at: [when, when]. strike=(0 or 1, when), or a list of them: crossed out and grey"""
        s = self.page(t0, t1, "@@", "two things", tone, **k); h = ""; xs = (745, 335) if self.ar else (335, 745)
        for i, ((ar, nm), x) in enumerate(zip((a, b), xs)):
            h += f'<div class="ab c" style="left:{x}px;top:{650 + (50 if i else -50)}px"><div id="{s}i{i}" class="f" style="flex-direction:column;gap:40px;position:relative">{self.art(ar, size)}<div class="t" style="font-size:50px;font-weight:600">{bidi(nm)}</div><svg class="ab" style="left:50%;top:{size / 2}px;margin:-{size * .6}px 0 0 -{size * .6}px" width="{size * 1.2}" height="{size * 1.2}" viewBox="0 0 100 100" fill="none"><path id="{s}k{i}" d="M8 92 92 8" stroke="{self.C["black"] if tone == "light" else "#fff"}" stroke-width="5" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></div></div>'; self.come(f"#{s}i{i}", self.t(at[i]), "pop", "pop", nm)
        for i, t in ([strike] if strike and not isinstance(strike[0], (tuple, list)) else strike or []): t = self.t(t); self.draw(f"#{s}k{i}", t, .26, "marker", "crossed out"); self.tween(f"#{s}i{i}", {"filter": "grayscale(0) opacity(1)"}, {"filter": "grayscale(1) opacity(.55)", "duration": .3, "ease": "none"}, t + .1)
        self._fill(s, h); return s

    def photo(self, t0, t1, file, name=None, tone="light", w=700, tilt=-3, **k):
        """a picture as a print with a white edge on a designed page"""
        s = self.page(t0, t1, "@@", name or "photo", tone, **k); a = self.t(t0) + .05; h = self.box(f"{s}p", 540, 690, f'<img src="{self._file(file)}" style="display:block;width:{w}px;max-height:760px;object-fit:cover;border:8px solid #fff;border-radius:14px;box-shadow:0 40px 80px {rgba(self.C["black"], .45)};transform:rotate({tilt}deg)">') + (self.tag(f"{s}n", 540, 1085, name) if name else ""); self.come(f"#{s}p", a, "rise", "camera", "photo", db=-7); name and self.come(f"#{s}n", a + .25, "pop", "click", name); self._fill(s, h); return s

    def person(self, t0, t1, still, tags=(), tone="light", **k):
        """the speaker cut out of the shot, on a page. still: the second of the clip to cut out (hands visible, mouth closed). tags: [(text, x, y, when), ...]"""
        s = self.page(t0, t1, "@@", "speaker on a page", tone, cap=k.pop("cap", 1350), **k); f = self._cut(self.t(still)); hd = next((z["head"] for z in self.shots if z["t0"] <= self.t(still) < z["t1"] and z["head"]), None); chin = min(1300, hd[3]) if hd else 1130; h = f'<div class="ab c" style="left:540px;top:640px"><div id="{s}d" class="ball" style="width:900px;height:900px;opacity:.9"></div></div><div id="{s}p" class="ab" style="inset:0;-webkit-mask-image:linear-gradient(#000 {chin}px,transparent {chin + 230}px);mask-image:linear-gradient(#000 {chin}px,transparent {chin + 230}px)"><img src="{f}" style="width:100%;height:100%;display:block;filter:drop-shadow(0 0 1px #fff) drop-shadow(0 24px 40px {rgba(self.C["black"], .4)})"></div>'
        self.come(f"#{s}d", self.t(t0), "pop", None); self.ft(f"#{s}p", {"y": 32, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .45, "ease": "power2.out"}, self.t(t0)); self.sfx("camera", self.t(t0) + .1, "cut-out", db=-9)
        for i, (tx, xx, yy, t) in enumerate(tags): h += self.tag(f"{s}x{i}", xx, yy, tx); self.come(f"#{s}x{i}", self.t(t), "pop", "click", tx)
        self._fill(s, h); return s

    def _cut(self, t):
        t = round(t, 2); o = os.path.join(self.P, "assets", f"person-{t:.2f}.png"); py = os.path.join(os.environ.get("MATTE_VENV", ""), "bin", "python")
        if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(self.plate_src):
            if not os.path.exists(py): raise BuildError("the cut-out tool is missing: studio/run 'bash $S/scripts/setup_matte.sh'")
            tmp = os.path.join(self.P, "build", "person.webm"); r = subprocess.run([py, os.path.join(SKILL, "scripts", "matte.py"), os.path.realpath(self.plate_src), "-o", tmp, "--model", "birefnet-general-lite", "--pad", "0", "--ranges", f"{t}-{t + .1}"], capture_output=True, text=True)
            if r.returncode: raise BuildError("cut-out failed: " + r.stderr[-400:])
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-ss", f"{t + .03:.3f}", "-i", tmp, "-frames:v", "1", o], check=True)
        return "assets/" + os.path.basename(o)

    def broll(self, t0, t1, file, start=0.0, select=None, arrow=None, ring=None, side=None, line=None, enter="zoom", fy=.5, shade=True, **k):
        """a full-screen picture or video (the user's own, or picked with the skill's B-roll tools). On it, in the picture's 1080 x 1920:
        select=(x, y, w, h, when): corner brackets lock on it. arrow=(text, x, y, tx, ty, when): a hand-bent arrow from the text to the target. ring=(cx, cy, r, when). side=(text, x, y, when). line=[(x, y), ...]"""
        a, b = self.g(t0), self.g(t1); vid = not re.search(r"\.(png|jpe?g|webp)$", file, re.I); n = self._n + 1
        if vid:
            src = os.path.expanduser(file) if os.path.isabs(os.path.expanduser(file)) else os.path.join(self.P, file); o = os.path.join(self.P, "assets", "broll", f"b{n}-{os.path.splitext(os.path.basename(src))[0]}.mp4"); os.makedirs(os.path.dirname(o), exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-i", src, "-t", f"{b - a + .2:.2f}", "-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)/2:(ih-oh)*{fy},fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", "30", o], check=True)
            m = f'<video id="v{n}" src="assets/broll/{os.path.basename(o)}" muted playsinline data-start="{a:.6f}" data-duration="{b - a:.6f}" data-track-index="{2 + n}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>'
        else: m = f'<img src="{self._file(file)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% {fy * 100}%">'
        s = self.page(t0, t1, "@@", "B-roll", "none", enter=enter, blobs=False, push=1.03, **k); L = lambda d, i: f'<path id="{s}{i}" d="{d}" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" style="filter:drop-shadow(0 3px 10px rgba(0,0,0,.5))"/>'; v = ""; h = ""
        if select:
            x, y, w, q, t = select; e = 46; t = self.t(t); v += f'<g id="{s}q" style="transform-origin:{x + w / 2}px {y + q / 2}px">' + "".join(f'<path d="{d}" stroke="#fff" stroke-width="7" stroke-linecap="round"/>' for d in (f"M{x} {y + e}V{y}H{x + e}", f"M{x + w - e} {y}H{x + w}V{y + e}", f"M{x + w} {y + q - e}V{y + q}H{x + w - e}", f"M{x + e} {y + q}H{x}V{y + q - e}")) + "</g>"
            self.ft(f"#{s}q", {"opacity": 0, "scale": 1.06}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "power2.out"}, t); self.vis.append(t); self.sfx("focus", t, "brackets lock", db=-5)
        if arrow:
            tx, x, y, x2, y2, t = arrow; t = self.t(t); mx, my = (x + x2) / 2 + (y2 - y) * .28, (y + y2) / 2 - (x2 - x) * .28; an = math.atan2(y2 - my, x2 - mx); v += L(f"M{x} {y}Q{mx:.0f} {my:.0f} {x2} {y2}", "a") + L("M{:.0f} {:.0f}L{} {}L{:.0f} {:.0f}".format(x2 - 44 * math.cos(an - .5), y2 - 44 * math.sin(an - .5), x2, y2, x2 - 44 * math.cos(an + .5), y2 - 44 * math.sin(an + .5)), "h"); h += self.label(f"{s}al", x, y + (-46 if y2 > y else 46), tx, 54, 700); self.come(f"#{s}al", t, "rise", None); self.draw(f"#{s}a", t + .08, .4, "marker", "arrow"); self.draw(f"#{s}h", t + .42, .14, None)
        if ring: cx, cy, r, t = ring; v += L(f"M{cx} {cy - r}A{r} {r} 0 1 1 {cx - 1} {cy - r}", "r"); self.draw(f"#{s}r", self.t(t), .6, "swipe", "ring")
        if line: v += L("M" + "L".join(f"{x} {y}" for x, y in line), "l"); self.draw(f"#{s}l", a + .2, b - a - .3, "swipe", "line")
        if side: tx, x, y, t = side; h += self.label(f"{s}sd", x, y, tx, 64, 700); self.come(f"#{s}sd", self.t(t), "rise", "click", tx)
        g = f'<div class="ab" style="inset:0;background:linear-gradient(180deg,transparent 50%,{rgba(self.C["black"], .82)})"></div>' if shade else ""; self._fill(s, f'<div class="ab" style="inset:0;color:#fff;--ink:#fff">{m}{g}{self.svg(v)}{h}</div>'); return s

    def quick(self, t0, t1, files, at=None):
        """a list as fast full-screen cuts, one picture per word (.7 to 1 s each)"""
        a, b = self.g(t0), self.g(t1); c = [a] + [self.g(x) for x in (at or [a + (b - a) * (i + 1) / len(files) for i in range(len(files) - 1)])] + [b]
        for i, f in enumerate(files): self.broll(c[i], c[i + 1], f, enter="zoom" if i == 0 else "cut"); i and self.sfx("camera", c[i], "cut", db=-8)

    def statement(self, t0, t1, tone="accent", **k): return self.page(t0, t1, "", "words on a page", tone, cap=k.pop("cap", 760), **k)

    # ---- names
    def strap(self, who, t0, t1, side=None):
        """the name card: name, a line that draws, role. Host at the bottom left, guest at the bottom right"""
        p = self.people.get(who, {}); t0, t1 = self.t(t0), self.t(t1); i = f"nm{who}{int(t0 * 10)}"; side = side or ("right" if p.get("part") == "guest" else "left")
        if not p.get("name"): self.notes.append(f"  NO NAME for {who}: fill in projects/<episode>/people.json and cut again"); return
        self.add_html(f'<div id="{i}" class="strap" style="{"left:78px;text-align:left" if side == "left" else "right:150px;text-align:right"}"><b id="{i}b" dir="auto">{bidi(p["name"])}</b><u id="{i}u" style="transform-origin:{"0" if side == "left" else "100%"} 50%"></u><span id="{i}s" dir="auto">{bidi(p.get("role", ""))}</span></div>')
        self.show(f"#{i}", t0); self.ft(f"#{i}u", {"scaleX": 0}, {"scaleX": 1, "duration": .45, "ease": "power3.inOut"}, t0); self.ft(f"#{i}b", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .35, "ease": "power3.out"}, t0 + .16); self.ft(f"#{i}s", {"opacity": 0, "y": -12}, {"opacity": 1, "y": 0, "duration": .35, "ease": "power3.out"}, t0 + .24)
        self.tween(f"#{i}", {"opacity": 1}, {"opacity": 0, "duration": .2, "ease": "none"}, t1 - .2); self.vis.append(t0); self.sfx("notify", t0 + .1, f"name card {p['name']}", db=-7); self._straps = (self._straps or []) + [(t0, t1)]; self.beat(i, "name", t0, t1, p["name"], [t0 + 1])

    def names(self, hold=3.4):
        """a card the first time each person is on screen, in a shot of their own"""
        seen = set()
        for s in self.shots:
            free = []
            for a, b, k, q in self._parts():                                   # the card may stay over a change of angle on the same person
                if k != "face" or q["who"] != s["who"] or q["mode"] == "wide": continue
                if free and abs(free[-1][1] - a) < .02: free[-1][1] = b
                else: free.append([a, b])
            free = [x for x in free if x[1] - x[0] > 1.6]
            if s["who"] and s["mode"] != "wide" and s["who"] not in seen and free: a, b = free[0]; seen.add(s["who"]); self.strap(s["who"], a + .3, min(b, a + .3 + hold))
        self._straps = self._straps or []

    # ---- the whole clip as a row of parts: the face (one part per shot) or a scene
    def _parts(self):
        S = sorted(self.scenes, key=lambda s: s["t0"]); out, t = [], 0.0; sh = lambda a, b: [(max(a, s["t0"]), min(b, s["t1"]) if s is not self.shots[-1] else b, "face", s) for s in self.shots if min(b, s["t1"] if s is not self.shots[-1] else b) - max(a, s["t0"]) > .02]
        for p, q in zip(S, S[1:]):
            if q["t0"] < p["t1"] - .02: raise BuildError(f"two scenes at once: {p['label']} ends at {p['t1']}, {q['label']} starts at {q['t0']}")
        for s in S: out += sh(t, s["t0"]); out.append((s["t0"], s["t1"], "scene", s)); t = s["t1"]
        return [p for p in out + sh(t, self.T) if p[1] - p[0] > .001]

    def _leave(self):
        """a page fades out over the face; when another page follows, it stays until the new one has covered it"""
        for s in self.scenes:
            over = any(q is not s and q["enter"] != "cut" and abs(q["t0"] - s["t1"]) < .02 for q in self.scenes)
            if s["t1"] < self.TV - .02: self.st(f"#{s['id']}", {"opacity": 0}, s["t1"] + .24) if over else self.tween(f"#{s['id']}", {"opacity": 1}, {"opacity": 0, "duration": .16, "ease": "none"}, s["t1"])

    def _sheets(self):
        """full movement: a page comes up over the face as a sheet and lifts off again; a page after a page pushes the last one away, or goes into it"""
        F, S, end = self.fx, sorted(self.scenes, key=lambda s: s["t0"]), self.TV - .02; run = []
        for n, s in enumerate(S):
            p, sid, t0, t1 = F.pages[s["id"]], s["id"], s["t0"], s["t1"]; r, w = f"#{sid}", f"#{sid}w"; near = lambda q, a, b: q is not None and abs(q[a] - b) < .05
            old = S[n - 1] if n and near(S[n - 1], "t1", t0) else None; new = S[n + 1] if n + 1 < len(S) and near(S[n + 1], "t0", t1) else None; own = p["in"] == "own"
            v = "none" if own or t0 < .05 else p["via"] or ("push" if old else "rise"); a = t0 - .05; z = p["z"]; g = F.sgn
            F.init(r, opacity=0) if t0 > .02 else None
            if own: self.ft(r, {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "none"}, t0)
            elif v == "none": F.put(r, t0, opacity=1)
            elif v == "fade": F.mv(r, a, .2, "cruise", new=False, opacity=1)
            elif v in ("dive", "back"):
                k = .5 if v == "dive" else 1.7; self.base.append(f'gsap.set("{w}", {{"scale": {k * z:g}}});'); F.S.setdefault(w, {})["scale"] = k * z; F.mv(r, a, .12, "cruise", new=False, opacity=1); F.mv(w, a, .42, "softLand", new=False, scale=z)
                if old: F.mv(f"#{old['id']}w", t0 - .17, .2, "accelExit", new=False, scale=2.1 if v == "dive" else .5)
            else:
                x = {"push": {"x": 1130 * g}, "rise": {"y": 1980}, "fall": {"y": -1980}}[v]; k = next(iter(x)); F.init(r, opacity=0, **x); F.put(r, a, opacity=1); F.mv(r, a, .42, "whip", new=False, **{k: 0}); under = f"#{old['id']}" if old else "#win"
                lag = {"push": {"x": 150 * g}, "rise": {"y": 190}, "fall": {"y": -190}}[v]; F.init(w, **lag, **({"scale": z} if z != 1 else {})); F.mv(w, a + .04, .52, "softLand", new=False, **{k: 0})      # what is on the sheet arrives a moment after it
                F.raw(under, {k: 0}, {k: round(-x[k] * .2), "duration": .42, "ease": "whip"}, a); F.put(under, a + .5, **{k: 0}) if not old else None
            if v not in ("none", "fade"): self.sfx(p["sound"] or F.SOUND[v], t0, f"{p['label']}: " + ("comes up" if v == "rise" else "the next page"), db=-1); run.append((t0, v))
            if p["drift"] and t1 - t0 > 1.2: F.mv(w, t0 + .5, t1 - t0 - .5 - (.2 if new and F.pages[new["id"]]["via"] in ("dive", "back") else 0), "cruise", new=False, scale=round(z * MO.DRIFT, 4))
            if t1 >= end: continue
            if new: F.put(r, t1 + .44, opacity=0)
            else: F.mv(r, t1 - .1, .4, "whip", new=False, y=-2060); F.put(r, t1 + .32, opacity=0)
        for (_, a), (_, b), (_, c), (t, d) in zip(run, run[1:], run[2:], run[3:]):
            if a == b == c == d != "rise": self.notes.append(f"  FOUR TIMES THE SAME CHANGE: '{d}' again at {t:.1f} s. Say what the picture does: via='dive' (into it), 'back' (the whole), 'rise', 'fall'")

    def _camera(self, parts):
        """every return to the face and every change of angle: the shot settles by a few percent, in focus, pushes in a little and comes to rest"""
        for i, (a, b, k, s) in enumerate(parts):
            if k != "face": continue
            if self.fx.full:                                         # it lands from closer by and goes on, slowly, until the next change
                first, back = a < .02, i and parts[i - 1][2] == "scene"; z = 1.05 if first else 1.13 if back else 1.07; u = a - .1 if back else a; e = min(.5, (b - a) * .6); far = 1 + min(.06, .011 * (b - a))
                self.fx.raw("#cam", {"scale": z}, {"scale": 1.0, "duration": e, "ease": "softLand"}, u); self.fx.raw("#cam", {"scale": 1.0}, {"scale": round(far, 4), "duration": max(.05, b - u - e), "ease": "cruise"}, u + e)
                if not first: self.vis.append(a); self.sfx("whoosh-soft", a, "back to the face" if back else "new angle", db=-2 if back else -5)
                continue
            first = a < .02; e = min(.5 if first else ENTER, (b - a) * .7); z = 1.03; end = 1 + min(.025, .006 * (b - a)); self.tween("#cam", {"scale": z}, {"scale": 1.0, "duration": e, "ease": "power2.out"}, a); self.tween("#cam", {"scale": 1.0}, {"scale": end, "duration": max(.05, (b - a - e) * .7), "ease": "sine.inOut"}, a + e)
            if not first: self.vis.append(a); self.sfx("whoosh-soft", a, "back to the face" if parts[i - 1][2] == "scene" else "new angle", db=-3 if parts[i - 1][2] == "scene" else -6)
        self.sfx("whoosh-soft", 0, "opening", db=-6)

    def plate_html(self, z=2):
        s = next((s for s in self.shots if s["head"]), None); y = round((s["head"][1] + s["head"][3]) / 2) if s else 700
        return (f'<div id="win" style="position:absolute;inset:0;overflow:hidden;z-index:{z};background:{self.C["black"]}"><div id="cam" style="position:absolute;inset:0;transform-origin:540px {min(900, y)}px"><video id="plate" src="{self.held_plate()}" muted playsinline data-start="0" data-duration="{self.T:.3f}" data-track-index="0" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video></div></div><div id="shade"></div>')

    # ---- captions
    STOP = set("في من على الى إلى هاد هادي ديال اللي لي ولا او أو ان أن باش كان كانت كانو هي هو يعني حيت غير واحد شي كل كاع داكشي وهادشي هادشي the and that this with from have they were what when your you for are was not but just very".split())

    def draft(self):
        """a first version of the caption script from the words alone, one phrase per line, in build/caps.txt"""
        o = []
        for g in self.groups(max_words=7 if self.ar else 8, max_chars=38, breaks=[p[0] for p in self._parts()]):
            sc = [(len(w["n"]) + (5 if re.search(r"[A-Za-z0-9]", w["raw"]) else 0) - (20 if w["raw"].strip(".,،؟?!") in self.STOP else 0) + .1 * i, i) for i, w in enumerate(g)]; k = max(sc)[1]; o.append(" ".join(f"*{w['raw']}*" if i == k else w["raw"] for i, w in enumerate(g)))
        open(os.path.join(self.P, "build", "caps.txt"), "w").write("\n".join(o) + "\n"); return o

    def caps(self, lines=None, y=CAPY, size=1.0):
        """the caption script. Every spoken word must be in it, in order; the spelling here is what is shown"""
        self._caps = (lines, y, size)

    def _parse(self, lines):
        T = []
        for pi, l in enumerate(lines):
            m, br = None, False
            for tok in l.split():
                if tok == "/": br = True; continue
                opened = tok[0] if tok[0] in "*+[~" and len(tok) > 1 and m is None else None
                if opened: m = opened; tok = tok[1:]
                st = m or "t"
                if m and tok and tok.rstrip(".,،؟?!").endswith({"[": "]"}.get(m, m)): e = {"[": "]"}.get(m, m); j = tok.rindex(e); tok = tok[:j] + tok[j + 1:]; m = None
                T.append({"x": tok, "k": st, "p": pi, "br": br}); br = False
        W_ = self.words
        for i in range(max(len(T), len(W_))):
            a, b = T[i]["x"] if i < len(T) else None, W_[i]["raw"] if i < len(W_) else None; same = lambda p, q: p and q and (FR.norm(p) == FR.norm(q) or __import__("difflib").SequenceMatcher(None, FR.norm(p), FR.norm(q)).ratio() > .45)
            if len(T) != len(W_) and not same(a, b): raise BuildError(f"captions: {len(T)} words in the script, {len(W_)} spoken. First difference at word {i + 1}: script {' '.join(x['x'] for x in T[max(0, i - 2):i + 3])!r}, spoken {' '.join(x['raw'] for x in W_[max(0, i - 2):i + 3])!r} ({W_[min(i, len(W_) - 1)]['s']:.2f} s)")
            if a is None or b is None: break
            T[i].update(s=W_[i]["s"], e=W_[i]["e"])
        return T

    def _captions(self, parts):
        lines, y0, size = self._caps or (None, CAPY, 1.0)
        if lines is None: lines = self.draft(); self.notes.append("  CAPTIONS ARE AUTOMATIC: choose the special words yourself (build/caps.txt has the script to start from)")
        T = self._parse(lines); part = lambda t: next((i for i, p in enumerate(parts) if p[0] - .02 <= t < p[1] - .02), len(parts) - 1); scene_of = lambda i: i if parts[i][2] == "scene" else -1; G_ = []
        for w in T:
            if w["k"] == "~": continue
            w["part"] = part(w["s"] + .06); key = (w["p"], scene_of(w["part"]))
            if G_ and G_[-1]["key"] == key: G_[-1]["w"].append(w)
            else: G_.append({"key": key, "w": [w]})
        strip = lambda x: re.sub(r"[.,،:;]+$", "", x); TH, BG = (54, 120) if self.ar else (48, 122); TH, BG = TH * size, BG * size; runs = []
        fam = {"t": (self.F, self.WT), "*": (self.FS, self.WB), "+": (self.F, 700), "[": (self.F, 700)}
        for g in G_:
            R = []
            for w in g["w"]:
                if R and R[-1][0]["k"] == w["k"] and not w["br"]: R[-1].append(w)
                else: R.append([w])
            g["rows"] = R
        ink = {}
        def widths():
            it = list({(strip(w["x"]), *fam[w["k"]]) for g in G_ for r in g["rows"] for w in r} | {(" ".join(strip(w["x"]) for w in r), *fam[r[0]["k"]]) for g in G_ for r in g["rows"]}); ink.update(zip(it, self.measure(it)))
        row = lambda r: ink[(" ".join(strip(w["x"]) for w in r), *fam[r[0]["k"]])]
        widths(); split = False
        for g in G_:                                                          # a thin row that is too long becomes two
            R = []
            for r in g["rows"]:
                m = row(r); lim = 800 / (TH if r[0]["k"] == "t" else BG * .56) * 100
                if m[0] + m[1] > lim and len(r) > 1: L = [len(w["x"]) for w in r]; k = min(range(1, len(r)), key=lambda k: abs(sum(L[:k]) - sum(L[k:]))); R += [r[:k], r[k:]]; split = True
                else: R.append(r)
            g["rows"] = R
        if split: widths()
        h, C = [], self.C
        for gi, g in enumerate(G_):
            ws = [w for r in g["rows"] for w in r]; pt = parts[ws[0]["part"]]; sc = pt[3] if pt[2] == "scene" else None; yc = sc["cap"] if sc else y0
            if yc is False: continue
            tone = "lt" if sc and sc["tone"] == "light" else "on"; low = yc > 950; maxw = 780 if low else 880; big = 1.0 if not sc or sc["cap"] != 760 else 1.18
            t0 = max(ws[0]["s"] - .05, pt[0] if sc else 0, 0); nxt = G_[gi + 1]["w"][0]["s"] - .05 if gi + 1 < len(G_) else self.T; t1 = min(nxt, ws[-1]["e"] + .55); end = next((parts[i][0] for i in range(ws[0]["part"] + 1, len(parts)) if scene_of(i) != scene_of(ws[0]["part"])), self.T); t1 = min(t1, end)
            if gi + 1 < len(G_) and nxt - t1 < .3 and nxt <= end + .01: t1 = nxt
            geo, tot = [], 0
            for r in g["rows"]:
                l, rr, up, dn = row(r); k = r[0]["k"]; px = {"t": TH, "*": BG, "+": BG * .82, "[": 54 * size}[k] * (big if k != "[" else 1); px = min(px, (maxw - (60 if k == "[" else 0)) * 100 / (l + rr))
                pad = 20 if k == "[" else 0; geo.append([px, up * px / 100 + pad, dn * px / 100 + pad, (l + rr) * px / 100]); tot += geo[-1][1] + geo[-1][2]
            gap = 20 * size; tot += gap * (len(geo) - 1); fl = 1322 if any(a - .3 < t1 and t0 < b for a, b in self._straps or []) and not sc else FLOOR; y = min(yc - tot / 2, fl - tot); y = max(TOP, y); g["box"] = (y, y + tot); g["t"] = (t0, t1); bw = max(q[3] for q in geo); bi = max(range(len(geo)), key=lambda i: geo[i][0]); lay = gi % 3; rows = []
            for ri, (r, (px, up, dn, wd)) in enumerate(zip(g["rows"], geo)):
                base = y + up; y = base + dn + gap; k = r[0]["k"]; mid = 540 if not low else min(540, RIGHT - max(bw, 10) / 2); x = mid
                if lay and k == "t" and wd < bw * .8 and geo[bi][3] == bw and g["rows"][bi][0]["k"] in "*+": x = mid + ((bw - wd) / 2 - 6) * (1 if (ri < bi) == self.ar else -1) * (1 if lay == 1 else -1)      # the thin rows sit at the ends of the big one
                sp, acc = [], 0.0; tw = sum(ink[(strip(w["x"]), *fam[k])][0] + ink[(strip(w["x"]), *fam[k])][1] for w in r) or 1
                for wi, w in enumerate(r):
                    tx = strip(w["x"]); q = ink[(tx, *fam[k])]; u0, u1 = acc / tw, (acc + q[0] + q[1]) / tw; acc += q[0] + q[1]; i = f"c{gi}_{ri}_{wi}"; s = max(t0, w["s"] - .05); esc = FR.esc(tx); arab = bool(ARABIC(tx)) or "؟" in tx
                    if k == "*":
                        A, B = ("#FFFFFF", C["bright"]) if tone == "on" else (C["black"], C["main"]); c0, c1 = mix(A, B, u0), mix(A, B, u1)
                        if arab: inner = f'<span class="halo" aria-hidden="true">{esc}</span><span class="w bg gr" style="background-image:linear-gradient({270 if arab else 90}deg,{c0},{c1})">{esc}</span>'
                        else: inner = f'<span class="halo" aria-hidden="true">{esc}</span>' + "".join(f'<span id="{i}l{li}" style="color:{mix(c0, c1, li / max(1, len(tx) - 1))}">{FR.esc(ch)}</span>' for li, ch in enumerate(tx))
                        sp.append((f'<span class="w bg" id="{i}" dir="{self.dir if arab or re.search("[؟،]", tx) else "ltr"}">{inner}</span>', arab))
                        if arab:
                            self.ft(f"#{i}", {"opacity": PALE}, {"opacity": 1, "duration": .18, "ease": "power1.out"}, s)
                        else:
                            self.ft(f"#{i}", {"opacity": PALE}, {"opacity": 1, "duration": .18, "ease": "power1.out"}, s)
                    else:
                        sp.append((f'<span class="w {dict(zip("t+[", ("th", "wh", "pl")))[k]}" id="{i}" dir="{self.dir if arab else "ltr"}">{esc}</span>', arab)); self.ft(f"#{i}", {"opacity": PALE}, {"opacity": 1, "duration": .14, "ease": "power1.out"}, s)
                out, run = [], []                                                # Latin words that follow each other keep their own left-to-right order
                for z, (tx, arab) in enumerate(sp + [("", True)]):
                    if self.ar and not arab: run.append(tx); continue
                    if run: out.append(f'<bdi dir="ltr" style="display:inline-block;line-height:0">{" ".join(run)}</bdi>'); run = []
                    if tx: out.append(tx)
                if k == "[": pid = f"c{gi}_{ri}p"; rows.append(f'<div id="{pid}" class="pbx" style="left:{x - wd / 2 - 30:.0f}px;top:{base - up:.0f}px;width:{wd + 60:.0f}px;height:{up + dn:.0f}px"></div>'); self.ft(f"#{pid}", {"opacity": PALE}, {"opacity": 1, "duration": .18, "ease": "power1.out"}, max(t0, r[0]["s"] - .08)); self.sfx("success", r[0]["s"], "pill " + r[0]["x"], db=-7)
                rows.append(f'<div class="cl" style="left:{x:.0f}px;top:{base - 240:.0f}px;font-size:{px:.1f}px;transform:translateX(-50%)">{" ".join(out)}</div>')
                if k in "*+": self.sfx("notify" if gi % 4 == 2 else "pop", r[0]["s"], "special word " + r[0]["x"], db=-7)
            h.append(f'<div id="c{gi}" class="cp {tone}">{"".join(rows)}</div>'); self.ft(f"#c{gi}", {"opacity": 0}, {"opacity": 1, "duration": .12, "ease": "none"}, t0) if t0 > .02 else self.show(f"#c{gi}", t0); self.vis.append(t0)
            if t1 - t0 > .3: self.tween(f"#c{gi}", {"opacity": 1}, {"opacity": 0, "duration": .11, "ease": "none"}, t1 - .11)
            else: self.notes.append(f"  SHORT CAPTION at {t0:.1f}: {' '.join(w['x'] for w in ws)!r} stays {t1 - t0:.2f} s. A scene starts or ends inside its phrase: move one of them")
            self.st(f"#c{gi}", {"opacity": 0}, max(t1, t0 + .034))
            if gi: self.sfx("click", t0, "new caption", db=-11)
            if not sc and (t1 - t0) > .8 and gi % 3 == 0: self.beat(f"cap{gi}", "caption", t0, t1, " ".join(w["x"] for w in ws)[:40], [t1 - .2])
        self.html.append(f'<div id="caps" style="position:absolute;inset:0;z-index:99999;pointer-events:none">{"".join(h)}</div>'); return G_

    # ---- sounds: big ones first, then small ones where there is air (budget per 5 s)
    BIG = ("whoosh-soft", "whoosh-fast", "whoosh-big", "impact", "shimmer", "data", "riser", "bass", "rewind")

    def _place_sounds(self):
        room, put, hush = max(1, round(self.rate / 2)), [], lambda t: any(a <= t < b for a, b in self.quiet); full = lambda t: any(sum(p <= x < p + 5 for x in put + [t]) > room for p in put + [t] if p <= t < p + 5)
        for lvl in (0, 1, 2):
            for f, t, why, db, ml in sorted((q for q in self._q if (0 if q[0] in self.BIG else 2 if q[0] == "click" and "caption" in q[2] else 1) == lvl and not hush(q[1])), key=lambda q: q[1]):
                if full(t) or any(abs(t - p) < (.3, .28, .4)[lvl] for p in put): continue
                if ArReel.sfx(self, f, t, why, db=db + self.soft, maxlen=ml, gap=.05): put.append(t)
        return len(put)

    def finish_style(self, names=True):
        """names: the cards come by themselves; names=False if you place them with strap()"""
        parts = self._parts()
        if names and self._straps is None: self.names()
        self._sheets() if self.fx.full else self._leave(); self._camera(parts); G_ = self._captions(parts); n = self._place_sounds(); N = self.notes; share = lambda k: 100 * sum(b - a for a, b, q, _ in parts if q == k) / self.T; ev = sorted({round(p[0], 2) for p in parts}); cuts = len(parts) - 1; long_ = max(((b - a, a) for a, b, *_ in parts)); first = next((p[0] for p in parts if p[2] == "scene"), None)
        N.append(f"Premium check: face {share('face'):.0f} % (aim for 35 to 60) | {cuts} changes of picture, one per {self.T / max(1, cuts):.1f} s (aim for 3.5 to 5) | longest shot {long_[0]:.1f} s at {long_[1]:.1f} | {n} sounds, {10 * n / self.T:.0f} per 10 s")
        if not 30 <= share("face") <= 70: N.append("  CHECK the balance between the face and the scenes")
        if first is None or first > 8: N.append(f"  THE FIRST SCENE COMES LATE ({'never' if first is None else f'{first:.1f} s'}): it should come after 5 to 7 s")
        if parts[-1][2] != "face": N.append("  THE CLIP DOES NOT END ON THE FACE: the conclusion is said to the viewer")
        if parts[0][2] != "face": N.append("  THE CLIP DOES NOT START ON THE FACE")
        for a, b, k, s in parts:
            if b - a > (7.5 if k == "face" else 15 if s["id"] in getattr(self, "long_", ()) else 8.5): N.append(f"  LONG: {'the face' if k == 'face' else s['label']} stays {b - a:.1f} s from {a:.1f}: add a scene, or cut the shot in two")
            if k == "scene" and .5 <= b - a < 2.5: N.append(f"  TOO SHORT: {s['label']} stands {b - a:.1f} s at {a:.1f}: give it more of the text, or leave it out")
            if b - a < .5: N.append(f"  SHORT: {b - a:.2f} s of {'the face' if k == 'face' else s['label']} at {a:.1f}: move the scene to the cut")
        for (a, b, k, s), q in zip(parts, parts[1:]):
            if k == q[2] == "scene" and s["tone"] == q[3]["tone"] != "none" and not getattr(self, "one_theme", False): N.append(f"  SAME TONE twice at {b:.1f}: a new scene should look different from the one before")
        for g in G_:
            if "box" in g and len(g["w"]) > 9: N.append(f"  LONG CAPTION at {g['t'][0]:.1f}: {len(g['w'])} words")
            if "box" in g and not any(w["k"] in "*+[" for w in g["w"]) and len(g["w"]) > 3: N.append(f"  NO SPECIAL WORD at {g['t'][0]:.1f}: {' '.join(w['x'] for w in g['w'])[:40]}")
        for i, (a, b, k, s) in enumerate(parts):
            if k == "face" and b - a > 1: self.beat(f"face{i}", "face", a, b, "face", [a + .7])
        self.build("Red Stage Podcast", self.fonts)
