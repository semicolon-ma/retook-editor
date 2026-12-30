"""Red Stage: the builder. Rules, measurements and planning steps: STYLE.md next to this file. Read it first.

    import sys, os; sys.path.insert(0, os.environ["STUDIO"] + "/styles/red-stage"); from redstage import *
    P = new_project("my-reel"); K = RedStage(P, theme="dark")            # one theme per video: "dark" (ideas) or "light" (tool tutorials)
    K.layout([(0, "stage"), (8.7, "face"), (11.8, "stage")])            # hard cuts: stage = graphics + speaker window, face = full screen
    K.title(0, 5.4, "هاد الجملة", "[كتفضحك]", now=True)                   # *serif accent*  [red box]  ~red~ ; the last line gets the red underline; now = complete on frame 0
    K.email("m0", 0, 1.2, "أتمنى أن تكون بخير", pulse=.22, enter=False)   # one scene per idea, every element on its spoken word
    K.spine("s0", 8.8, 10.4, STEPS, teaser=True)                          # the map: teaser early, focus=1..4 for each step, neither = the recap
    K.caps(); K.finish_style()

Times are seconds or word refs (R.t grammar: "كلمة", "كلمة#2", "^كلمة", "كلمة+0.1"). Every scene: (id, t0, t1, ...).
quiet=[(t0, t1), ...] on RedStage(...): no sound starts in there. Use it for the second before the stamp, the proof, the big number.
Scenes: email compare proof marks strike aloud pages collect | obj solid phone orbit funnel rows script graph profile prompt pipeline chips audience brain hub spine road calendar pic move free cta broll
The look is locked: sizes, colours and sound levels change only on purpose (studio/CONTRIBUTING.md). A wish for one video belongs in that video's reel.py.
Files: redstage.py (this one: stage, titles, captions, sounds, scenes), drawings.py (the drawing kit and the icons), pictures.py (ready pictures for pic()), moving.py (moving graphics for move()), pics/ (3D objects as pictures).
"""
import ast, itertools, math, os, re, sys
HOME = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HOME, os.path.join(os.environ.get("STUDIO") or os.path.join(HOME, "..", ".."), "kit")]
from ar_kit import *            # noqa: F401,F403
from storyboard import Board, Stories, View, bit, trace_      # noqa: F401  one page that stays: STYLE.md, "One page that stays"
import motion as MO             # how everything moves : kit/MOTION.md
import ar_kit as AK
import facereel as FR
from PIL import Image
from drawings import *          # noqa: F401,F403
from drawings import bad as bad_, burst as BST

RED, RED2, GREEN = "#E3131B", "#8E0A10", "#22C55E"          # red = the main colour; green = only what is fixed, right, or in the speaker's own voice; no third accent, never blue
REDBOX, OKBOX = "background:linear-gradient(180deg,#F01C25,#B00D14)", "background:linear-gradient(180deg,#23B65A,#0F8A3F)"
BL, BW = 140, 800               # big cards of free(): x 140 to 940
BOARD = {"dark": (.82, 537), "light": (.73, 558)}      # the drawing board: its scale and its top edge. A drawing is about 740 to 800 px wide on the page and stands free on both sides
PALE = .34                      # words that wait: the whole phrase stands there in this strength, each word turns on when it is said
CX, CY = 540, 832               # the middle of the stage: graphics live between y 540 (under the title) and 1130 (over the caption)
SOLID = os.path.join(os.environ.get("STUDIO") or os.path.join(HOME, "..", ".."), "tools", "three", "solid.min.js")
TOP, FLOOR = 232, 1440          # nothing above / no text below (TikTok's text starts at 1440)
CARD = {"y": 1400, "hair": 1336, "s": .60, "r": 42}
ICON = I                        # the 28 icons (drawings.py): user cart mail doc check x play chat bolt clock pen list folder voice calendar target star money question server shield lock globe bug gov code bulb app


def bidi(s):
    """Latin words inside Arabic text keep their own order, also when there are several of them ("Claude Code", "PHP 8.2")"""
    return "".join(f"<bdi>{FR.esc(x)}</bdi>" if i % 2 else FR.esc(x) for i, x in enumerate(re.split(r"([A-Za-z][A-Za-z0-9.\-+#&']*(?: (?:& )?[A-Za-z0-9][A-Za-z0-9.\-+#&']*)*)", s)))


def icon(name, size=48, color="#fff", w=None, part=None):
    """a flat icon as HTML: white with one red part (part = its colour; on a red or green ground use part="#fff")"""
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" style="display:block">' + I[name].replace('"W"', f'"{color}"').replace('"A"', f'"{part or RED}"').replace('"G"', f'"{GREEN}"') + "</svg>"


def icon3d(name):
    """the icon as an .svg for solid(): white, its part red"""
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">' + ICON3D[name].replace('"W"', '"#F2F2F5"').replace('"A"', '"#E3131B"').replace('"G"', '"#22C55E"').replace('"D"', '"#26262b"') + "</svg>"


def burst(size=120, color="#D97757", n=12):
    """a rays mark for "the AI" (tint it for the tool that is named)"""
    r = "".join(f'<line x1="50" y1="{34 if k % 2 else 32}" x2="50" y2="{5 if k % 2 else 9}" transform="rotate({k * 360 / n:.1f} 50 50)"/>' for k in range(n))
    return f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" stroke="{color}" stroke-width="7.5" stroke-linecap="round" style="display:block">{r}<circle cx="50" cy="50" r="17" fill="{color}" stroke="none"/></svg>'


class RedStage(Stories, ArReel):
    Broken = BuildError
    def __init__(self, project, theme="dark", lang="ar", footage=None, head=None, music=None, main=None, accent_font=None, quiet=(), rate=10, soft=-2.5, motion=None, **k):
        """footage: None = look at the file. "portrait": a vertical take, the window's sides are filled with a blurred still of the same shot. "landscape": the take fills the window.
        head: {"cx", "t", "b"} = middle, top of the hair and chin of the speaker, in px on the take scaled to 1920 px high. Default: ar_kit.HEAD, an example, so measure yours
        quiet: [(t0, t1), ...] windows where no sound starts. rate: sounds per 10 s at most. soft: dB added to every effect
        motion: "full" (the normal movement : kit/MOTION.md) or "calm" (the quiet look before it, exactly as it was)"""
        super().__init__(project, music=music, **k)
        a, b = (int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", self.plate_src], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(",")[:2])
        self.PW = W if b > a else round(H * a / b); footage = footage or ("portrait" if b > a else "landscape"); self.HD = {**AK.HEAD, **(head or {})}; self._nohead = not head
        if footage == "landscape" and not head: raise SystemExit("Red Stage: horizontal footage needs head={'cx':..,'t':..,'b':..}, measured on a frame scaled to 1920 px high")
        self.theme, self.ar, self.footage = theme, lang == "ar", footage
        self.F = main or ("Cairo" if self.ar else "Inter Tight"); self.FA = accent_font or ("Aref Ruqaa" if self.ar else "Playfair Display")
        self.WA = 700 if self.ar else 500; self.WM = 900 if self.ar else 800; self.fonts = [self.F, self.FA] + ([] if self.ar else ["Playfair Display:italic"])
        self.dir, self.sgn = ("rtl", -1) if self.ar else ("ltr", 1)          # sgn: which way the reader's eye moves
        self.segs, self.vis, self.scenes, self._n, self._pop, self._defs, self._orgs = [], [], [], 0, "", set(), {}; self.quiet, self.rate, self.soft, self._map, self._hold, self._now = quiet, rate, soft, [], [], False
        self.al, self.op = ("right", "left") if self.ar else ("left", "right"); self.org = "100% 50%" if self.ar else "0% 50%"   # the side a line starts from, the other side
        dk = theme == "dark"; self.ink, self.ink2, self.chip = ("#FFFFFF", "#111114", "rgba(255,255,255,.13)") if dk else ("#0B0B0B", "#FFFFFF", "rgba(0,0,0,.08)")
        FONT.update(main=self.F, accent=self.FA, wm=self.WM, wa=self.WA)
        self.fx = MO.Fx(self, motion, self.sgn, font=self.F, weight=self.WM, z=44)      # K.fx: the big moments, and every move by hand
        if self.fx.full: self.HOW, self.NEAR = MO.HOW, MO.NEAR; self.add_css("#fill{width:100%!important;height:100%!important}")
        d, o = "position:absolute;inset:0;", "background-color:"
        self.add_css(f"""#bgdark{{{d}{o}#060606;background-image:radial-gradient(60% 34% at 50% 40%,rgba(255,255,255,.055),transparent 100%),radial-gradient(circle,rgba(255,255,255,.085) 1.1px,transparent 1.7px);background-size:100% 100%,18px 18px}}
#bglight{{{d}{o}#E4E4E4;background-image:radial-gradient(circle,rgba(0,0,0,.055) 1.6px,transparent 2.2px);background-size:9px 9px}}
#bglight:after{{content:"";{d}background-image:linear-gradient(rgba(0,0,0,.06) 2px,transparent 2px),linear-gradient(90deg,rgba(0,0,0,.06) 2px,transparent 2px);background-size:54px 54px;-webkit-mask-image:radial-gradient(70% 50% at 50% 42%,transparent 20%,#000 100%);mask-image:radial-gradient(70% 50% at 50% 42%,transparent 20%,#000 100%)}}
.sc{{{d}z-index:1;opacity:0;font-family:"{self.F}";font-weight:{self.WM};-webkit-mask-image:linear-gradient(#000 1150px,transparent 1212px);mask-image:linear-gradient(#000 1150px,transparent 1212px)}} .scw{{{d}}} .scw>*,.abs{{position:absolute}}
.dk{{color:#fff;--ink:#fff;--mut:rgba(255,255,255,.34);--ln:rgba(255,255,255,.5)}} .lt{{color:#0B0B0B;--ink:#0B0B0B;--mut:rgba(0,0,0,.26);--ln:rgba(0,0,0,.5)}}
.pn{{position:absolute;border-radius:20px}} .dk .pn{{background:linear-gradient(180deg,#2b2b2e,#151517);border:2px solid rgba(255,255,255,.2);box-shadow:0 0 70px rgba(255,255,255,.07)}} .lt .pn{{background:#fff;border:2px solid rgba(0,0,0,.09);box-shadow:0 22px 60px rgba(0,0,0,.15)}}
.tx{{direction:{self.dir};unicode-bidi:isolate;line-height:1.28;white-space:nowrap}} .dk .gl{{text-shadow:0 0 30px rgba(255,255,255,.42)}} .rb{{background:linear-gradient(180deg,#F01C25,#B00D14);color:#fff!important;border-radius:9px;box-shadow:0 0 44px rgba(227,19,27,.5)}}
.mid{{display:flex;align-items:center;justify-content:center}} .bar{{height:13px;border-radius:7px;background:var(--mut)}} .red{{color:{RED}}}
.ttl{{position:absolute;left:70px;right:70px;top:{TOP}px;z-index:1;opacity:0;text-align:center;direction:{self.dir};font-family:"{self.F}";font-weight:{self.WM}}} .ttl .ln{{display:block;line-height:1.24;white-space:nowrap}} .ttl .w{{display:inline-block;white-space:pre}}
.ttl .ac{{font-family:"{self.FA}";font-weight:{self.WA};font-style:{"normal" if self.ar else "italic"}}} .ttl.dk{{text-shadow:0 0 34px rgba(255,255,255,.38)}} .ttl .bx{{text-shadow:none;padding:0 .2em;margin:0 .06em}} .ttl .ln.b{{margin-top:16px;line-height:1.3}} .ttl .ul{{height:7px;border-radius:4px;margin:4px auto 0;background:{RED};box-shadow:0 0 22px rgba(227,19,27,.8);transform-origin:{"100%" if self.ar else "0%"} 50%}}
.kcap{{font-family:"{self.F}";font-weight:{self.WM}}} .kcap.kd{{--ink:#fff;text-shadow:0 0 22px rgba(0,0,0,.9),0 2px 8px rgba(0,0,0,.8)}} .kcap.kl{{--ink:#0B0B0B;text-shadow:0 0 16px #E4E4E4,0 0 16px #E4E4E4}} .kcap.kf{{--ink:#fff;text-shadow:0 3px 14px rgba(0,0,0,.75),0 0 40px rgba(0,0,0,.5)}}
.rb.an{{{OKBOX};box-shadow:0 0 48px rgba(34,197,94,.5)}} .hl{{position:absolute;inset:0;border-radius:12px;transform-origin:{self.org}}} .hr{{{REDBOX}}} .hg{{{OKBOX}}} .dk .hw{{background:#F4F4F7}} .lt .hw{{background:#111114}}
.sd{{position:absolute;inset:0;-webkit-mask-image:linear-gradient(90deg,transparent 40px,#000 116px,#000 964px,transparent 1040px);mask-image:linear-gradient(90deg,transparent 40px,#000 116px,#000 964px,transparent 1040px)}} .bd{{position:absolute;width:1080px;height:720px;transform-origin:0 0}} .bd>*{{position:absolute}} .cut{{position:absolute;left:0;top:0;width:1080px;height:1920px;clip-path:inset(536px 96px 814px 96px round 38px)}} .cut>.bd{{position:absolute}} .plt{{left:96px;top:536px;width:888px;height:570px;border-radius:38px;background:#0a0a0c;background-image:radial-gradient(circle,rgba(255,255,255,.085) 1.1px,transparent 1.7px);background-size:18px 18px;box-shadow:0 26px 60px rgba(0,0,0,.3)}}
.pill{{border-radius:40px;padding:4px 26px 10px;font-size:38px}} .big{{font-size:66px;padding:4px 20px 14px}}""")

    # ---- layout: stage / face, always hard cuts
    def layout(self, segs):
        """[(t, "stage" | "face"), ...]. The speaker sits in the window at the bottom (head over its top edge) or fills the frame. A slow push runs in every face shot."""
        self._hard = {i for i, s_ in enumerate(segs) if len(s_) > 2}; segs = [s_[:2] for s_ in segs]      # (5.4, "face", "cut") = this one change is a cut, for example under a line that fills the screen
        self.segs = [(FR.r3(round(self.t(t) * 30) / 30), k) for t, k in segs]; H0, C, PW = self.HD, CARD, self.PW
        wide = self.footage == "landscape"; s, wx, ww = C["s"], 70, 940
        if wide:                                                 # the head at its usual size, but never so small that the take ends inside the window
            s = max(330 / (H0["b"] - H0["t"]), (H - C["hair"]) / (H - H0["t"]), 470 / H0["cx"], 470 / (PW - H0["cx"]))
        cx, cy = 540 - H0["cx"] * s, C["hair"] - H0["t"] * s
        if self.fx.full: self._grow(cx, cy, s, wide)
        for i, (t, k) in enumerate(self.segs if not self.fx.full else ()):
            t1 = self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T
            if k == "stage":
                self.st("#win", {"x": wx, "y": C["y"], "width": ww, "height": H - C["y"] + 60, "borderRadius": C["r"]}, t)
                self.st("#cam", {"x": cx - wx, "y": cy - C["y"], "scale": s, "--m": "0%" if wide else "13%"}, t)
                self.st("#popcam", {"x": cx, "y": cy, "scale": s}, t); self.st("#popw", {"opacity": 1}, t); self.st("#fill", {"opacity": 0 if wide else 1}, t)
            else:
                z = 1.15; f = lambda z: {"x": min(0, max(W - PW * z, 540 - H0["cx"] * z)), "y": H - H * z, "scale": z}
                self.st("#win", {"x": 0, "y": 0, "width": W, "height": H, "borderRadius": 0}, t); self.st("#cam", {**f(z), "--m": "0%"}, t); self.st("#popw", {"opacity": 0}, t); self.st("#fill", {"opacity": 0}, t)
                self.tween("#cam", f(z), {**f(z + .03), "duration": max(.1, t1 - t - .04), "ease": "none"}, t + .02)
            if t > 0:
                self.vis.append(t)
        st = [[t, self.segs[i + 1][0] if i + 1 < len(self.segs) else self.TV] for i, (t, k) in enumerate(self.segs) if k == "stage"]
        self._cutout([f"{max(0, a - .05):.2f}-{min(self.TV, b + .05):.2f}" for a, b in st], "birefnet-general-lite")
        if not wide:                                             # the sides of the window: one blurred still of the same shot
            dst = os.path.join(self.P, "assets", "fill.jpg")
            if not os.path.exists(dst):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", self.plate_src, "-frames:v", "1", "-vf", "crop=iw:ih*0.45:0:ih*0.36,scale=940:560,gblur=sigma=38,eq=brightness=-0.05", dst], check=True)

    def _grow(self, cx, cy, s, wide):
        """the speaker's window grows into the full picture and back, in one move of .4 s; in a face shot the picture comes 5 % closer"""
        H0, C, PW, raw = self.HD, CARD, self.PW, self.fx.raw; full = lambda z: {"x": round(min(0, max(W - PW * z, 540 - H0["cx"] * z)), 2), "y": round(H - H * z, 2), "scale": z}; z0, z1 = 1.15, 1.2
        small = {"#win": {"x": 70, "y": C["y"], "width": 940, "height": H - C["y"] + 60, "borderRadius": C["r"]}, "#cam": {"x": cx - 70, "y": cy - C["y"], "scale": s, "--m": "0%" if wide else "13%"}, "#popcam": {"x": cx, "y": cy, "scale": s}, "#popw": {"height": C["y"] + 1}}
        big = lambda z: {"#win": {"x": 0, "y": 0, "width": W, "height": H, "borderRadius": 0}, "#cam": {**full(z), "--m": "0%"}, "#popcam": full(z), "#popw": {"height": 1}}
        self.fx._curves(); self.st("#fill", {"opacity": 0 if wide else 1}, 0)
        for q, v in (small if self.segs[0][1] == "stage" else big(z0)).items(): self.st(q, v, 0)
        if self.segs[0][1] == "face": self.st("#popw", {"height": H}, .001)
        for i, (t, k) in enumerate(self.segs):
            t1 = self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T; a, d = (t - .03, .01) if i in self._hard else (t - .1, .4 if k == "face" else .42)
            if t > 0:
                self.vis.append(t); frm, to = (small, big(z0)) if k == "face" else (big(z1), small)
                for q in small: raw(q, frm[q], {**to[q], "duration": d, "ease": "whip"}, a)
                if i not in self._hard: self.sfx("zoom", t, "the speaker's window grows" if k == "face" else "the picture becomes the speaker's window")
            else: a = d = 0
            if k == "face":
                b, e = a + d + .03, t1 - .13; self.tl.append(f'tl.set("#popw", {{"height": {H}}}, {a + d + .02:.3f});')
                for q in ("#cam", "#popcam"): raw(q, full(z0), {**full(z1), "duration": round(max(.1, e - b), 3), "ease": "cruise"}, b)

    def mode(self, t):
        return next((k for a, k in reversed(self.segs) if t >= a - .02), "stage")

    def _held_cut(self):
        """the plate holds its last frame after the voice; the cut-out holds it too, or the head drops behind the window's edge for the last half second"""
        cut, png = (os.path.join(self.P, "assets", n) for n in ("cut_out.webm", "cut-last.png"))
        if self.T - self.TV < .01 or self.segs[-1][1] != "stage": return ""
        if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(cut):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, self.TV - 1):.3f}", "-c:v", "libvpx-vp9", "-i", cut, "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=rgba", "-update", "1", png], check=True)
        self.st("#cuthold", {"opacity": 0}, 0); self.st("#cuthold", {"opacity": 1}, self.TV - .008)
        return '<img id="cuthold" src="assets/cut-last.png" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'

    def plate_html(self, z=2):
        m = "-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 var(--m),#000 calc(100% - var(--m)),transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 var(--m),#000 calc(100% - var(--m)),transparent 100%)"
        v = f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"'
        cam = f"position:absolute;left:0;top:0;width:{self.PW}px;height:{H}px;transform-origin:0 0"
        fill = "" if self.footage == "landscape" else '<img id="fill" src="assets/fill.jpg" style="position:absolute;left:0;top:0;width:940px;height:580px;object-fit:cover">'
        pop = "" if getattr(self, "_draft", False) else (f'<div id="popw" style="position:absolute;left:0;top:0;width:{W}px;height:{CARD["y"] + 1}px;overflow:hidden;z-index:{z + 1}"><div id="popcam" style="{cam}"><video id="cutout" src="assets/cut_out.webm" muted playsinline data-start="0" data-duration="{self.TV:.6f}" data-track-index="1" {v}></video>{self._held_cut()}</div></div>')
        return (f'<div id="bg{self.theme}" style="z-index:0"></div><div id="win" style="position:absolute;left:0;top:0;overflow:hidden;z-index:{z}">{fill}<div id="cam" style="{cam};--m:0%;{m}">'
                f'<video id="plate" src="{self.held_plate()}" muted playsinline data-start="0" data-duration="{self.T:.3f}" data-track-index="0" {v}></video></div></div>{pop}')

    # ---- words
    def caps(self, max_words=4, max_chars=20, off=()):
        """one short phrase on one line: all of it waits in a pale tone and each word turns on when it is said. Above the head on the stage, under the chin in a face shot. off = [(t0, t1), ...] hides them (a big numeral says the word)"""
        c = {"stage": {"y": 1216, "size": 50, "cls": "kcap " + ("kd" if self.theme == "dark" else "kl")}, "face": {"y": 1304, "size": 60, "cls": "kcap kf"}}
        cut = [t for t, _ in self.segs] + [x for ab in off for x in ab]
        zones = [(self.t(a), self.t(b), {"off": True}) for a, b in off] + [(t, self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T + 1, c[k]) for i, (t, k) in enumerate(self.segs)]
        gs = self.groups(max_words=max_words, max_chars=max_chars, breaks=cut); self._caps = self.captions(gs, mode="line", zones=zones, hold=.3); self.wait_words(gs, self._caps)
        if self.fx.full: self.fx.caps_wait(self._caps, [(t, .16 if k == "stage" else .14) for i, (t, k) in enumerate(self.segs) if i and i not in self._hard])      # never over the face while the window grows or shrinks
        return self._caps

    def wait_words(self, groups, caps, pale=PALE, d=.12, lead=.04):
        """the words of a caption wait in a pale tone; each one turns on when it is said, and stays on"""
        for c in caps:
            for i, w in enumerate(groups[int(c["id"][3:])]):
                s = max(c["t0"], w["s"] - lead); q = f"#{c['id']}_{i}"
                if s > c["t0"] + .03: self.st(q, {"opacity": pale}, max(0, c["t0"] - .01)); self.tween(q, {"opacity": pale}, {"opacity": 1, "duration": d, "ease": "power1.out"}, s)

    def title(self, t0, t1, *lines, size=56, big=78, mark=True, sound="tick", stay=False, now=False):
        """1 or 2 short lines (3 to 7 words in all). They fade in where they stand, one line after the other. The last line is bigger. Marks: *accent*, [red box], ~red~.
        now: complete on frame 0 (the hook). stay: no exit (the last page). For the hook and the last question use size=60, big=88"""
        t0, t1 = self.t(t0), self.t(t1); self._n += 1; tid = f"tt{self._n}"; h, k, ul = [], 0, 0
        for li, line in enumerate(lines):
            last = li == len(lines) - 1; toks = [x for x in re.split(r"(\*[^*]+\*|\[[^\]]+\]|~[^~]+~)", line) if x.strip()]; px = big if last and len(lines) > 1 else size if len(lines) > 1 else 70
            plain = [(re.sub(r"^[*\[~]|[*\]~]$", "", x).strip(), (self.FA, self.WA, 1.16) if x[0] == "*" else (self.F, self.WM, 1)) for x in toks]
            ink = self.measure([(p, f[0], f[1]) for p, f in plain]); up = max(b[2] * f[2] for b, (_, f) in zip(ink, plain)) if li else 0
            wd = sum((b[0] + b[1]) * f[2] for b, (_, f) in zip(ink, plain)) / 100 + .28 * (len(plain) - 1) + .5 * sum(x[0] == "[" for x in toks)
            px = min(px, 860 / wd) * (min(1, 104 / up) if up else 1); mt = max(0, (up - 88) * px / 100); ul = wd * px; out = []
            for (p, f), x in zip(plain, toks):
                cls = {"*": "ac", "[": "bx rb", "~": "red"}.get(x[0], ""); fs = f' style="font-size:{px * f[2]:.0f}px"' if f[2] != 1 else ""; out.append(f'<span class="w {cls}"{fs}>{bidi(p)}</span>'); k += 1
            h.append(f'<span class="ln{" b" if li and "[" in line else ""}" id="{tid}l{li}" style="font-size:{px:.0f}px{f";margin-top:{mt:.0f}px" if mt and "[" not in line else ""}">{" ".join(out)}</span>')
        line_ = mark and "[" not in lines[-1] and "~" not in lines[-1]; self._now |= now and t0 < .05
        if line_: h.append(f'<div class="ul" id="{tid}u" style="width:{ul * 1.02:.0f}px"></div>')
        self.add_html(f'<div class="ttl {"dk" if self.theme == "dark" else "lt"}" id="{tid}">{"".join(h)}</div>'); self.show(f"#{tid}", t0); self.vis.append(t0)
        if self.fx.full:                                         # the lines rise in and leave upwards
            self.fx.lines([f"#{tid}l{i}" for i in range(len(lines))], f"#{tid}u" if line_ else None, t0, t1, now, stay); self.st(f"#{tid}", {"opacity": 0}, t1 + .01) if not stay else None
            if not now: self.sfx(sound, t0 + .05, "title lands", db=-4) if sound else None
            return
        if not now:
            for i in range(len(lines)): self.ft(f"#{tid}l{i}", {"opacity": 0}, {"opacity": 1, "duration": .24, "ease": "power1.out"}, t0 + .14 * i)
            self.sfx(sound, t0 + .05, "title lands", db=-4)
            if line_: self.ft(f"#{tid}u", {"scaleX": 0}, {"scaleX": 1, "duration": .4, "ease": "power2.inOut"}, t0 + .34)
        if not stay: self.tween(f"#{tid}", {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "none"}, t1 - .14)

    def sfx(self, family, at, why="", db=0.0, maxlen=None, gap=0.3):
        """the kit's sfx with this style's thinning: small sounds keep .5 s from any other; the big ones (steps, marks, moves) go first in finish_style"""
        self._q = getattr(self, "_q", []); self._q.append((family, at, why, db, maxlen)); return None

    BIG = ("impact", "zoom", "error", "success", "notify", "whoosh-soft", "glitch", "data", "whoosh-big", "shimmer", "riser", "bass", "stamp")

    def _place_sounds(self, rate=None, air=.42):
        """big sounds first, then small ones where there is air. The budget is per 5 seconds, so the end of the video keeps its sounds; nothing starts, lead-in included, inside a quiet window"""
        room, put, hush = max(1, round((rate or self.rate) / 2)), [], lambda t: any(a <= t < b for a, b in self.quiet)
        full = lambda t: any(sum(p <= x < p + 5 for x in put + [t]) > room for p in put + [t] if p <= t < p + 5)
        for big in (True, False):
            for f, t, why, db, ml in sorted((q for q in getattr(self, "_q", []) if (q[0] in self.BIG) == big and not hush(q[1])), key=lambda q: q[1]):
                if full(t) or any(abs(t - p) < (.3 if big else air) for p in put): continue
                fam = self.fam[self.ALIAS.get(f, f)]; ids = fam["ids"]; ok = [i for i in ids if not hush(t - self._sfx_man[i]["hit"])]
                if not ok: continue
                fam["ids"] = ok
                if ArReel.sfx(self, self.ALIAS.get(f, f), t, why, db=db + self.soft, maxlen=ml, gap=.05): put.append(t)
                fam["ids"] = ids

    # ---- scenes: shared parts
    def _ref(self, x):
        return self.t(x)

    def scene(self, sid, t0, t1, inner, label, push=1, keys=None, origin=(CX, CY), dy=0, big=None, stay=False, back=False, dark=False, via=None):
        """a page of the stage. How it comes in and goes out: kit/MOTION.md (via = "push", "dive", "back", "rise", "fall", "fade", "none"). With motion="calm": it fades in where it stands and fades out (not the page the video ends on, nor with stay). Nothing pushes or drifts: between two new things the page rests. push: a slow push, only if a video asks for it (1.02).
        `inner` children are absolutely placed in 1080 x 1920. big: scale of the whole drawing"""
        b = big or 1; a, z = (b * push, b) if back else (b, b * push)
        pg = (f'<div id="{sid}_pg" class="scw" style="transform-origin:{origin[0]}px {origin[1]}px">', "</div>") if self.fx.full else ("", "")
        self.scenes.append((sid, t0, t1, label)); self.add_html(f'<div id="{sid}" class="sc {"dk" if dark or self.theme == "dark" else "lt"}">{pg[0]}<div id="{sid}w" class="scw" style="top:{dy}px;transform-origin:{origin[0]}px {origin[1]}px">{inner}</div></div>{pg[1]}')
        self.show(f"#{sid}", t0); self.vis.append(t0); (self.st(f"#{sid}w", {"scale": a}, t0) if a == z else self.tween(f"#{sid}w", {"scale": a}, {"scale": z, "duration": t1 - t0, "ease": "none"}, t0))
        if self.fx.full: self.fx.page(sid, f"#{sid}_pg", t0, t1, via, push == 1, f"#{sid}", stay)
        elif not stay and t1 < self.T - .02: self.tween(f"#{sid}", {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "none"}, t1 - .14)
        self.beat(sid, "scene", t0, t1, label, keys or [t0 + (t1 - t0) * .35, t1 - .3])

    def come(self, sel, t, how="pop", sound="pop", why="", d=.46, db=0.0):
        """an element enters, softly and where it stands: pop (grows a little), slide (from the reading side), drop, fade, clear (words that waited in a pale tone turn on)"""
        frm, to = {"pop": ({"opacity": 0, "scale": .94}, {"opacity": 1, "scale": 1, "ease": "power2.out"}), "slide": ({"opacity": 0, "x": -40 * self.sgn}, {"opacity": 1, "x": 0, "ease": "power3.out"}),
                   "drop": ({"opacity": 0, "y": -36}, {"opacity": 1, "y": 0, "ease": "power3.out"}), "fade": ({"opacity": 0}, {"opacity": 1, "ease": "none"}), "clear": ({"opacity": PALE}, {"opacity": 1, "ease": "power1.out"})}[how]
        self.ft(sel, frm, {**to, "duration": d}, t); self.vis.append(t)
        if sound:
            self.sfx(sound, t, why or sel, gap=.18, db=db)

    def draw(self, sel, t, d=.7, sound="swipe", why="line"):
        """an SVG line with pathLength="1" and class "dr" draws itself"""
        self.ft(sel, {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": d, "ease": "power2.inOut"}, t); self.vis.append(t)
        if sound:
            self.sfx(sound, t, why, gap=.18, db=-3)

    def svg(self, inner, extra=""):
        return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;left:0;top:0;overflow:visible;{extra}">{inner}</svg>'

    def _line(self, i, d, color="var(--ln)", w=4):
        return f'<path id="{i}" d="{d}" pathLength="1" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" style="stroke-dasharray:1;stroke-dashoffset:1"/>'

    def text(self, s, x, y, size=44, i="", cls="", w=600, align="center", st=""):
        """one line of text: x, y = its middle (align center) or the edge it starts from"""
        l = {"center": x - w / 2, "left": x, "right": x - w}[align]
        return f'<div {f"id={chr(34)}{i}{chr(34)}" if i else ""} class="abs tx {cls}" style="left:{l:.0f}px;top:{y - size * .64:.0f}px;width:{w}px;text-align:{align};font-size:{size}px;{st}">{bidi(s)}</div>'

    def tile(self, i, x, y, ic, size=132, tone=None, inner=None):
        """a rounded key with an icon, middle at x, y (for free()). tone "red" / "green" = the one thing to look at"""
        bg = {"red": "background:linear-gradient(180deg,#FF3038,#B00D14);border-color:rgba(255,255,255,.3);box-shadow:0 8px 0 #5c060a,0 0 60px rgba(227,19,27,.6)", "green": "background:linear-gradient(180deg,#34d673,#0F8A3F);border-color:rgba(255,255,255,.3);box-shadow:0 8px 0 #0a4f24,0 0 60px rgba(34,197,94,.55)"}.get(tone, "background:linear-gradient(180deg,#3b3b42,#17171a);border-color:rgba(255,255,255,.24);box-shadow:0 8px 0 #0a0a0c,0 18px 34px rgba(0,0,0,.6)")
        return f'<div id="{i}" class="pn mid" style="left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;height:{size}px;border-radius:{size * .2:.0f}px;{bg}">{inner or icon(ic, round(size * .56), part="#fff" if tone else RED)}</div>'

    # ---- the drawing board: a space of 1080 x 720 laid between the title and the caption. Every scene below is drawn on it
    def gid(self, sid):
        """g("x", ...) = a group with the id <scene>x, so that it can be moved"""
        return lambda i, *b, **k: f'<g id="{sid}{i}"{at(k)}>{"".join(b)}</g>'

    def X(self, x):
        """scenes are laid out for Arabic; English is the mirror of it"""
        return x if self.ar else 1080 - x

    def M(self, *b):
        """shapes with a direction: mirrored for English (never put text in here)"""
        return "".join(b) if self.ar else f'<g transform="translate(1080 0) scale(-1 1)">{"".join(b)}</g>'

    def tx(self, s, x, y, size, fill="#fff", al="c", f=None, maxw=None, **k):
        """one line of text on the board, its middle at height y. al: x is its centre "c", right edge "r", left edge "l", or the side reading starts from "s" / ends at "e". maxw shrinks it to fit"""
        al = {"s": "r" if self.ar else "l", "e": "l" if self.ar else "r"}.get(al, al); size = self.fit(s, size, maxw, self.FA if f == "sf" else None) if maxw else size
        return T(x, y, s, round(size, 1), fill, f, None, {"c": "middle", "r": "start" if AR.search(s) else "end", "l": "end" if AR.search(s) else "start"}[al], **k)

    def wd(self, s, size):
        b = self.measure([(s, self.F, self.WM)])[0]; return (b[0] + b[1]) * size / 100

    def wrap(self, s, size, maxw, least=.62, rows=3):
        """the text in as few lines as keep it at least `least` of its size: ([lines], size)"""
        ws = s.split()
        for n in range(1, min(rows, len(ws)) + 1):
            best = min(([" ".join(ws[a:b]) for a, b in zip((0,) + c, c + (len(ws),))] for c in itertools.combinations(range(1, len(ws)), n - 1)), key=lambda ls: max(map(len, ls))); f = min(self.fit(l, size, maxw) for l in best)
            if f >= least * size: break
        return best, f

    def block(self, s, x, y, size, maxw, fill="#fff", al="c", rows=3, **k):
        ls, f = self.wrap(s, size, maxw, rows=rows); return "".join(self.tx(l, x, y + (j - (len(ls) - 1) / 2) * f * 1.3, f, fill, al, **k) for j, l in enumerate(ls))

    def dr(self, i, d, c=RED, w=6, **k):
        """a line that draw() can draw"""
        return L(d, c, w, id=i, pathLength=1, style="stroke-dasharray:1;stroke-dashoffset:1", **k)

    def pic_in(self, src, x, y, w, h, fit="xMidYMid slice", **k):
        return f'<image href="{src}" x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" preserveAspectRatio="{fit}"{at(k)}/>'

    def _own(self, sid, s):
        """shared gradients and glows are defined once per page; a drawing's own ones get the scene's name; pictures are copied into the project"""
        for n in set(re.findall(r"url\(#([\w-]+)\)", s)):
            if n in DEFS: self._defs.add(n); s = s.replace(f"url(#{n})", f"url(#bl-{n})")
            elif n[:3] != "bl-": s = s.replace(f"url(#{n})", f"url(#{sid}-{n})").replace(f'id="{n}"', f'id="{sid}-{n}"')
        for n in set(re.findall(r"@@([\w-]+)@@", s)):
            os.makedirs(os.path.join(self.P, "assets", "bl"), exist_ok=True); shutil.copy(os.path.join(HOME, "pics", n + ".png"), os.path.join(self.P, "assets", "bl")); s = s.replace(f"@@{n}@@", f"assets/bl/{n}.png")
        return s

    def art(self, sid, t0, t1, body, label, glow="w", under="", over="", fade=False, out=False, **k):
        """a drawing as a page of the stage. body = SVG in 1080 x 720; under / over = HTML in the same space, behind / before it. glow: "w" "r" "g" or None. fade: soft top and bottom edges, for a drawing larger than the board.
        In the light theme the board is a dark screen on the light ground, because the drawings live from light on black; what is larger than the screen is cut at its edge, always: since the drawings are smaller, a line that ends just outside the screen looks like a mistake (out is kept for old scripts)"""
        lt = self.theme == "light"; s, y0 = BOARD[self.theme]; a, b = (84, 640) if fade is True else fade or (0, 0); m = f"linear-gradient(transparent {max(0, a - 80)}px,#000 {a}px,#000 {b}px,transparent {min(720, b + 76)}px)"
        gl = E(540, 360, 620, 430, f"url(#L{glow})") if glow else ""
        glow = self._own(sid, '<svg width="1240" height="720" viewBox="-80 0 1240 720" style="left:-80px;top:0;overflow:visible">' + gl + "</svg>") if gl else ""
        inner = ('<div class="plt"></div>' if lt else "") + ('<div class="cut">' if lt else '<div class="sd">') + f'<div class="bd" style="left:{540 - 540 * s:.1f}px;top:{y0}px;transform:scale({s})">{glow}{under}<svg width="1240" height="720" viewBox="-80 0 1240 720" style="position:absolute;left:-80px;top:0;overflow:visible{f";-webkit-mask-image:{m};mask-image:{m}" if fade else ""}">{self._own(sid, body)}</svg>{over}</div></div>'
        self.__dict__.setdefault("_arts", {})[sid] = (self._own(sid, body), fade, bool(under or over), t0, t1); self.scene(sid, t0, t1, inner, label, dark=True, **k)

    # ---- one page that stays, and a view that moves over it (kit/storyboard.py: every move is explained there)
    EDGE = (44, 700)                 # the soft top and bottom edge of such a page: a close view never touches the title or the caption
    def _lens(self, sid):
        """the drawing of a scene goes behind the view: the drawing, its light far behind (it follows only 30 % of the way, which gives the depth), wider side edges so that no letter is cut"""
        body, fade, more, t0, t1 = self._arts[sid]; body = next((b for b in (body, body.replace("@", "&#64;")) if any(b in h for h in self.html)), None)
        if sid in self.fx.pages: self.fx.pages[sid]["drift"] = False      # here the view moves
        if more or not body: raise BuildError(f"{sid}: the view cannot move over this scene, a part of it is not in the drawing (orbit, prompt, audience, hub, proof, solid)")
        i = next(n for n, h in enumerate(self.html) if body in h); h = self.html[i]; follow = []; a, b = self.EDGE; m = f"linear-gradient(transparent 0,#000 {a}px,#000 {b}px,transparent 720px)"
        if f'id="{sid}cam"' not in body: h = h.replace(body, f'<g id="{sid}cam">{body}</g>')
        if not fade: h = re.sub(rf'(left:-80px;top:0;overflow:visible)(">(?=<g id="{sid}cam">))', rf"\1;-webkit-mask-image:{m};mask-image:{m}\2", h)
        lit = 'viewBox="-80 0 1240 720" style="left:-80px;top:0;overflow:visible"><ellipse'
        if h.count(lit) == 1: h = h.replace(lit, lit + f' id="{sid}back"'); follow = [(f"#{sid}back", lambda v: {"x": 0, "y": round(.3 * (v["y"] + (v["scale"] - 1) * 345), 2), "scale": round(1 + .3 * (v["scale"] - 1), 3)}, {"transformOrigin": "50% 50%"})]
        self.html[i] = h.replace('<div class="sd">', '<div class="sd wide">'); css = "linear-gradient(90deg,transparent 32px,#000 92px,#000 988px,transparent 1048px)"; css = f".sd.wide{{-webkit-mask-image:{css};mask-image:{css}}}"
        if css not in self.css: self.add_css(css)
        return dict(follow=follow, sgn=self.sgn, seen=self.vis.append, t0=t0, t1=t1)

    def story(self, sid, t0, t1, parts, label="storyboard", over=(), sounds=True, **k):
        """one page that stays: {"name": (its drawing around 0,0, width, height)}, on the board of 1080 x 720. Returns the page: put, to, row, room, rise, hide, reveal, show, dim, gone, back, look, everything (storyboard.py)"""
        t0, t1 = self.t(t0), min(self.t(t1), self.T); B = Board(self, sid, t0, t1, parts, over=over, sounds=sounds, sgn=self.sgn, seen=self.vis.append); self.art(sid, t0, t1, f'<g id="{sid}cam">{B.svg()}</g>', label, fade=self.EDGE, **{"stay": t1 > self.T - .02, **k}); B.follow = self._lens(sid)["follow"]; return self._board(B)

    def camera(self, sid, sounds=True):
        """the view over a scene that is already there (pic, move, spine, pages ...): V = K.camera("p2"); V.look(12.4, (700, 300), 1.35); V.look(14.6)"""
        return self._board(View(self, sid, sounds=sounds, **self._lens(sid)))

    # how a part enters: it fades in where it stands, or from a few pixels away. Nothing flies across the page, nothing springs back
    HOW = {"pop": ({"opacity": 0, "scale": .94}, "power2.out", .46), "fade": ({"opacity": 0}, "none", .25), "clear": ({"opacity": PALE}, "power1.out", .2), "drop": ({"opacity": 0, "y": -36}, "power2.out", .5), "fall": ({"opacity": 0, "y": -48}, "power2.out", .56),
           "rise": ({"opacity": 0, "y": 36}, "power2.out", .5), "slam": ({"opacity": 0, "scale": 1.08}, "power2.out", .36), "swing": ({"opacity": 0, "rotation": -3}, "power2.out", .7), "left": ({"opacity": 0, "x": -44}, "power2.out", .52), "right": ({"opacity": 0, "x": 44}, "power2.out", .52),
           "growx": ({"scaleX": 0}, "power2.inOut", .6), "growy": ({"scaleY": 0}, "power2.inOut", .6)}
    NEAR = {"x": 48, "y": 48, "rotation": 5, "scale": .08}      # the farthest a part may start from its place (scale: .92 to 1.08)
    REST = {"opacity": 1, "x": 0, "y": 0, "scale": 1, "scaleX": 1, "scaleY": 1, "rotation": 0, "filter": "blur(0px)"}

    def into(self, sel, t, how="pop", o=None, sound="pop", why="", d=None, db=0.0, ease=None, far=False, **frm):
        """a part of a drawing enters. how: a name from HOW ("slide" = from the reading side); more start values as keywords (rotation=-4), kept within NEAR. far: this part is the one that travels (a letter, a magnet): it may come from
        further away, one such part in a picture. o = the point it grows or turns from, on the board; none = its own middle"""
        if not far: frm = {k: max(1 - self.NEAR["scale"], min(1 + self.NEAR["scale"], v)) if k == "scale" else max(-self.NEAR[k], min(self.NEAR[k], v)) if k in self.NEAR else v for k, v in frm.items()}
        how = {"slide": "right" if self.ar else "left", "back": "left" if self.ar else "right"}.get(how, how); a, e, dd = self.HOW[how]; a = {**a, **frm}; org = {"svgOrigin": f"{o[0]:.1f} {o[1]:.1f}"} if o else {"transformOrigin": "50% 50%"}
        self.ft(sel, {**a, **org}, {**{k: self.REST[k] for k in a}, "duration": max(d or dd, .12 if how in ("fade", "clear") else .34), "ease": ease or e}, t); self.vis.append(t)
        if how == "slam" and self.fx.full: self.fx.shock(sel, t + dd)
        if sound: self.sfx(sound, t + (.05 if not self.fx.full else dd) * (how == "slam"), why or sel, gap=.18, db=db)

    def _origin(self, sel, *vs):
        """the point a part grows or turns from is told to GSAP once, while the part stands still: given again on a moved part it is read in the moved space, and the part jumps.
        "50% 50%" is only the default: it gives way to a real point"""
        out, turns = [], any(k in v for v in vs for k in ("scale", "scaleX", "scaleY", "rotation"))
        for v in vs:
            v = dict(v)
            for k in ("svgOrigin", "transformOrigin"):
                if k not in v: continue
                o = v.pop(k); o = (k, " ".join(f"{float(x):g}" for x in o.split()) if k == "svgOrigin" else o); weak = o[1] == "50% 50%"
                if weak and not turns: continue
                line = f'gsap.set("{sel}", {json.dumps(dict([o]))});'; had = self._orgs.get(sel)
                if had is None: self._orgs[sel] = (o, len(self.base)); self.base.append(line)
                elif had[0] != o and had[0][1] == "50% 50%": self._orgs[sel] = (o, had[1]); self.base[had[1]] = line
                elif had[0] != o and not weak: raise BuildError(f"{sel} turns around two points: {had[0][1]} and {o[1]}")
            out.append(v)
        return out

    def _soft(self, to):
        """no movement of this style springs back or bounces, also one written in a video's own script"""
        if self.fx.full: return self.fx.ease(to)
        e = str(to.get("ease", "")); e = "power2.out" if re.match(r"(back|elastic|bounce)\.out", e) else "power2.inOut" if re.match(r"(back|elastic|bounce|power[34])\.in", e) and "inOut" not in e else e; return {**to, "ease": e} if e else to

    def ft(self, sel, frm, to, at):
        self.__dict__.setdefault("_land", []).append((sel.lstrip("#"), at, at + to.get("duration", 0))); ArReel.ft(self, sel, *self._origin(sel, frm, self._soft(to)), at)

    def too_late(self, pages, rest=.2):
        """parts that are still arriving when their page goes: nobody sees them. pages = [(sid, t0, t1), ...]; one line for each page"""
        out = []
        for sid, t0, t1 in pages:
            if t1 >= self.T - .05: continue
            l = [(b, a, s) for s, a, b in self.__dict__.get("_land", []) if re.fullmatch(re.escape(sid) + r"[A-Za-z]\w*", s) and t0 <= a < t1 and b > t1 - rest]
            if l: b, a, s = max(l); out.append(f"  TOO LATE: {sid} goes at {t1:.2f} s, but {s} arrives from {a:.2f} to {b:.2f}. Give the page {b + 1 - t1:.1f} s more, or bring that part earlier")
        return out


    def tween(self, sel, frm, to, at): ArReel.tween(self, sel, *self._origin(sel, frm, self._soft(to)), at)

    def st(self, sel, props, at): ArReel.st(self, sel, *self._origin(sel, props), at)

    def go(self, sel, t, frm, to, d=.45, ease="power2.out", o=None, **k):
        """a part that is already there moves or changes"""
        org = {"svgOrigin": f"{o[0]:.1f} {o[1]:.1f}"} if o else {"transformOrigin": "50% 50%"}; self.tween(sel, {**frm, **org}, {**to, "duration": d, "ease": ease, **k}, t)

    def hit(self, sel, t, to=1.04, d=.26, n=1, o=None):
        """one soft breath: pressed, or "this one". it happens once, whatever n says"""
        self.go(sel, t, {"scale": 1}, {"scale": max(.95, min(1.04, to))}, max(.24, d), "sine.inOut", o, yoyo=True, repeat=1); self.vis.append(t)

    def label_(self, i, s, x, y, size, maxw=600, tone="r", w=None):
        """a red (green, dark) label with white words, its middle at x, y"""
        f = self.fit(s, size, maxw - size * 1.1); w = w or self.wd(s, f) + size * 1.1; h = size * 1.62; fill, glow = {"r": ("url(#r)", "url(#gr)"), "g": ("url(#g)", "url(#gg)"), "k": ("url(#k)", "url(#sh)")}[tone]
        return f'<g id="{i}">' + R(x - w / 2, y - h / 2, w, h, h * .26, fill, filter=glow, **({"stroke": "url(#ed)", "stroke_width": 2.5} if tone == "k" else {})) + (R(x - w / 2 + 2, y - h / 2 + 2, w - 4, h * .45, h * .26 - 2, "url(#gl)") if tone != "k" else "") + self.tx(s, x, y, f) + "</g>"

    # ---- the scene types (numbers = the table in STYLE.md)
    def obj(self, sid, t0, t1, src, label="", tilt=-7):
        """a real picture or document: a print that swings in on its pin, then a red thread pulls tight"""
        t0, t1 = self.t(t0), self.t(t1); a, b = Image.open(self._find(src, [], "the picture")).size; k = min(640 / a, 540 / b); w, h = a * k, b * k; fw, fh = w + 48, h + 84; x, y = 540, 376; px, py = x - 6, y - fh / 2 + 20; g = self.gid(sid)
        self.art(sid, t0, t1, g("b", rot(x + 56, y + 2, 8, R(-fw / 2, -fh / 2, fw, fh, 8, "url(#kd)", stroke="#4a4a52", stroke_width=2))) + g("p", rot(x, y, -3, paper(-fw / 2, -fh / 2, fw, fh, 8), self.pic_in(src, -w / 2, -fh / 2 + 50, w, h, "none")))
                 + self.dr(f"{sid}u", f"M-90,{py + 190:.0f}C140,{py + 150:.0f} 370,{py + 34:.0f} {px:.0f},{py:.0f}", RED, 6) + self.dr(f"{sid}v", f"M{px:.0f},{py:.0f}C{px + 170:.0f},{py - 26:.0f} 900,{py + 60:.0f} 1170,{py - 40:.0f}", RED, 6) + g("n", E(px + 9, py + 20, 21, 9, "#000", opacity=".5"), C(px, py, 25, "url(#ballr)")), label or "real object", None, out=True)
        self.into(f"#{sid}b", t0 + .06, "fade", None, None); self.into(f"#{sid}n", t0, "drop", None, None, d=.2); self.into(f"#{sid}p", t0, "swing", (px, py), "whoosh-soft", "the picture swings in", rotation=3 * tilt); self.draw(f"#{sid}u", t0 + .5, .4, "swipe", "red thread"); self.draw(f"#{sid}v", t0 + .86, .4, None)

    def phone(self, sid, t0, t1, src=None, inner="", x=CX, tag=None, t_tag=None, label="phone", likes=None):
        """a phone turned towards us with a video, a picture or drawn UI (inner = HTML, 310 x 636). likes: hearts fly out of it (default: only when it shows a video or picture)"""
        t0, t1 = self.t(t0), self.t(t1); w, h = 334, 660; v = "position:absolute;inset:0;width:100%;height:100%;object-fit:cover"; likes = bool(src) if likes is None else likes; x = 540 + (x - CX) / .94; g = self.gid(sid); tt = self.t(t_tag) if t_tag is not None else t0 + .6
        body = (f'<video id="{sid}v" src="{src}" muted playsinline data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{5 + len(self.scenes) % 4}" style="{v}"></video>' if src and src.endswith((".mp4", ".webm")) else f'<img src="{src}" style="{v}">' if src else inner); s = self.sgn
        ph = f'<div id="{sid}p" class="abs" style="left:{x - w / 2:.0f}px;top:28px;width:{w}px;height:{h}px"><div style="position:absolute;inset:0;transform:matrix(.96,{.13 * s:.2f},{-.09 * s:.2f},.97,0,0);border-radius:58px;background:#0b0b0d;border:4px solid #8a8a95;padding:10px;box-shadow:{-9 * s}px 6px 0 #2a2a2f,{-18 * s}px 12px 0 #09090a,0 34px 60px rgba(0,0,0,.8)"><div style="position:relative;width:100%;height:100%;border-radius:46px;overflow:hidden;background:#17171a">{body}<div class="abs" style="inset:0;background:linear-gradient(115deg,rgba(255,255,255,.13) 0 34%,transparent 34.2%)"></div></div><div class="abs" style="left:50%;top:24px;width:96px;height:26px;margin-left:-48px;border-radius:14px;background:#000"></div></div></div>'
        hs = [(272, 90, 14, 1.35, 1), (344, -40, -10, 2.1, 1), (268, -180, 12, .95, .6), (398, 196, 8, .85, .75)] if likes else []; tg = self.label_(f"{sid}g", tag, x + self.X(400) - 540, 560, 50, 460) if tag else ""
        self.art(sid, t0, t1, "".join(g(f"h{j}", rot(x + (-s * dx), 330 + dy, a, P(heart, "url(#ballr)", filter="url(#gr)" if o == 1 else None), s=z, opacity=o)) for j, (dx, dy, a, z, o) in enumerate(hs)) + (g("c", i3("3d-chat", x + s * 300, 200, 190)) if likes else "") + tg, label, "r", under=ph)
        self.ft(f"#{sid}p", {"opacity": 0, "y": 36}, {"opacity": 1, "y": 0, "duration": .36, "ease": "power3.out"}, t0); self.vis.append(t0); self.sfx("whoosh-soft", t0, "phone slides up")
        for j in range(len(hs)): self.into(f"#{sid}h{j}", t0 + .8 + .22 * j, "rise", None, "pop" if j == 0 else None, "hearts")
        if likes: self.into(f"#{sid}c", t0 + .6, "pop", None, None)
        if tag: self.into(f"#{sid}g", tt, "pop", None, "pop", "tag")

    def orbit(self, sid, t0, t1, center, items, r=262, size=116, turn=36, label="orbit", pick=None, t_pick=None):
        """people / videos circling one thing, passing in front of it and behind it; after two thirds of the scene they have softly come to rest. center = HTML, items = [(icon or picture, t), ...]; pick = the one that turns red at t_pick"""
        t0, t1 = self.t(t0), self.t(t1); n = len(items); rx, ry, tl = 424, 196, math.radians(-10 * -self.sgn); rad = min(98, 360 / n + 22); g = self.gid(sid); N = 24; back, front = [], []; jobs = []
        place = lambda a: (540 + rx * math.cos(a) * math.cos(tl) - ry * math.sin(a) * math.sin(tl), 360 + rx * math.cos(a) * math.sin(tl) + ry * math.sin(a) * math.cos(tl), .86 + .16 * math.sin(a))
        for k, (icn, t) in enumerate(items):
            a0 = math.radians(26) + self.sgn * 2 * math.pi * k / n; path = [place(a0 + self.sgn * math.radians(turn) * j / N) for j in range(N + 1)]; dep = [math.sin(a0 + self.sgn * math.radians(turn) * j / N) >= 0 for j in range(N + 1)]
            face_ = (f'<clipPath id="q{k}"><circle r="{rad - 5:.0f}"/></clipPath>' + self.pic_in(icn, -rad, -rad, 2 * rad, 2 * rad, clip_path=f"url(#q{k})")) if "." in icn else ic(icn, 0, 0, rad * 1.1)
            for w, lst in (("a", back), ("b", front)): lst.append(g(f"s{k}{w}", g(f"i{k}{w}", disc(0, 0, rad), face_ if w == "b" else face_.replace(f"q{k}", f"q{k}a"), (g(f"r{k}{w}", disc(0, 0, rad, "url(#ballr)", "url(#gr)"), ic(icn, 0, 0, rad * 1.1, "#fff", "#fff")) if k == pick and "." not in icn else ""))))
            jobs.append((k, self.t(t), path, dep))
        ring = lambda f: rot(540, 360, -10 * -self.sgn, L(f"M{-rx},0A{rx},{ry} 0 0 {0 if f else 1} {rx},0", "#8e8e99" if f else "#44444c", 4 if f else 2.5))
        c = f'<div id="{sid}c" class="abs mid" style="left:350px;top:170px;width:380px;height:380px"><div style="zoom:1.45" class="mid"><div style="position:relative;width:160px;height:160px" class="mid">{center}</div></div></div>'
        self.art(sid, t0, t1, g("o", ring(0), "".join(back)), label, "w", over=c + f'<svg width="1240" height="720" viewBox="-80 0 1240 720" style="position:absolute;left:-80px;top:0;overflow:visible">{self._own(sid, g("f", ring(1), "".join(front)))}</svg>')
        D = (t1 - t0) * .68; self.into(f"#{sid}c", t0, "pop", why="centre"); [self.into(f"#{sid}{q}", t0, "fade", None, None, d=.3) for q in "of"]
        for k, t, path, dep in jobs:
            for w, on in (("a", False), ("b", True)):
                q = f"#{sid}s{k}{w}"; self.st(q, {"x": path[0][0], "y": path[0][1], "scale": path[0][2], "opacity": int(dep[0] == on), "svgOrigin": "0 0"}, 0); self.into(f"#{sid}i{k}{w}", t, "pop", (0, 0), "pop" if on else None, "orbit item")
                self.js(f'tl.to("{q}", {json.dumps(dict(keyframes=dict(x=[round(p[0], 1) for p in path], y=[round(p[1], 1) for p in path], scale=[round(p[2], 3) for p in path], easeEach="none"), duration=round(D, 3), ease="power1.out"))}, {t0:.3f});')
                for j in range(1, N + 1):
                    if dep[j] != dep[j - 1]: self.st(q, {"opacity": int(dep[j] == on)}, t0 + D * (1 - math.sqrt(1 - (j - .5) / N)))
        if pick is not None: tp = self.t(t_pick) if t_pick is not None else jobs[pick][1] + .3; [self.into(f"#{sid}r{pick}{w}", tp, "fade", None, "impact" if w == "b" else None, "this one") for w in "ab"]

    def funnel(self, sid, t0, t1, levels, final=None, label="funnel", blur=True):
        """a real funnel: people drop in, each level lights up and is named (blur: the names wait in a pale tone, else a level comes with its word), the sale comes out below. levels = [(text, t), ...] (up to 4), final = (text, t)"""
        t0, t1 = self.t(t0), self.t(t1); n = len(levels); g = self.gid(sid); bot = 612 if final else 690; gap = 22; lh = (bot - 176 - gap * (n - 1)) / n; wy = lambda y: 392 - (y - 176) / (bot - 176) * 270; back, bod, tt = [], [], []
        for k, (s, t) in enumerate(levels):
            y1 = 176 + k * (lh + gap); y2 = y1 + lh; w1, w2 = wy(y1), wy(y2); d = f"M{540 - w1:.0f},{y1:.0f}A{w1:.0f},{w1 * .17:.0f} 0 0 0 {540 + w1:.0f},{y1:.0f}L{540 + w2:.0f},{y2:.0f}A{w2:.0f},{w2 * .17:.0f} 0 0 1 {540 - w2:.0f},{y2:.0f}Z"
            back.append(E(540, y1, w1, w1 * .17, "#4a0508") + E(540, y1, w1 - 10, w1 * .17 - 6, "#1c0508")); bod.append(P(d, "url(#kh)", stroke="#6a6a74", stroke_width=2) + g(f"l{k}", P(d, "url(#rh)"))); tt.append(self.tx(s, 540, y1 + lh / 2 + w1 * .085, min(58, lh * .46), maxw=w2 * 1.55, id=f"{sid}x{k}")); self.t(t)
        ppl = [(330, 78, 46), (430, 48, 38), (520, 90, 50), (640, 54, 40), (735, 88, 46), (250, 114, 40), (820, 120, 38), (590, 122, 42), (420, 126, 42)]
        fin = self.label_(f"{sid}f", final[0], 540, 676, 42, 340, "g") if final else ""
        self.art(sid, t0, t1, g("g0", back[0]) + "".join(g(f"p{j}", bust(x, y, s, "#fff" if j % 3 else "#b9b9c4")) for j, (x, y, s) in enumerate(ppl)) + g("h0", bod[0]) + "".join(g(f"g{k}", back[k], bod[k]) for k in range(1, n)) + "".join(tt) + fin, label, "r", keys=[self.t(t) + .4 for _, t in levels])
        for k, (_, t) in enumerate(levels):
            t = self.t(t); e = t0 + .1 * k if blur else max(t0, t - .1)
            for q in ("g0", "h0") if k == 0 else (f"g{k}",): self.into(f"#{sid}{q}", e, "drop", None, "click" if k == 0 and q == "g0" else None, "funnel")
            self.into(f"#{sid}l{k}", t, "fade", None, None, d=.2); self.into(f"#{sid}x{k}", t, "clear" if blur else "pop", None, "click", "level named")
        for j, (x, y, s) in enumerate(ppl):
            self.into(f"#{sid}p{j}", t0 + .4 + .07 * j, "drop", None, "swipe" if j == 0 else None, "people drop in")
            if j % 2 == 0 and n > 1: k = 1 + (j // 2) % (n - 1); self.go(f"#{sid}p{j}", max(self.t(levels[k][1]) - .06, t0 + .92 + .07 * j), {"y": 0}, {"y": 190}, .45, "power2.inOut")      # never before they have landed
        if final: self.into(f"#{sid}f", self.t(final[1]), "drop", None, "success", "end of the funnel", y=-90)

    def rows(self, sid, t0, t1, items, bad=(), good=(), label="list", num=True, y=None, blur=True):
        """a list as thick slabs: the one being said comes forward in red, then steps back with its tick or cross. items = [(text, t), ...]; bad / good = indexes with a cross / a tick"""
        t0, t1 = self.t(t0), self.t(t1); n = len(items); g = self.gid(sid); gap = 24; hh = min(158, (650 - gap * (n - 1)) / n); y0 = 356 - (n * hh + (n - 1) * gap) / 2; h = []
        slab = lambda y, f, e, on: R(80, y + 16, 920, hh, 26, e) + R(80, y, 920, hh, 26, f, stroke="url(#ed)", stroke_width=2.5) + R(83, y + 3, 914, hh * .42, 22, "url(#gl)", opacity=".5")
        for k, (s, t) in enumerate(items):
            y = y0 + k * (hh + gap); c = y + hh / 2; num_ = lambda col: self.tx(str(k + 1), self.X(920), c, hh * .78, col) if num else ""; mk = (bad_ if k in bad else ok)(self.X(158), c, min(44, hh * .3)) if k in bad or k in good else ""
            h.append(g(f"r{k}", g(f"z{k}", slab(y, "url(#k)", "#0c0c0e", 0), num_("#8e8e99"), g(f"h{k}", slab(y, "url(#r)", "#6a070c", 1), num_("#fff"), filter="url(#gr)"), g(f"x{k}", self.tx(s, self.X(840 if num else 950), c, min(64, hh * .5), al="s", maxw=(840 if num else 950) - (230 if mk else 120))), g(f"m{k}", mk) if mk else "")))
        self.art(sid, t0, t1, "".join(h), label, "r", keys=[self.t(t) + .4 for _, t in items]); ts = [self.t(t) for _, t in items]
        for k, t in enumerate(ts):
            o = (540, y0 + k * (hh + gap) + hh / 2); self.into(f"#{sid}r{k}", t0 + .1 * k if blur else t, "fade", None, "swipe" if k == 0 or not blur else None, "row"); self.into(f"#{sid}x{k}", t, "clear" if blur else "fade", None, "click", "row named")
            self.ft(f"#{sid}z{k}", {"scale": .95, "svgOrigin": f"{o[0]} {o[1]}"}, {"scale": 1, "duration": .36, "ease": "power2.out"}, t); self.into(f"#{sid}h{k}", t, "fade", None, None, d=.2)
            if k + 1 < n: self.go(f"#{sid}z{k}", ts[k + 1] - .04, {"scale": 1}, {"scale": .95}, .36, "power2.inOut", o); self.go(f"#{sid}h{k}", ts[k + 1] - .04, {"opacity": 1}, {"opacity": 0}, .24, "none")
            if k in bad or k in good: self.into(f"#{sid}m{k}", t + .4, "pop", None, "error" if k in bad else "success", "mark", db=-4)

    def script(self, sid, t0, t1, head, lines, x=None, w=None, h=None, label="script page"):
        """a written page. lines = [None (grey bar) | (text, t, None | "red" | "green"), ...]. The green line lands in the page; the red one is bad: it runs off the page"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); q = lambda v: v if self.ar else -v; hs = [92 if l else 46 for l in lines]; z = min(1, 470 / sum(hs)); y = -186; b, r = [], []
        for k, l in enumerate(lines):
            hh = hs[k] * z; c = y + hh / 2; y += hh
            if l is None: v = [490, 400, 460, 330, 430][k % 5]; b.append(f'<g id="{sid}l{k}">' + R(246 - v if self.ar else -246, c - 8, v, 16, 8, "#c3c3cd") + "</g>"); continue
            f = 48 * min(1, z * 1.1)
            if l[2] == "red":
                f = min(f, self.fit(l[0], f, 620)); e = min(-320, 222 - self.wd(l[0], f) - 60); bx = lambda x1, x2, *a, **kk: R(min(q(x1), q(x2)), *([a[0], abs(x1 - x2)] + list(a[1:])), **kk)
                r.append(g(f"h{k}", bx(246, -900, c - 42 * z, 84 * z, 12, "url(#r)"), filter="url(#gr)") + g(f"l{k}", self.tx(l[0], q(222), c, f, al="s")) + g(f"e{k}", L(f"M{q(e):.0f},{c:.0f}H{q(-900)}", "rgba(255,255,255,.55)", 12, stroke_dasharray="2 34")))
            else:
                f = min(f, self.fit(l[0], f, 440)); wt = self.wd(l[0], f) + 44; b.append((g(f"h{k}", R(246 - wt if self.ar else -246, c - 39 * z, wt, 78 * z, 12, "url(#g)", filter="url(#gg)")) if l[2] else "") + g(f"l{k}", self.tx(l[0], q(224), c, f, "#fff" if l[2] else "#17171a", al="s")))
        cx = self.X(620); a = 2 * -self.sgn; o = (cx + q(246), 360)
        self.art(sid, t0, t1, g("p", rot(cx, 360, a, paper(-300, -320, 600, 660, 12), self.tx(head, 0, -246, 64, "#17171a", f="sf", maxw=520), "".join(b))) + rot(cx, 360, a, "".join(r)), label, "w", keys=[self.t(l[1]) + .5 for l in lines if l] or None, out=True)
        self.into(f"#{sid}p", t0, "slide", None, "panel", "page slides in", rotation=8 * -self.sgn)
        for k, l in enumerate(lines):
            if l is None: self.ft(f"#{sid}l{k}", {"scaleX": 0, "transformOrigin": "100% 50%" if self.ar else "0% 50%"}, {"scaleX": 1, "duration": .4, "ease": "power2.out"}, t0 + .2 + .08 * k); continue
            t = self.t(l[1]); self.into(f"#{sid}l{k}", t + (.05 if l[2] else 0), "fade", None, None if l[2] else "typing", "line typed", d=.1)
            if l[2]: self.ft(f"#{sid}h{k}", {"scaleX": 0, "transformOrigin": "100% 50%" if self.ar else "0% 50%"}, {"scaleX": 1, "duration": .45 if l[2] == "green" else .9, "ease": "power2.out" if l[2] == "green" else "power1.out"}, t); self.vis.append(t); self.sfx("error" if l[2] == "red" else "success", t + .06, "line marked", db=-4)
            if l[2] == "red": self.into(f"#{sid}e{k}", t + .7, "fade", None, None)

    def graph(self, sid, t0, t1, name, value=None, t_value=None, up=True, label="graph"):
        """growth: the line climbs, dips, then bursts through the corner of its frame (up=False: down, red). value = only a number the speaker says"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); F_ = lambda y: y if up else 800 - y; tv = self.t(t_value) if t_value is not None else t0 + .5; pts = [(130, 566), (300, 486), (430, 520), (600, 360), (720, 398), (884, 172)]; pts = [(x, F_(y)) for x, y in pts]; d = line(pts); c = ("#17a34a", "#4ade80", "#d8ffe6", "g") if up else ("#B00D14", "#FF3A42", "#ffc9cb", "r"); ar_ = -53 if up else 53; tip = (896, F_(156))
        ty = (212, 320) if up else (588, 480)
        self.art(sid, t0, t1, g("p", R(90, 150, 760, 500, 30, "url(#k)", stroke="url(#ed)", stroke_width=2.5, filter="url(#sh)"), *[L(f"M130,{y}H810", "rgba(255,255,255,.10)", 2) for y in (240, 330, 420, 510, 600)]) + g("a", P(d.replace(f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}", f"L812,{F_(271)}") + "V616H130Z", "url(#fg)" if up else "url(#fr)", opacity=".8"))
                 + self.tx(name, 128, ty[0], 46, "#c9c9d2", "l", maxw=460) + (g("v", self.tx(value, 128, ty[1], 132, al="l", maxw=430)) if value else "") + self.dr(f"{sid}l", d, c[0], 40, filter=f"url(#g{c[3]})") + self.dr(f"{sid}m", d, c[1], 24) + self.dr(f"{sid}n", d, c[2], 5, transform="translate(-3 -9)", opacity=".85")
                 + g("d", rot(*tip, ar_, P("M-34,-74L82,0L-34,74Z", c[1], stroke=c[0], stroke_width=16, stroke_linejoin="round"), filter=f"url(#g{c[3]})")), label, c[3])
        self.into(f"#{sid}p", t0, "fade", None, "panel", "graph panel"); [self.draw(f"#{sid}{q}", t0 + .3, 1.3, "whoosh-soft" if q == "l" else None, "curve") for q in "lmn"]; self.into(f"#{sid}a", t0 + 1.4, "fade", None, None, d=.4); self.into(f"#{sid}d", t0 + 1.46, "pop", tip, "impact", "it leaves its frame", db=-3)
        if value: self.into(f"#{sid}v", tv, "pop", None, "data", "number")

    def profile(self, sid, t0, t1, name, stats=(), button=None, t_button=None, pic=None, label="profile card"):
        """a personal brand: a name badge on a red ribbon drops in, swings and settles. stats = [(text, t), ...] up to 3"""
        t0, t1 = self.t(t0), self.t(t1); n = max(1, len(stats)); g = self.gid(sid); o = (540, -10)
        av = ('<clipPath id="av"><circle cx="0" cy="176" r="82"/></clipPath>' + (self.pic_in(pic, -82, 94, 164, 164, clip_path="url(#av)") if pic else G(bust(0, 160, 116, "#f2f2f5"), clip_path="url(#av)")))
        self.art(sid, t0, t1, g("p", P("M400,-60H470L560,150H520Z", "#8E0A10"), P("M680,-60H610L520,150H560Z", "url(#r)"), R(508, 130, 64, 54, 12, "url(#st)"), rot(540, 180, -3, G(R(-250, 0, 500, 510, 36, "#050506", transform="translate(0 14)"), R(-250, 0, 500, 510, 36, "url(#k)", stroke="url(#ed)", stroke_width=3), filter="url(#sh)"), R(-48, 22, 96, 18, 9, "#050506"), P("M-250,66H250V170H-250Z", "url(#r)"),
                 C(0, 176, 96, "#fff"), C(0, 176, 84, "url(#ballr)"), av, self.tx(name, 0, 312, 70, maxw=440), *[g(f"s{k}", self.tx(s, (1 if self.ar else -1) * ((n - 1) / 2 - k) * 460 / n, 380, 46, maxw=440 / n)) for k, (s, _) in enumerate(stats)], (g("b", R(-190, 418, 380, 72, 36, "url(#r)"), R(-187, 421, 374, 32, 32, "url(#gl)"), self.tx(button, 0, 454, 46, maxw=320)) if button else ""))), label, "r", fade=(56, 718))
        self.into(f"#{sid}p", t0, "swing", o, "panel", "the badge comes in", y=-40, rotation=3, d=.6)
        for k, (_, t) in enumerate(stats): self.into(f"#{sid}s{k}", self.t(t), "clear", None, "tick", "stat")
        if button: tb = self.t(t_button) if t_button is not None else t0 + 1; self.into(f"#{sid}b", tb, "pop", None, "click", "button"); self.hit(f"#{sid}b", tb + .6)

    def prompt(self, sid, t0, t1, words, t_send=None, name="Claude", y=CY, label="prompt box", mark=None, cross=None, reply=None):
        """a prompt being typed. words = [(text, t), ...]; t_send = the arrow is pressed. cross = the time it fails: the arrow to the answer breaks and a stiff line drops (reply = that line's words, else grey bars)"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); X = self.X; al, op = self.al, self.op; tot = sum(self.wd(w, 74) for w, _ in words) + 20 * len(words); two = tot > 1080 and not cross; f = 74 * min(1, (600 if cross else 1250 if two else 730) / tot); ly, lh = (50, 176) if cross else (232, 330)
        wh = f'<div class="abs tx" style="{al}:{150 if not cross else 176}px;width:{760 if not cross else 640}px;top:{ly + (lh / 2 if cross else 84) - f * (.68 if not two else 1.3):.0f}px;font-size:{f:.0f}px;white-space:normal;text-align:{al}">' + " ".join(f'<span id="{sid}w{k}" style="display:inline-block">{bidi(w)}</span>' for k, (w, _) in enumerate(words)) + "</div>"
        ring = '<linearGradient id="ring" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#D97757"/><stop offset=".45" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".7"/></linearGradient>'
        box = R(110, ly, 860, lh, 46, "#050506", transform="translate(0 18)") + R(110, ly, 860, lh, 46, "url(#k)", stroke="url(#ed)", stroke_width=3)
        if cross is None:
            hd = f'<div id="{sid}n" class="abs mid" style="left:140px;top:44px;width:800px;height:130px;gap:26px;font-size:88px;direction:ltr">{mark or burst(104)}<span style="font-family:{self.FA};font-weight:{self.WA}">{name}</span></div>'
            body = g("p", G(box, filter="url(#sh)"), g("r", ring, R(110, ly, 860, lh, 46, "none", stroke="url(#ring)", stroke_width=6)), self.M(R(884 - 250, 452, 250, 14, 7, "#4c4c55")), g("b", R(X(202) - 52, 446, 104, 88, 26, "#8f4028", transform="translate(0 10)"), R(X(202) - 52, 446, 104, 88, 26, "#D97757"), L(f"M{X(202)},512V470M{X(202) - 18},488L{X(202)},468L{X(202) + 18},488", "#fff", 9)))
            cur = g("k", P("M0,0L0,120L30,92L50,136L74,125L54,82L94,80Z", "#fff", stroke="#0a0a0c", stroke_width=6, stroke_linejoin="round", filter="url(#sh)", transform=f"translate({X(202) + 6} 512)")) if t_send is not None else ""
            self.art(sid, t0, t1, body, label, "w", over=hd + wh + f'<svg width="1080" height="720" viewBox="0 0 1080 720" style="position:absolute;left:0;top:0;overflow:visible">{self._own(sid, cur)}</svg>')
            self.into(f"#{sid}n", t0 + .06, "drop", None, None, y=-60)
        else:
            tc = self.t(cross); tl = self.t(words[-1][1]); stiff = (self.tx(reply, X(844), 590, 54, "#17171a", "s", maxw=500) if reply else self.M(bars(844, 566, [520, 380], 16, 34, "#77777f")))
            body = g("p", G(box, filter="url(#sh)")) + (f'<foreignObject x="{X(222) - 46}" y="{ly + 42}" width="92" height="92">{mark}</foreignObject>' if mark else BST(X(222), ly + 88, 92)) + g("a", P("M508,262H572V336H508Z", "url(#r)")) + g("d", P("M508,420H572V430H640L540,520L440,430H508Z", "#6c6c76")) + g("m", P("M508,330H572V426H508Z", "url(#r)")) + g("s", rot(540, 590, -1.5, R(-330, -72, 660, 144, 14, "url(#w)", filter="url(#sh)")), rot(540, 590, -1.5, G(R(X(272) - 38 - 540, -28, 76, 56, 14, "#17171a"), self.tx("AI", X(272) - 540, 0, 34))), G(stiff)) + g("x", i3("3d-x", 540, 376, 216))
            self.art(sid, t0, t1, body, label, "r", over=wh); self.into(f"#{sid}a", tl + .1, "growy", (540, 262), "swipe", "the arrow leaves", d=.24); self.into(f"#{sid}m", tl + .3, "growy", (540, 330), None, d=.24); self.into(f"#{sid}d", tl + .5, "fade", None, None)
            self.into(f"#{sid}x", tc, "slam", (540, 376), "error", "does not work"); self.go(f"#{sid}m", tc + .15, {"opacity": 1}, {"opacity": 0}, .14, "none"); self.go(f"#{sid}d", tc + .15, {"y": 0, "rotation": 0}, {"y": 6, "rotation": -6 * self.sgn}, .36); self.into(f"#{sid}s", tc + .4, "drop", (540, 662), "impact", "a stiff answer", db=-5)
        self.into(f"#{sid}p", t0, "fade", None, "panel", "prompt box")
        for k, (_, t) in enumerate(words): self.come(f"#{sid}w{k}", self.t(t), "fade", "key", "typed word", d=.12)
        if t_send is not None:
            ts = self.t(t_send); self.sfx("mouse", ts, "send", gap=.1)
            if cross is None: self.into(f"#{sid}k", ts - .5, "fade", None, None, d=.45, ease="power2.out", far=True, x=110, y=90); self.hit(f"#{sid}b", ts, .95); self.into(f"#{sid}r", ts, "fade", None, None, d=.16)
        elif cross is None: self.into(f"#{sid}r", self.t(words[-1][1]), "fade", None, None, d=.2)

    def pipeline(self, sid, t0, t1, nodes, vertical=True, label="pipeline"):
        """steps on one tube: red runs through it from ball to ball. nodes = [(icon, text, t, None | "red" | "green"), ...], 2 to 7 of them; "green" = it worked"""
        t0, t1 = self.t(t0), self.t(t1); n = len(nodes); g = self.gid(sid); X = self.X; top = n // 2 if n > 1 else 1; odd = n % 2 == 1 and n > 1; xs = {1: [820], 2: [850, 440], 3: [880, 590, 300]}.get(top)
        if not xs: raise BuildError(f"pipeline {sid}: {n} steps are too many for one picture (7 at most)")
        pos = [(x, 174, "t") for x in xs] + ([(148, 356, "m")] if odd else []) + ([(x, 538, "b") for x in xs[::-1]] if n > 1 else []); pos = pos[:n]; rad = 96 if top < 3 else 84
        arc1, arc2 = "H330A182,182 0 0 0 148,356", "A182,182 0 0 0 330,538"
        def way(a, b):
            if a[2] == b[2]: return f"M{a[0]},{a[1]}H{b[0]}"
            return f"M{a[0]},{a[1]}" + (arc1 if a[2] == "t" else "") + (arc2 if b[2] == "b" else "") + (f"H{b[0]}" if b[2] == "b" else "")
        full = "M1240,174" + (arc1 + arc2 + f"H{pos[-1][0]}" if n > 1 else f"H{pos[-1][0]}"); segs = [way((1240, 174, "t"), pos[0])] + [way(pos[k - 1], pos[k]) for k in range(1, n)]; col = lambda k: ("#22C55E", "#86efac", "34,197,94") if nodes[k][3] == "green" else ("#E3131B", "#ff8a8e", "227,19,27")
        tube = L(full, "#3a3a41", 62) + L(full, "#141417", 46) + "".join(f'<g style="filter:drop-shadow(0 0 16px rgba({col(k)[2]},.6))">' + self.dr(f"{sid}l{k}", d, col(k)[0], 36) + "</g>" + self.dr(f"{sid}i{k}", d, col(k)[1], 6, opacity=".8", transform="translate(0 -9)") for k, d in enumerate(segs)); b = []
        for k, ((x, y, w), (icn, s, t, tone)) in enumerate(zip(pos, nodes)):
            fill, glow = {"red": ("url(#ballr)", "url(#gr)"), "green": ("url(#ballg)", "url(#gg)")}.get(tone, ("url(#ball)", None)); r_ = rad * (1.12 if tone else 1); b.append(g(f"n{k}", disc(X(x), y, r_, fill, glow), ic(icn, X(x), y, r_ * 1.05, "#fff", "#fff" if tone else RED)))
            wide = 400 if top == 1 else 390 if top == 2 else 270
            b.append(g(f"x{k}", self.block(s, X(280), y + (0 if top < 3 else 28), 58 if top < 3 else 46, 330 if top < 3 else 230, al="e", rows=3 if top < 3 else 1) if w == "m" else self.block(s, X(x), y + r_ + 36, 54 if top < 3 else 46, wide, rows=1)))
        end = {"green": "Lg", "red": "Lr"}.get(nodes[-1][3]); self.art(sid, t0, t1, (E(540, 360, 620, 430, f"url(#{end})", id=f"{sid}e") if end else "") + G(self.M(tube) + "".join(b), transform="translate(0 -16)"), label, "w", keys=[self.t(x[2]) + .4 for x in nodes])
        if end: self.into(f"#{sid}e", self.t(nodes[-1][2]), "fade", None, None, d=.3)
        for k, (_, _, t, tone) in enumerate(nodes):
            t = self.t(t); s0 = max(t0, t - .45); self.draw(f"#{sid}l{k}", s0, .5); self.draw(f"#{sid}i{k}", s0, .5, None); self.into(f"#{sid}n{k}", t, "pop", None, "impact" if tone == "red" else "success" if tone == "green" else "pop", "step"); self.into(f"#{sid}x{k}", t + .08, "fade", None, None, d=.18)

    def chips(self, sid, t0, t1, options, pick=None, t_pick=None, label="options"):
        """a hand of cards to choose from; the pick jumps up in red. options = [(text, t) or (text, t, icon), ...], 2 to 4"""
        t0, t1 = self.t(t0), self.t(t1); n = len(options); g = self.gid(sid); step = {2: 380, 3: 300, 4: 246}.get(n, 246); z = 1.12 if n < 4 else .92; h = {}
        def card(on, s, icn):
            words = self.tx(s, 0, 112, 52, "#fff" if on else "#d6d6de", maxw=214) if icn else self.block(s, 0, 0, 62, 214, "#fff" if on else "#d6d6de"); return R(-128, -178, 256, 356, 28, "#5c060a" if on else "#0a0a0c", transform="translate(0 12)") + R(-128, -178, 256, 356, 28, "url(#r)" if on else "url(#k)", stroke="url(#ed)", stroke_width=2.5) + R(-124, -174, 248, 150, 24, "url(#gl)", opacity=".4") + (ic(icn, 0, -40, 150, "#fff", "#fff" if on else RED) if icn else "") + words
        for k, o in enumerate(options):
            dv = k - (n - 1) / 2; x = 540 - self.sgn * -dv * step; a = self.sgn * dv * (13 if n > 2 else 9); y = 372 + abs(dv) ** 1.7 * 26; icn = o[2] if len(o) > 2 else None
            h[k] = (g(f"o{k}", rot(round(x), round(y), a, g(f"u{k}", g(f"w{k}", card(False, o[0], icn), filter="url(#sh)"), g(f"k{k}", card(True, o[0], icn), filter="url(#gr)") if k == pick else ""), s=z)), x, y, a)
        self.art(sid, t0, t1, E(540, 676, 430, 34, "#000", opacity=".7", filter="url(#b8)") + "".join(h[k][0] for k in sorted(h, key=lambda k: k == pick)), label, "r")
        for k, o in enumerate(options): _, x, y, a = h[k]; self.into(f"#{sid}o{k}", self.t(o[1]), "rise", (540, 900), "pop", "option", rotation=-a * 1.6, x=(540 - x) * .5)
        if pick is not None:
            tp = self.t(t_pick); a = h[pick][3]; self.into(f"#{sid}k{pick}", tp, "fade", None, "mouse", "picked", d=.1); self.go(f"#{sid}u{pick}", tp, {"scale": 1, "rotation": 0, "y": 0}, {"scale": 1.1, "rotation": -a, "y": -14}, .4, "power2.inOut", (0, 0))
            for k in range(n):
                if k != pick: self.go(f"#{sid}o{k}", tp, {"opacity": 1}, {"opacity": .32}, .3)

    CROWD = [(700, 120), (800, 210), (960, 130), (1010, 300), (890, 350), (700, 590), (860, 600), (1000, 560), (1010, 430), (570, 110)]; RIGHT = [(580, 250, 74), (650, 370, 84), (560, 480, 92), (770, 470, 72), (700, 268, 60)]

    def audience(self, sid, t0, t1, center=None, tag=None, t_red=None, t_pick=None, tone="green", label="audience"):
        """a crowd. t_red: red spreads from the middle to the last rows. t_pick: a magnet comes and pulls only the right people, who turn green (tone "red": the wrong ones)"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); tp = self.t(t_pick) if t_pick is not None else None; first = t_red is not None or t_pick is None; o = []; X = self.X
        for r in range(8):
            s, y = 44 + r * 17, 120 + r * r * 4.2 + r * 42; n = int(1300 / (s * 1.32))
            for i in range(n + 1):
                x = 540 + (i - n / 2) * s * 1.32 + (s * .66 if r % 2 else 0); q = math.hypot((x - 540) / 470, (y - 430) / 300); z = 0 if q < .42 else 1 if q < .7 else 2 if q < 1 else 3 if q < 1.35 else 4
                o.append(f'<use href="#{sid}us" transform="translate({x:.0f} {y - 4:.0f}) scale({s * 1.05:.0f})" fill="#060606"/><use href="#{sid}us" class="{sid}q{z}" transform="translate({x:.0f} {y:.0f}) scale({s * .94:.0f})" fill="{["#77777f", "#66666e", "#54545b", "#3f3f46", "#2c2c32"][z]}"/>')
        sym = f'<defs><g id="{sid}us"><circle r=".31"/><path d="M-.62,1.02C-.62,.6 -.36,.4 0,.4S.62,.6 .62,1.02Z"/></g></defs>'; gc, gg = {"green": ("url(#g)", "url(#gg)"), "red": ("url(#r)", "url(#gr)")}[tone]
        mid = (g("c", C(540, 360, 124, "#060606"), disc(540, 360, 112)) if center else "") + (self.label_(f"{sid}g", tag, 540, 506 if center else 420, 58, 520) if tag else "")
        mag = lambda: g("m", self.M(rot(272, 360, 0, G(P("M170,-210H-10A210,210 0 0 0 -10,210H170V104H-10A104,104 0 0 1 -10,-104H170Z", "#5c060a", transform="translate(0 18)"), P("M170,-210H-10A210,210 0 0 0 -10,210H170V104H-10A104,104 0 0 1 -10,-104H170Z", "url(#r)"), P("M90,-210H170V-104H90ZM90,104H170V210H90Z", "url(#w)"), L("M160,-198H-10A198,198 0 0 0 -200,-60", "#ff9a9d", 7, opacity=".8"), filter="url(#gr)"))), self.label_(f"{sid}y", tag, X(262), 624, 50, 420, "k") if tag else "")
        two = "".join(g(f"j{k}", bust(X(x), y, 66, "#4a4a52")) for k, (x, y) in enumerate(self.CROWD)) + "".join(g(f"v{k}", bust(X(x), y, s, "#77777f"), g(f"w{k}", bust(X(x), y, s, gc), filter=gg)) for k, (x, y, s) in enumerate(self.RIGHT)) + mag() if tp is not None else ""
        self.art(sid, t0, t1, sym + (g("1", E(540, 470, 560, 330, "url(#Lr)", id=f"{sid}e"), "".join(o), mid) if first else "") + (g("2", two) if two else ""), label, None if first and tp is None else "g" if tone == "green" else "r", fade=first,
                 over=f'<div id="{sid}h" class="abs mid" style="left:460px;top:280px;width:160px;height:160px">{center}</div>' if center and first else "")
        if first:
            self.into(f"#{sid}1", t0, "rise", None, "whoosh-soft", "crowd", y=24, d=.4); self.st(f"#{sid}e", {"opacity": 0}, 0)
            if center: self.into(f"#{sid}c", t0 + .12, "pop", None, "pop", "centre"); self.into(f"#{sid}h", t0 + .12, "pop", None, None)
            if tag: self.into(f"#{sid}g", t0 + .26, "pop", None, None)
        if t_red is not None:
            tr = self.t(t_red); self.into(f"#{sid}e", tr, "fade", None, "glitch", "crowd turns red", d=.4, db=-4)
            for z, (a, b) in enumerate(zip(["#77777f", "#66666e", "#54545b", "#3f3f46"], ["#FF343C", "#D9161E", "#9c1319", "#5e1014"])): self.tween(f".{sid}q{z}", {"fill": a}, {"fill": b, "duration": .4}, tr + .28 * z)
        if tp is not None:
            s0 = max(t0, tp - .5) if first else t0; s = self.sgn
            if first: self.go(f"#{sid}1", s0, {"opacity": 1}, {"opacity": 0}, .14, "none"); [self.go(f"#{sid}{q}", s0, {"opacity": 1}, {"opacity": 0}, .1, "none") for q in "h" if center]
            for k in range(len(self.CROWD)): self.into(f"#{sid}j{k}", s0 + .02 * k, "fade", None, None); self.go(f"#{sid}j{k}", tp, {"opacity": 1}, {"opacity": .45}, .3)
            for k in range(len(self.RIGHT)): (self.ft(f"#{sid}v{k}", {"opacity": 0, "x": -190 * s}, {"opacity": 1, "x": -190 * s, "duration": .22, "ease": "none"}, s0 + .03 * k), self.go(f"#{sid}v{k}", tp + .12 * k, {"x": -190 * s}, {"x": 0}, .6, "power2.inOut"), self.into(f"#{sid}w{k}", tp + .1 + .12 * k, "fade", None, None, d=.24))
            self.into(f"#{sid}m", s0 + .06, "back" if not self.ar else "left", None, "zoom", "the magnet", d=.45, far=True, x=(-140 if self.ar else 140)); self.vis += [tp, tp + .3]; self.sfx("success", tp + .7, "the right people", gap=.1)

    def brain(self, sid, t0, t1, name=None, links=(), label="brain", y=None):
        """the mind of the viewer (or the AI): its two halves part, one lights up, and what is in it opens below. links = [(icon, text, t, tone), ...], up to 3"""
        t0, t1 = self.t(t0), self.t(t1); n = len(links); g = self.gid(sid); X = self.X; ts = [self.t(l[2]) for l in links]; lit = next((k for k, l in enumerate(links) if l[3]), None); tone = links[lit][3] if lit is not None else None
        bg, cy = (.92, 300) if n else (1.12, 372); w = {1: 560, 2: 440, 3: 330}.get(n, 330); fr = {"red": ("url(#r)", "#5c060a", "#7d0d12", "url(#gr)"), "green": ("url(#g)", "#0a4f24", "#0d6b31", "url(#gg)")}.get(tone); hf = lambda f, dk, gv, m, s: f'<g transform="scale(22) translate(-12 -12)">{half(f, dk, gv, m)}</g>'; h = []
        for k, (icn, s, t, tn) in enumerate(links):
            cx = X(540 + ((n - 1) / 2 - k) * (w + 30)); f, gl_ = {"red": ("url(#r)", "url(#gr)"), "green": ("url(#g)", "url(#gg)")}.get(tn, ("url(#k)", "url(#sh)")); iw = 72 if n < 3 else 60; tw = min(self.wd(s, 58), w - iw - 66); f_ = self.fit(s, 58, w - iw - 66); x0 = self.sgn * (iw + 22 + tw) / 2
            h.append(g(f"n{k}", R(cx - w / 2, 566, w, 124, 40, f, stroke="url(#ed)", stroke_width=2.5), ic(icn, cx - x0 + self.sgn * iw / 2, 628, iw, "#fff", "#fff" if tn else RED), self.tx(s, cx - x0 + self.sgn * (iw + 22), 628, f_, al="s"), filter=gl_))
        self.art(sid, t0, t1, C(540, cy - 14, 340, "url(#Lw)") + rot(540, cy, 0, g("b", rot(0, 0, 3, g("u", hf("url(#w)", "#77777f", "#9a9aa5", 1, 0), filter="url(#sh)"), g("v", hf("url(#w)", "#77777f", "#9a9aa5", -1, 0), g("r", hf(*fr[:3], -1, 0), filter=fr[3]) if fr else ""))), s=bg) + (self.tx(name, 540, 48 if n else 52, 56, maxw=900, id=f"{sid}m") if name else "") + "".join(h), label, None if not tone else tone[0])
        self.into(f"#{sid}b", t0, "pop", None, "shimmer", "brain"); (self.into(f"#{sid}m", t0 + .15, "fade", None, None) if name else None); tp = max(t0 + .3, (ts[lit] if lit is not None else ts[0] if n else t0 + .5) - .2)
        self.go(f"#{sid}u", tp, {"x": 0, "rotation": 0}, {"x": -12, "rotation": -4}, .45, "power2.inOut"); self.go(f"#{sid}v", tp, {"x": 0, "rotation": 0}, {"x": 12, "rotation": 4}, .45, "power2.inOut"); self.vis.append(tp)
        if fr: self.into(f"#{sid}r", tp + .1, "fade", None, "impact", "one half lights up", db=-4)
        for k, t in enumerate(ts): self.into(f"#{sid}n{k}", t, "drop", None, "error" if links[k][3] == "red" else "success" if links[k][3] == "green" else "pop", "what is in it")

    def hub(self, sid, t0, t1, center, items, label="hub", r=None):
        """parts of one whole: thick pieces close a ring around the centre, each on its word. center = HTML, items = [(icon, text, t, tone), ...], 1 to 4; a piece with a tone sticks out"""
        t0, t1 = self.t(t0), self.t(t1); n = len(items); g = self.gid(sid); mid, cor = {1: ([-90], [(540, 0)]), 2: ([0, 180], [(870, 62), (210, 658)]), 3: ([-30, 90, 210], [(880, 62), (850, 662), (200, 62)]), 4: ([-45, 45, 135, 225], [(880, 62), (880, 662), (200, 662), (200, 62)])}.get(n, (None, None)); cy, h = 362, []
        if not mid: raise BuildError(f"hub {sid}: 1 to 4 items, not {n}")
        sp = 180 / n - (4 if n > 1 else 6)
        for k, (icn, s, t, tone) in enumerate(items):
            m = mid[k] if self.ar else 180 - mid[k]; q = math.radians(m); u, v = math.cos(q), math.sin(q); f, dk, gl_ = {"red": ("url(#r)", "#5c060a", "url(#gr)"), "green": ("url(#g)", "#0a4f24", "url(#gg)")}.get(tone, ("url(#k)", "#0c0c0e", "url(#sh)")); p = seg(540, cy, 146, 284, m - sp, m + sp)
            h.append(g(f"n{k}", G(P(p, dk, transform="translate(0 22)"), P(p, f, stroke="rgba(255,255,255,.3)", stroke_width=2.5), filter=gl_), ic(icn, 540 + 215 * u, cy + 215 * v, 100, "#fff", "#fff" if tone else RED)))
            if n > 1: h.append(g(f"x{k}", self.tx(s, self.X(cor[k][0]), cor[k][1], 58, maxw=350)))
            else: h.append(self.label_(f"{sid}x{k}", s, 540, 652, 60, 700, "k"))
        self.art(sid, t0, t1, "".join(h), label, "w", keys=[self.t(i[2]) + .4 for i in items], over=f'<div id="{sid}c" class="abs mid" style="left:415px;top:{cy - 125}px;width:250px;height:250px"><div style="zoom:1.2" class="mid"><div style="position:relative;width:160px;height:160px" class="mid">{center}</div></div></div>')
        self.into(f"#{sid}c", t0, "pop", None, "pop", "centre")
        for k, (_, _, t, tone) in enumerate(items):
            t = self.t(t); m = math.radians(mid[k] if self.ar else 180 - mid[k]); self.into(f"#{sid}n{k}", t, "pop", (540, cy), "error" if tone == "red" else "success" if tone == "green" else "pop", "a part turns into place", scale=1, rotation=-5 * self.sgn, d=.4, ease="power3.out"); self.into(f"#{sid}x{k}", t + .1, "fade", None, None)
            if tone and n > 1: self.go(f"#{sid}n{k}", t + .36, {"x": 0, "y": 0}, {"x": 20 * math.cos(m), "y": 20 * math.sin(m)}, .36, "power2.inOut", (540, cy))

    # the map: one closed road in the shape of an 8, a quarter of it for each step
    def _lem(self, t, a=372, b=1.32, cy=372):
        s, c = math.sin(t), math.cos(t); q = 1 + s * s; x = 540 + a * c / q; return self.X(x), cy - a * b * s * c / q

    def _way(self, a, b, n=60):
        return line([self._lem(a + (b - a) * i / n) for i in range(n + 1)])

    def _len(self, a, b, n=600):
        p = [self._lem(a + (b - a) * i / n) for i in range(n + 1)]; return sum(math.dist(p[i], p[i + 1]) for i in range(n))

    PLACE = [(936, 88), (150, 648), (150, 88), (930, 648)]      # where the four names stand (Arabic; mirrored for English)

    def spine(self, sid, t0, t1, steps, focus=None, t_word=None, teaser=False, label="map", stay=False, whole=None):
        """THE MAP: a road in the shape of an 8 with up to 4 numbered pins. It comes back for every chapter: a white light runs to the next pin and the road turns red behind it.
        teaser: the pins drop one by one and every name is hidden, in the first 10 s. focus 1-4: a closer look at that step: the light runs to it, its name turns on at t_word. neither: the recap, all red, all named; hold it 2 s.
        The page stands still and only the light travels, unless whole= is given with focus: then the page opens on the whole map, the names still to come out of focus, and at that moment the view goes close to the step"""
        t0, t1 = self.t(t0), self.t(t1); tb = t0; t0 = self.t(whole) - .1 if focus and whole is not None else t0; g = self.gid(sid); h = math.pi / 2; k_ = focus or 0; Lf = self._len(0, 4 * h); s0 = self._len(0, 1.5 * h); Lp = Lf - s0; self._map.append(tb); self._hold += [t0] if not focus and not teaser else []; X = self.X
        full = self._way(0, 4 * h, 200) + "Z"; ov, cutp = self._way(2.66 * h, 3.34 * h), self._way(2.66 * h + .03, 3.34 * h - .03); dash = round(self._len(0, 2.66 * h) % 44, 1); K_ = dict(stroke_dasharray="18 26", cap="butt")
        tube = lambda p, on, off=0, cap="round": (L(p, "#5c060a", 74, cap=cap) + L(p, "#D8141C", 62, cap=cap) + L(p, "#ff6a70", 24, opacity=".75", filter="url(#b3)", cap=cap) + L(p, "#fff", 5, stroke_dashoffset=off, opacity=".85", **K_)) if on else (L(p, "#9a9aa5", 74, cap=cap) + L(p, "#3f3f47", 64, cap=cap) + L(p, "#fff", 5, stroke_dashoffset=off, opacity=".8", **K_))
        over = lambda on: L(cutp, "#5c060a" if on else "#9a9aa5", 74, cap="butt") + L(ov, "#D8141C" if on else "#3f3f47", 62 if on else 64, cap="butt") + (L(ov, "#ff6a70", 24, opacity=".75", filter="url(#b3)", cap="butt") if on else "") + L(ov, "#fff", 5, stroke_dashoffset=dash, opacity=".85", **K_)
        big = 'maskUnits="userSpaceOnUse" x="-200" y="-100" width="1480" height="920"'; mline = lambda i, p, L_: f'<path id="{sid}{i}" d="{p}" fill="none" stroke="#fff" stroke-width="112" stroke-linecap="round" style="stroke-dasharray:{L_:.1f} 9999;stroke-dashoffset:{L_ + s0 + 80:.1f}"/>'
        road = L(full, "#000", 92, filter="url(#b8)", opacity=".8") + tube(full, False)
        if not teaser: road += f'<mask id="ma" {big}>{mline("a", full, Lf)}</mask><mask id="mb" {big}>{mline("b", self._way(1.5 * h, 4 * h, 160), Lp)}</mask>' + G(G(tube(full, True), mask="url(#ma)"), filter="url(#gr)")
        road += f'<mask id="mx" {big}>{L(self._way(.7 * h, 1.3 * h), "#fff", 74, cap="butt")}</mask>' + G(L(self._way(2.8 * h, 3.2 * h), "#000", 100, cap="butt", filter="url(#b8)", opacity=".85"), mask="url(#mx)") + over(False) + ("" if teaser else G(over(True), mask="url(#mb)"))
        Q = [self._lem(h * (i + (.42 if i % 2 == 0 else .58))) for i in range(4)]; body = [road]
        if focus: body.append(f'<g style="filter:drop-shadow(0 0 26px rgba(255,255,255,.95))"><path id="{sid}w" d="{full}" fill="none" stroke="#fff" stroke-width="58" stroke-linecap="round" style="stroke-dasharray:.01 9999"/></g>')
        for i in range(len(steps)):
            if focus is None or i < focus: body.append(g(f"k{i}", pin(Q[i][0], Q[i][1] + 10, str(i + 1), True, 1.12)))
        outside = ""
        for i, s in enumerate(steps):
            x, y = X(self.PLACE[i][0]), self.PLACE[i][1]
            if teaser: body.append(g(f"s{i}", R(x - 88, y - 42, 176, 84, 42, "url(#k)", stroke="rgba(255,255,255,.45)", stroke_width=3, stroke_dasharray="10 9"), *[C(x + q, y, 9, "#fff") for q in (-34, 0, 34)]))
            elif not focus: body.append(g(f"x{i}", self.tx(s, x, y, 60, maxw=236)))
        Z = 1.56; cams = [(-470, -2), (1080 + 470 - 1080 * Z, -401), (1080 + 470 - 1080 * Z, -2), (-470, -401)]; cams = [(a if self.ar else 1080 - 1080 * Z - a, b) for a, b in cams]
        if tb != t0:                                             # the whole map before the view goes in: grey pins and hidden names, gone when the red pin and the large name take over
            for i, n in enumerate(steps):
                if i >= focus - 1: body.append(g(f"o{i}", pin(Q[i][0], Q[i][1] + 10, str(i + 1), False, 1.12)))
                body.append(g(f"h{i}", self.tx(n, X(self.PLACE[i][0]), self.PLACE[i][1], 60, maxw=236)))
        if focus:
            nx, ny = [(290, 92), (790, 584), (790, 92), (290, 584)][focus - 1]; nx = X(nx); f = self.fit(steps[focus - 1], 104, 460); wn = max(200, self.wd(steps[focus - 1], f)); outside = f'<g style="filter:drop-shadow(0 0 18px #060606) drop-shadow(0 0 18px #060606)">' + g("x", self.tx(steps[focus - 1], nx, ny, f)) + "</g>" + self.dr(f"{sid}y", f"M{nx + wn / 2 * -self.sgn:.0f},{ny + 74}H{nx - wn / 2 * -self.sgn:.0f}", RED, 10)
        self.art(sid, tb, t1, g("z", *body) + outside, f"{label} {focus or ('teaser' if teaser else 'whole')}", "r" if not teaser else None, keys=([tb + 1.5] if tb != t0 else []) + [t0 + .55, t1 - .3], stay=stay, fade=self.EDGE if tb != t0 else (44, 640) if focus else False)
        def lights(p0, p1, d, t):
            for i, L_, s_ in (("a", Lf, 0), ("b", Lp, s0)): self.ft(f"#{sid}{i}", {"strokeDashoffset": round(L_ - p0 * Lf + s_ + (60 if p0 == 0 else 0), 1)}, {"strokeDashoffset": round(L_ - p1 * Lf + s_, 1), "duration": d, "ease": "power2.inOut"}, t)
        if focus:
            cam = lambda j: {"x": cams[j][0], "y": cams[j][1], "scale": Z}; self.st(f"#{sid}z", {**cam(k_ - 1), "svgOrigin": "0 0"}, 0); self.sfx("zoom", t0, "a closer look at the road", gap=.05); p = lambda j: j / 4 - (.006 if j else 0)
            lights(p(k_ - 1), p(k_), .9, t0 + .2); self.ft(f"#{sid}w", {"strokeDashoffset": round(-p(k_ - 1) * Lf, 1)}, {"strokeDashoffset": round(-p(k_) * Lf, 1), "duration": .9, "ease": "power2.inOut"}, t0 + .2); tw = max(self.t(t_word) if t_word is not None else t0 + 1.1, t0 + .8)
            if tb != t0:
                V = self.camera(sid); V.open((540 * Z + cams[k_ - 1][0], 345 * Z + cams[k_ - 1][1]), 1 / Z); V.look(t0 + .1, d=1.3)
                for i in range(len(steps)):
                    o, n, a = f"#{sid}o{i}", f"#{sid}h{i}", tb + .24 + .3 * i
                    if i >= k_ - 1:
                        if k_ == 1: self.ft(o, {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "none"}, a); self.tween(o, {"y": 44}, {"y": 0, "duration": .4, "ease": "power3.out"}, a); self.sfx("tick", a, "a step"); self.vis.append(a); V.moves.append((a, a + .4, "a step shows"))
                        self.st(n, {"filter": "blur(11px)"}, 0); self.ft(n, {"opacity": 0}, {"opacity": .6, "duration": .3, "ease": "none"}, (a if k_ == 1 else tb) + .12); self.tween(o, {"opacity": 1}, {"opacity": 0, "duration": .25 if i == k_ - 1 else .8, "ease": "sine.inOut"}, t0 + (.87 if i == k_ - 1 else .25))
                    self.tween(n, {"opacity": .6 if i >= k_ - 1 else 1}, {"opacity": 0, "duration": .5, "ease": "sine.inOut"}, t0 + .15)
                self.st(f"#{sid}x", {"opacity": 0}, 0); self.tween(f"#{sid}x", {"opacity": 0}, {"opacity": PALE, "duration": .3, "ease": "power1.out"}, t0 + .9)
            self.into(f"#{sid}k{k_ - 1}", t0 + .85, "drop", None, None); self.into(f"#{sid}x", tw, "clear", None, "impact", f"step {focus} named", db=-3); self.draw(f"#{sid}y", tw + .2, .4, None)
        else:
            self.ft(f"#{sid}z", {"opacity": 0}, {"opacity": 1, "duration": .28, "ease": "none"}, t0); self.sfx("whoosh-soft", t0, "the whole map")
            for i in range(len(steps)):
                if teaser: self.into(f"#{sid}k{i}", t0 + .35 + .35 * i, "drop", None, "tick", "step"); self.into(f"#{sid}s{i}", t0 + .45 + .35 * i, "fade", None, None)
                else: self.into(f"#{sid}x{i}", t0 + .16 + .08 * i, "fade", None, None)
            if not teaser: lights(.75, 1.02, .9, t0 + .2)

    SLOT = [(.13, 1.0), (.27, 1.1), (.60, .66), (.80, .44)]

    def road(self, sid, t0, t1, steps, now=1, label="road map"):
        """any number of steps as signs along a road to the horizon: we drive forward, the sign of step `now` comes near and turns red, the next ones wait further on"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); rc = lambda s: (540 + 250 * math.sin(s * 5.2 + .5) * (1 - s) ** 1.15 + 60 * s, 730 - 560 * (1 - (1 - s) ** 2.1), 250 * (1 - s) ** 1.9 + 7)
        def strip(a, b, k=1.0): p = [rc(a + (b - a) * i / 40) for i in range(41)]; return line([(x - w * k, y) for x, y, w in p] + [(x + w * k, y) for x, y, w in p[::-1]]) + "Z"
        ground = R(-80, 168, 1240, 640, 0, "#0b0b0d") + E(610, 168, 560, 50, "url(#Lw)") + g("v", P(strip(0, 1, 1.08), "#6a6a74") + P(strip(0, 1), "#1f1f24") + P(strip(0, .36), "url(#r)", opacity=".9") + "".join(P(strip(i / 15, i / 15 + .034, .035), "#fff") for i in range(15))); signs, jobs = [], []
        for j in range(now + 1, now - 3, -1):
            if not 0 <= j < len(steps): continue
            sl = j - (now - 2); s = steps[j]; side = -1 if j % 2 == 0 else 1; f = self.fit(s, 60, 430); w = self.wd(s, f) + 176
            def at_(q, z): x, y, r = rc(q); x += side * (r + 46 * z + 16); W_ = w * z; bx = min(max(x - (40 * z if side > 0 else W_ - 40 * z), 24), 1056 - W_); x = min(max(x, bx + 30 * z), bx + W_ - 30 * z); return x if self.ar else 1080 - x, y, z, (bx if self.ar else 1080 - bx - W_)
            a, b = at_(*self.SLOT[min(3, sl + 1)]) if sl < 3 else at_(.92, .3), at_(*self.SLOT[max(0, sl)]) if sl >= 0 else None
            if b is None: continue
            on, lx = j == now - 1, (b[3] - b[0]) / b[2]; body = lambda f_, col: R(lx, -262, w, 108, 18, f_, stroke="url(#ed)", stroke_width=2) + R(lx + 3, -259, w - 6, 44, 15, "url(#gl)", opacity=".45") + self.tx(str(j + 1), (lx + w - 52) if self.ar else (lx + 52), -208, 66, "#fff") + self.tx(s, (lx + w - 104) if self.ar else (lx + 104), -208, f, col, "s")
            signs.append(g(f"s{j}", R(-7, -210, 14, 212, 4, "url(#st)"), G(body("url(#k)" if j < now else "url(#kd)", "#fff" if j < now else "#a2a2ad"), filter="url(#s2)"), g(f"r{j}", body("url(#r)", "#fff"), filter="url(#gr)") if on else "")); jobs.append((j, a, b, on, sl))
        self.art(sid, t0, t1, ground + "".join(signs), f"{label} {now}", None, fade=True); self.sfx("swipe", t0, "we drive on"); self.vis.append(t0); self.ft(f"#{sid}v", {"scale": .86, "svgOrigin": "610 168"}, {"scale": 1, "duration": .9, "ease": "power2.inOut"}, t0)
        for j, a, b, on, sl in jobs:
            new = sl == 3 or now == 1; self.ft(f"#{sid}s{j}", {"x": round(a[0], 1), "y": round(a[1], 1), "scale": a[2], "opacity": 0 if new else 1, "svgOrigin": "0 0"}, {"x": round(b[0], 1), "y": round(b[1], 1), "scale": b[2], "opacity": 1, "duration": .9, "ease": "power2.inOut"}, t0)
            if on: self.into(f"#{sid}r{j}", t0 + .8, "fade", None, "impact", "the sign turns red", db=-4)

    def calendar(self, sid, t0, t1, head, marks, days=30, label="calendar"):
        """a wall calendar: one red ribbon runs across the days and the count pops. marks = [(first day, last day, t), ...]"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); cx = lambda c: self.X(792 - c * 84); cyy = lambda r: 252 + r * 82; rib, jobs, red = [], [], {}; run = min(.09, .9 / max(1, max(b - a + 1 for a, b, _ in marks)))
        for m, (a, b, t) in enumerate(marks):
            for r in range((a - 1) // 7, (b - 1) // 7 + 1):
                p, q = max(a, r * 7 + 1), min(b, r * 7 + 7); c0, c1 = (p - 1) % 7, (q - 1) % 7; x0, x1 = sorted((cx(c0), cx(c1))); el, er = (400 if q < b else 0), (400 if p > a else 0); el, er = (el, er) if self.ar else (er, el); rib.append(f'<g id="{sid}r{m}{r}">' + R(x0 - 40 - el, cyy(r) - 35, x1 - x0 + 80 + el + er, 70, 35, "url(#r)") + "</g>"); jobs.append((f"#{sid}r{m}{r}", self.t(t) + run * (p - a), run * (q - p + 1) + .06, (cx(c0) - 40 * self.sgn, 0)))
            for d in range(a, b + 1): red[d] = self.t(t) + run * (d - a)
        nums = "".join(g(f"d{d}", self.tx(str(d), cx((d - 1) % 7), cyy((d - 1) // 7), 40, "#fff" if d in red else "#6c6c78")) for d in range(1, days + 1)); last = marks[-1]; cnt = last[1] - last[0] + 1; X_ = self.X(936)
        sheet = G(R(-312, -268, 648, 610, 26, "#8b8b96"), R(-318, -282, 648, 610, 26, "#b9b9c3"), R(-324, -296, 648, 610, 26, "url(#w)"), filter="url(#sh)")
        self.art(sid, t0, t1, '<clipPath id="cc"><rect x="216" y="64" width="648" height="600"/></clipPath>' + g("p", rot(540, 356, -3 * -self.sgn, sheet, G(R(216, 64, 648, 124, 26, "url(#r)"), R(216, 150, 648, 38, 0, "#B70E15"), self.tx(head, 540, 126, 64, maxw=560), G("".join(rib), clip_path="url(#cc)"), nums, transform="translate(-540 -360)"), *[R(x - 9, -330, 18, 70, 9, "url(#st)") for x in (-190, 190)]))
                 + (g("n", C(X_, 596, 84, "url(#ballr)", stroke="rgba(255,255,255,.35)", stroke_width=3, filter="url(#gr)"), E(X_ - 10, 554, 46, 21, "#fff", opacity=".18"), self.tx(str(cnt), X_, 598, 112 if cnt < 10 else 92)) if cnt > 1 else ""), label, "w")
        self.into(f"#{sid}p", t0, "swing", (540, 0), "panel", "calendar", rotation=-3, d=.5)
        for q, t, d, o in jobs: self.ft(q, {"scaleX": 0, "svgOrigin": f"{o[0]:.0f} 0"}, {"scaleX": 1, "duration": d, "ease": "none"}, t)
        for _, _, t in marks: self.vis.append(self.t(t)); self.sfx("tick", self.t(t), "days fill")
        for d, t in red.items(): self.tween(f"#{sid}d{d} text", {"fill": "#6c6c78"}, {"fill": "#fff", "duration": .14}, t); self.st(f"#{sid}d{d} text", {"fill": "#6c6c78"}, 0)
        if cnt > 1: self.into(f"#{sid}n", max(red.values()) + .16, "pop", None, "impact", "how many days", db=-4)

    def pic(self, sid, t0, t1, name, words=None, times=(), label=None, glow=None, **k):
        """a READY PICTURE for one idea (a lock that opens, a stamp that says OFFLINE, a bulb that lights up ...): the list with pictures is in STYLE.md. times = the spoken words of its moments (pictures.SAY[name] says what
        happens at each); words = {"old word in the picture": "new word"} or a list in the order they stand in it; a new word is made to fit the place of the old one"""
        import pictures as PC
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid)
        if name not in PC.D: raise BuildError(f"pic {sid}: no picture called {name}. There are: {', '.join(PC.D)}")
        parts, say = list(PC.D[name]), PC.SAY[name]; ts = [self.t(x) for x in times]
        if len(ts) > len(say): raise BuildError(f"pic {name}: {len(ts)} times, but it has {len(say)} moments: {', '.join(say)}")
        while len(ts) < len(say): b = ts[-1] if ts else t0 + .15; ts.append(b + min(1, max(.3, (t0 + .72 * (t1 - t0) - b) / (len(say) - len(ts)))))
        ts = [t0] + ts; tag = re.compile(r'(<text x="[^"]*" y=")([-\d.]+)("[^>]*?font-family=")([^"]*)("[^>]*?font-size=")([\d.]+)("[^>]*?)( direction="rtl")?>([^<]*)<'); olds = list(dict.fromkeys(m[9] for q in parts for m in tag.finditer(q)))
        en = {} if self.ar else {w: PC.EN[w] for w in olds if w in PC.EN}; back = {v: k_ for k_, v in en.items()}      # an English video gets the picture's words in English
        new = {**en, **({back.get(w, w): v for w, v in words.items()} if isinstance(words, dict) else dict(zip(olds, words or ())))}; miss = [w for w in new if w not in olds]
        if miss: raise BuildError(f"pic {name}: it has no word {miss}; its words are {olds}")
        def put(m):
            fam = m[4] if "Mono" in m[4] else self.F; old, w, z = m[9], new.get(m[9]) or m[9], float(m[6]); y = float(m[2])
            if "Mono" in fam: self.fonts += [fam] if fam not in self.fonts else []
            elif w != old or fam != m[4]: z1 = min(z, z * 1.12 * max(self.wd(old, 100), PC.ROOM.get(old, 60)) / max(1, self.wd(w, 100))) if w != old else min(z, z * 1.02); y -= .36 * (z - z1); z = z1
            return f'{m[1]}{y:.1f}{m[3]}{fam}{m[5]}{z:.1f}{m[7]}' + (' direction="rtl"' if re.search(r"[\u0600-\u06ff]", w) else "") + f">{w}<"
        parts = [tag.sub(put, q) for q in parts]; op, cl, jobs, seen = {}, {}, [], {}
        spot = lambda q: (lambda m: (float(m[1]), float(m[2])) if m else (540, 360))(re.search(r"translate\(([-\d.]+)[ ,]([-\d.]+)\)", q) or re.search(r'cx="([-\d.]+)" cy="([-\d.]+)"', q) or re.search(r"([-\d.]+),([-\d.]+)", q))
        for sp, mo, dl, how, o in PC.MOVE[name]:
            for n, ab in enumerate(sp if isinstance(sp, list) else [sp]):
                a, b = ab if isinstance(ab, tuple) else (ab, ab); key = (a, b, how == "inside")
                if key not in seen: seen[key] = f"q{len(seen)}"; c = o.get("clip"); op.setdefault(a, []).append((a - b, seen[key], c, how == "inside")); cl.setdefault(b, []).append((a - b, c, how == "inside"))
                jobs.append((f"#{sid}{seen[key]}", ts[mo] + dl + n * o.get("step", .05 if how == "wave" else .03 if how == "burst" else 0), how, {k_: v for k_, v in o.items() if k_ not in ("clip", "step")}, spot(parts[a]), n))
        body = ""
        for i, q in enumerate(parts):
            for _, i_, c, ins in sorted(op.get(i, [])):
                if ins: j = q.index(">") + 1; q = q[:j] + f'<g id="{sid}{i_}">' + q[j:q.rindex("</g>")] + "</g></g>"
                else: body += (f'<clipPath id="k{i_}"><rect x="{c[0]}" y="{c[1]}" width="{c[2]}" height="{c[3]}"/></clipPath><g clip-path="url(#k{i_})">' if c else "") + f'<g id="{sid}{i_}">'
            body += q
            for _, c, ins in sorted(cl.get(i, []), reverse=True): body += "" if ins else "</g>" + ("</g>" if c else "")
        tone = PC.TONE[name]; self.art(sid, t0, t1, f'<g id="{sid}all">{body}</g>', label or name.replace("-", " "), glow or (tone if tone in "rgw" else "w"), **{"fade": (34, 690), "keys": [min(t1 - .25, x + .7) for x in ts[1:]], **k}); self.into(f"#{sid}all", t0, "fade", None, None); self.vis += ts[1:]
        held = set()      # parts that already moved: only the first movement holds its start position from the beginning
        for q, t, how, o, at, n in sorted(jobs, key=lambda j: j[1]):
            t = max(t0, t); o = dict(o); snd = o.pop("sound", None) if n == 0 else o.pop("sound", None) and None; org = o.pop("o", None)
            if how == "go":
                frm, to = o.pop("frm"), o.pop("to"); self.sfx(snd, t, name) if snd else None; q in held or self.st(q, {**frm, **({"svgOrigin": f"{org[0]:.1f} {org[1]:.1f}"} if org else {"transformOrigin": "50% 50%"})}, 0); self.go(q, t, frm, to, max(.36, 1.25 * o.pop("d", .3)), o.pop("ease", "power2.inOut"), org, **o)
            elif how == "shake": self.sfx(snd, t, name) if snd else None; self.go(q, t, {"rotation": 0}, {"rotation": 2}, .2, "sine.inOut", org, yoyo=True, repeat=1)      # one soft tilt, no shaking
            elif how == "hit": self.sfx(snd, t, name) if snd else None; self.hit(q, t, o.get("to", 1.04), .18, 1, org)
            elif how == "burst": self.into(q, t, "fade", None, snd, name, x=(org[0] - at[0]) * .25, y=(org[1] - at[1]) * .25, d=.36, ease="power3.out")
            elif how == "wave": self.into(q, t, "fade", None, snd, name, d=max(.2, o.get("d", .2)))
            elif how == "inside": self.into(q, t, "fade", None, snd, name, **o)
            elif how == "type": self.ft(q, {"clipPath": "inset(-20% 100% -20% 0%)"}, {"clipPath": "inset(-20% -5% -20% -5%)", "duration": max(.4, o.get("d", .4)), "ease": "none"}, t); self.sfx(snd, t, name) if snd else None
            elif how == "climb":
                st_ = o["steps"]; e = max(.34, 1.4 * o.get("d", .8) / max(1, len(st_) - 1)); self.into(q, max(t0 + .1, t - .1), "fade", None, None, d=.08); self.st(q, {"x": st_[0][0], "y": st_[0][1]}, 0)
                for i, (a, b) in enumerate(zip(st_, st_[1:])): self.go(q, t + i * e, {"x": a[0], "y": a[1]}, {"x": b[0], "y": b[1]}, e * .8, "power2.inOut"); self.sfx(snd, t + i * e + e * .6, "a step") if snd else None
            else: self.into(q, t, how, org, snd, name, **o)
            held.add(q)

    def move(self, sid, t0, t1, name, words=None, times=(), label=None, glow=None, **k):
        """a MOVING GRAPHIC: one of 54 for startup wins and losses, the tools (PostHog, Expo, OneSignal, Sentry), AI and tech news and CTO stories: the list is in STYLE.md. times = the spoken words of its moments
        (moving.S[name]["say"] says what happens at each; what gets no word follows at its own speed); words = {"old word in it": "new word"} or a list in the order they stand in it; a new word is made to fit"""
        import moving as MV
        t0, t1 = self.t(t0), self.t(t1); wd = lambda s: self.wd(s, 100)
        if name not in MV.S: raise BuildError(f"move {sid}: no moving graphic called {name}. There are: {', '.join(MV.S)}")
        q = MV.S[name]; say = list(q["say"]); ts = [self.t(x) - t0 for x in times]; what = "; ".join(q["say"].values()) or "none, it moves all the time"
        if len(ts) > len(say): raise BuildError(f"move {name}: {len(ts)} times, but it has {len(say)} moments: {what}")
        if ts != sorted(ts): raise BuildError(f"move {name}: its moments come in this order: {what}. The words given for them are said in another order")
        if ts and not (0 <= ts[0] and ts[-1] < t1 - t0): raise BuildError(f"move {name}: a moment is outside its scene ({t0:.2f} to {t1:.2f} s): {', '.join(f'{t0 + x:.2f}' for x in ts)}")
        olds = MV.draw(name, {}, wd)[1]; en = {} if self.ar else {w: MV.EN[w] for w in olds if w in MV.EN}; back = {v: w for w, v in en.items()}      # an English video gets its words in English
        own = {back.get(w, w): v for w, v in words.items()} if isinstance(words, dict) else dict(zip(olds, words or ())); miss = [w for w in own if w not in olds]
        if words and not isinstance(words, dict) and len(words) > len(olds): raise BuildError(f"move {name}: {len(words)} words, but it has {len(olds)}: {[en.get(w, w) for w in olds]}")
        if miss: raise BuildError(f"move {name}: it has no word {miss}; its words are {[en.get(w, w) for w in olds]}")
        body, _ = MV.draw(name, {**en, **own}, wd, q["flip"] and not self.ar); ck = MV.Clock(list(zip(say, ts)), q["end"], t1 - t0 - .3, q["rest"]); ps = MV.parts(ck, t1 - t0); at = [t0 + ck(x) for x in say]
        if "JetBrains Mono" in body and "JetBrains Mono" not in self.fonts: self.fonts.append("JetBrains Mono")
        self.art(sid, t0, t1, f'<g id="{sid}all">{body.replace("§", sid + "m")}</g>', label or name.replace("-", " "), glow or (q["tone"] if q["tone"] in "rgw" else "w"), **{"fade": (34, 690), "keys": [min(t1 - .25, x + .6) for x in at] or None, **k}); self.into(f"#{sid}all", t0, "fade", None, None)
        if not getattr(self, "_mv", False): self._mv = True; self.js(MV.PLAYER)
        self.js(f'blMove("{sid}",{t0:.3f},{t1 - t0:.3f},{json.dumps(ps, separators=(",", ":"))});'); new = at + [t0 + f[0][0] for p in ps if not p[0] for f in p[4:6] if f and t0 + f[0][0] < t1 - .1]; self.vis += new
        if any(any(f and f[-1][0] > t1 - t0 - .5 for f in p[4:6]) for p in ps): self._hold.append(max([t0] + new))      # it keeps moving until the cut: not a still picture
        for fam, x, db in q["sounds"]:
            if t0 + ck(x) < t1 - .1: self.sfx(fam, t0 + ck(x), name, db=db)
        if ck.end > t1 - t0 - .1: self.notes.append(f"  {sid}: {name} is not finished when its scene ends: it needs {ck.end + .3:.1f} s, it has {t1 - t0:.1f}")
        elif ck.speed > 1.8: self.notes.append(f"  {sid}: {name} runs at {ck.speed:.1f} times its speed. Give it more time or a simpler picture")

    def free(self, sid, t0, t1, inner, label, **k):
        """your own drawing for an idea no scene covers: HTML / SVG in 1080 x 1920; animate it with come() and draw(). For one in the look of this style use art() + into()"""
        self.scene(sid, self.t(t0), self.t(t1), inner, label, **k)

    def cta(self, sid, t0, t1, word, t_word, hint="", pic=None, label="call to action"):
        """the last page: a big comment bubble with a gap; the word types itself in, then send is pressed. hint = the line above the gap; pic = a picture of what they get"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); X = self.X; bub = "M150,90H930A50,50 0 0 1 980,140V440A50,50 0 0 1 930,490H420L270,620V490H150A50,50 0 0 1 100,440V140A50,50 0 0 1 150,90Z"; f = self.fit(word, 104, 660); top = 212 if hint else 178; gy, gh = (300, 136) if hint else (172, 236); z, dx, dy = (.68, 173, 286) if pic else (1, 0, 0); im = ""
        if pic: a, b = Image.open(self._find(pic, [], "the picture")).size; k = min(620 / a, 280 / b); w, h = a * k, b * k; im = g("i", rot(540, 172, -3, paper(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 10), self.pic_in(pic, -w / 2, -h / 2, w, h)))
        xs = X(884); wt = self.wd(word, f)
        body = g("p", P(bub, "#8b8b96", transform="translate(0 16)"), P(bub, "url(#w)"), self.tx(hint, X(920), top, 84, "#17171a", "s", maxw=780) if hint else "", R(160, gy, 760, gh, 26, "rgba(227,19,27,.08)", stroke="#E3131B", stroke_width=8, stroke_dasharray="26 18"), g("k", R(xs - 5, gy + gh / 2 - 38, 10, 76, 4, "#E3131B")), g("x", self.tx(word, xs, gy + gh / 2, f, "#C40F16", "s")), filter="url(#gw)")
        send = g("s", C(900, 560, 92, "url(#ballr)", filter="url(#gr)"), P("M944,520L856,556L892,574L910,610Z", "#fff", stroke="#fff", stroke_width=8, stroke_linejoin="round"))
        self.art(sid, t0, t1, im + f'<g transform="translate({dx} {dy}) scale({z})">{body}{send}</g>', label, "r"); tw = self.t(t_word); ts = max(tw + .5, min(tw + 1, t1 - .4))
        self.into(f"#{sid}p", t0 + (.1 if pic else 0), "pop", (270, 610), "panel", "comment bubble"); (self.into(f"#{sid}i", t0, "swing", (540, -20), "whoosh-soft") if pic else None); self.into(f"#{sid}s", t0 + .4, "pop", None, None)
        self.go(f"#{sid}k", tw, {"opacity": 1, "x": 0}, {"opacity": 1, "x": self.sgn * (wt + 20)}, .5, "none"); self.ft(f"#{sid}x", {"clipPath": "inset(-20% 0% -20% 100%)" if self.ar else "inset(-20% 100% -20% 0%)"}, {"clipPath": "inset(-20% -5% -20% -5%)", "duration": .5, "ease": "none"}, tw); self.sfx("typing", tw, "comment typed"); self.vis.append(tw)
        self.hit(f"#{sid}s", ts, .95); self.sfx("notify", ts + .05, "comment sent", gap=.1)

    def broll(self, sid, t0, t1, src, label="full-screen shot"):
        """a full-bleed shot under 2.5 s (a film moment, hands, a screen): the caption stays on it"""
        t0, t1 = self.t(t0), self.t(t1); self.add_html(f'<video id="{sid}" src="{src}" muted playsinline data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="9" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:8"></video>'); self.full_screen(sid, t0, t1, label); self.vis.append(t0)

    # ---- the mistake, the proof, the speaker's own words
    def fit(self, s, size, w, fam=None):
        """the font size at which this line is at most w px wide"""
        b = self.measure([(s, fam or self.F, self.WA if fam == self.FA else self.WM)])[0]; return min(size, w / max(.01, (b[0] + b[1]) / 100))

    def _letter(self, sid, first, tone, rest, pill, head):
        g = self.gid(sid); q = lambda v: v if self.ar else -v; gr = tone == "green"; pill = pill or ("AI" if not gr else "بصوتك" if self.ar else "Your voice"); head = head or ("إيميل" if self.ar else "Email"); f = self.fit(pill, 38, 200); pw = self.wd(pill, f) + 44; px = q(-324) if self.ar else 324 - pw
        lines = "".join(self.tx(l, q(322), 306 + 92 * k, 58, "#17171a", "s", maxw=644) for k, l in enumerate(rest)) if rest else "".join(R(322 - w if self.ar else -322, 288 + 60 * k, w, 20, 10, "#c3c3cd") for k, w in enumerate((640, 520, 600, 420, 560)))
        return paper(-360, 0, 720, 640, 14) + self.tx(head, q(322), 68, 50, "#17171a", "s", maxw=380) + R(px, 36, pw, 62, 14, "#0F8A3F" if gr else "#17171a") + self.tx(pill, px + pw / 2, 67, f) + g("f", R(-328, 124, 656, 126, 12, "url(#g)" if gr else "url(#r)", filter="url(#gg)" if gr else "url(#gr)"), self.tx(first, 0, 188, 68, maxw=610)) + lines

    def email(self, sid, t0, t1, first, tone="red", rest=None, pill=None, head=None, enter=True, pulse=None, beats=1, zoom=None, stamp=None, t_stamp=None, label="email", **k):
        """THE MISTAKE: one real message rising out of its envelope, one line of it marked. The hook (enter=False: there on frame 0), its close look (zoom = the time the letter comes out towards us, stamp = a verdict that a rubber stamp
        slams on it) and the last page (first="? ? ?"). tone "red" = the line gives you away, "green" = it is yours; rest = None (grey bars) or up to three more lines"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); far, near = {"x": 540, "y": 40, "scale": .84, "rotation": -1.5}, {"x": 480, "y": 66, "scale": .92, "rotation": -5}; close = zoom is not None; only = bool(stamp) and not close; s = self.sgn; near = {**near, "x": self.X(480), "rotation": 5 * s}
        back = g("b", g("o", P("M190,330L540,64L890,330Z", "#55555e"), P("M190,332L540,72L890,332Z", "url(#k)", stroke="#77777f", stroke_width=3)), R(190, 328, 700, 350, 20, "#1b1b1f")); ke = '<linearGradient id="ke" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#77777f"/><stop offset="1" stop-color="#2c2c32"/></linearGradient>'
        front = g("e", P("M190,352L470,540Q540,582 610,540L890,352V660A20,20 0 0 1 870,680H210A20,20 0 0 1 190,660Z", "url(#ke)", stroke="#b9b9c3", stroke_width=3), ke, L("M200,672L452,528M880,672L628,528", "#b9b9c3", 3), filter="url(#sh)"); st_ = ""
        if stamp:
            sx, sz = self.X(440), self.fit(stamp, 124, 520); w = max(300, self.wd(stamp, sz) + 110)
            st_ = g("s", rot(sx, 424, 11 * s, G(R(-w / 2, -104, w, 208, 20, "none", stroke="#D8141C", stroke_width=17), R(-w / 2 + 26, -78, w - 52, 156, 10, "none", stroke="#D8141C", stroke_width=5), self.tx(stamp, 0, 2, sz, "#D8141C"), filter="url(#ink)"))) + g("h", rot(self.X(868), 430, -20 * s, E(0, 196, 190, 30, "#000", opacity=".5", filter="url(#b8)"), R(-160, 120, 320, 58, 12, "#5c060a"), R(-160, 112, 320, 34, 10, "url(#rh)"), R(-172, 54, 344, 66, 18, "url(#kh)"), P("M-46,60C-40,-20 -70,-60 -70,-130A70,70 0 0 1 70,-130C70,-60 40,-20 46,60Z", "url(#kh)"), E(-22, -146, 18, 30, "#fff", opacity=".25"), L("M-168,62H168", "#8e8e99", 3), filter="url(#sh)"))
        self.art(sid, t0, t1, ("" if only else back) + g("q", g("c", self._letter(sid, first, tone, rest, pill, head))) + ("" if only else front) + st_, label, "g" if tone == "green" else "r", fade=close or only, **{"keys": [self.t(t_stamp) - .5, self.t(t_stamp) + .5] if stamp else None, **({} if enter else {"via": "none"}), **k})
        self.st(f"#{sid}c", {**(near if only else far), "svgOrigin": "0 0"}, 0)
        if enter:
            for q in ("b", "e") if not only else (): self.into(f"#{sid}{q}", t0, "fade", None, None)
            if only: self.into(f"#{sid}q", t0, "rise", None, "whoosh-soft", "the message")
            else: self.ft(f"#{sid}o", {"scaleY": 0, "svgOrigin": "540 332"}, {"scaleY": 1, "duration": .3, "ease": "power2.out"}, t0 + .1); self.ft(f"#{sid}q", {"y": 240, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .55, "ease": "power3.out"}, t0 + .24); self.vis.append(t0); self.sfx("whoosh-soft", t0, "the letter comes out")
        if pulse is not None: p = self.t(pulse); self.hit(f"#{sid}f", p, 1.04, .2); self.sfx("marker" if beats == 1 else "tick", p if beats == 1 else p + .02, "the line that counts")
        if close:
            z = self.t(zoom); self.go(f"#{sid}c", z, far, near, .6, "power2.inOut", (0, 0)); self.vis.append(z + .1); self.sfx("zoom", z, "the letter comes close")
            for q in "be": self.go(f"#{sid}{q}", z, {"y": 0, "opacity": 1}, {"y": 60, "opacity": 0}, .4, "power1.in")
        if stamp:
            u = self.t(t_stamp); X = self.X; dx, dy = X(440) - X(868), -128; self.st(f"#{sid}s", {"opacity": 0}, 0); self.st(f"#{sid}s", {"opacity": 1}, u + .15); self.ft(f"#{sid}h", {"x": dx, "y": dy - 130, "rotation": 31 * s, "opacity": 0, "transformOrigin": "50% 50%"}, {"x": dx, "y": dy, "rotation": 31 * s, "opacity": 1, "duration": .36, "ease": "power2.inOut"}, u - .21)
            self.go(f"#{sid}h", u + .4, {"x": dx, "y": dy, "rotation": 31 * s}, {"x": 0, "y": 0, "rotation": 0}, .5, "power2.inOut"); self.vis += [u + .12, u + .4]; self.sfx("stamp", u + .15, "the verdict")

    def compare(self, sid, t0, t1, before, after, rest, t_turn, pills=(None, None), head=None, label="before and after"):
        """THE PROOF: the same message before and after; at t_turn the red layer is pulled off and yours is under it. The strongest moment: put it at 70 to 80 % and leave the second before it quiet"""
        t0, t1, t = self.t(t0), self.t(t1), self.t(t_turn) - .02; g = self.gid(sid); X = self.X
        pb, pa = pills[0] or "AI", pills[1] or ("بصوتك" if self.ar else "Your voice"); chip = lambda s, f_, c: (lambda f, w: R((130 if self.ar else 950 - w), 168, w, 64, 32, f_) + self.tx(s, (130 + w / 2 if self.ar else 950 - w / 2), 200, f, c))(self.fit(s, 40, 220), self.wd(s, self.fit(s, 40, 220)) + 52)
        curl = '<linearGradient id="curl" x1="0" y1=".45" x2="1" y2=".55"><stop offset="0" stop-color="#7d1217"/><stop offset=".45" stop-color="#ff8f93"/><stop offset=".62" stop-color="#FF3038"/><stop offset="1" stop-color="#8E0A10"/></linearGradient>'
        edge, s = ("M-900,40H612L463,720H-900Z", 1) if self.ar else ("M1980,40H468L617,720H1980Z", -1)      # what is still red: everything on the far side of a slanted edge
        green = G(R(70, 120, 940, 500, 34, "#0a4f24", transform="translate(0 16)"), R(70, 120, 940, 500, 34, "url(#g)"), filter="url(#gg)") + R(74, 124, 932, 200, 30, "url(#gl)", opacity=".6") + chip(pa, "rgba(0,0,0,.28)", "#fff") + self.tx(after, X(960), 206, 66, al="s", maxw=560) + "".join(self.tx(l, X(960), 330 + 100 * k, 62, al="s", maxw=840) for k, l in enumerate(rest or [])) + g("t", ok(X(150), 550, 46))
        red = G(R(70, 120, 940, 500, 34, "#3d0609", transform="translate(0 16)"), R(70, 120, 940, 500, 34, "url(#r)"), filter="url(#sh)") + R(74, 124, 932, 200, 30, "url(#gl)", opacity=".45") + chip(pb, "rgba(0,0,0,.35)", "#fff") + self.tx(before, X(960), 316, 84, al="s", maxw=825) + "".join(R(960 - w if self.ar else 120, 420 + 56 * k, w, 20, 10, "rgba(255,255,255,.34)") for k, w in enumerate((800, 640, 720)))
        cu = g("u", P("M586,96C640,120 640,170 600,250L520,620C500,660 470,660 452,640L470,610L586,130Z", "#000", opacity=".45", filter="url(#b8)"), P("M586,100C650,110 648,190 616,290L540,600C524,664 480,668 456,634Q486,640 500,590L588,210Q606,130 586,100Z", "url(#curl)", stroke="rgba(255,255,255,.35)", stroke_width=2), curl)
        self.art(sid, t0, t1, f'<clipPath id="pl"><path id="{sid}k" d="{edge}"/></clipPath>' + E(540, 360, 620, 430, "url(#Lg)", id=f"{sid}l") + g("g", green) + G(red, clip_path="url(#pl)") + self.M(cu), label, None, keys=[t - .25, t + .4, t1 - .38]); self.vis.append(t0)
        self.st(f"#{sid}g", {"opacity": 0}, 0); self.st(f"#{sid}g", {"opacity": 1}, max(t0 + .01, t - .03)); self.ft(f"#{sid}k", {"x": 600 * s}, {"x": -620 * s, "duration": .9, "ease": "power2.inOut"}, t); self.ft(f"#{sid}u", {"x": 600}, {"x": -620, "duration": .9, "ease": "power2.inOut"}, t); self.st(f"#{sid}u", {"opacity": 0}, 0); self.st(f"#{sid}u", {"opacity": 1}, t + .02); self.st(f"#{sid}u", {"opacity": 0}, t + .9)
        self.into(f"#{sid}l", t + .2, "fade", None, None, d=.6); self.into(f"#{sid}t", t + .85, "pop", None, None); self.vis += [t + .02, t + .5]; self.sfx("shimmer", t + .02, "it turns into yours"); self.sfx("impact", t + .84, "it is yours")

    def proof(self, sid, t0, t1, name, t_mark=None, tone="red", zoom=True, label=None):
        """A REAL WEB PAGE with the quoted words marked (made by studio/proof, see tools/proof/README.md): the page stands there with its address; at t_mark it dims, the quoted line lifts off it towards us and a marker runs over the
        words. name = the capture's name; t_mark = one time, or one per --find. The words on the page must say what the speaker says at that moment."""
        t0, t1 = self.t(t0), self.t(t1); J = json.load(open(self._find(f"assets/proof/{name}.json", [], "the capture (studio/proof)"))); src = f"assets/proof/{name}.png"; self._find(src, [], "the captured page"); s = self.sgn
        bw = 860; bar = 66; ih = bw * J["h"] / J["w"]; h = min(bar + ih, 640); y = 360 - h / 2; ts = [self.t(x) for x in (t_mark if isinstance(t_mark, (list, tuple)) else [t_mark] if t_mark is not None else [])]; ms = J["marks"]
        if len(ts) > len(ms): raise BuildError(f"proof {name}: {len(ts)} mark times but {len(ms)} marked places")
        c, bg = {"red": (RED, "rgba(255,40,48,.36)"), "green": ("#16A34A", "rgba(34,197,94,.36)")}[tone]; pw = Image.open(os.path.join(self.P, src)).size[0]; strips = []
        for k, t in enumerate(ts):
            Ls = ms[k]["lines"]; a, b, u, v = min(l[0] for l in Ls), max(l[0] + l[2] for l in Ls), min(l[1] for l in Ls), max(l[1] + l[3] for l in Ls); lh = max(l[3] for l in Ls); fw = min(1, max(b - a + .05, .42)); fx = max(0, min(1 - fw, (a + b) / 2 - fw / 2)); fy = max(0, u - .42 * lh); fh = min(1, v + .42 * lh) - fy
            sw = min(900, fw * max(bw * 1.3, min(pw * 1.25, bw * 2.6))); im = sw / fw; ip = im * J["h"] / J["w"]
            if fh * ip > 400: z = 400 / (fh * ip); sw, im, ip = sw * z, im * z, ip * z
            hl = "".join(f'<div id="{sid}m{k}{j}" class="abs" style="left:{(x - fx) * im - 4:.1f}px;top:{(yy - fy) * ip - 1:.1f}px;width:{w * im + 8:.1f}px;height:{hh * ip + 2:.1f}px;background:{bg};border-bottom:6px solid {c};border-radius:4px;mix-blend-mode:multiply;transform-origin:{"100%" if ms[k]["dir"] == "rtl" else "0%"} 50%"></div>' for j, (x, yy, w, hh) in enumerate(Ls))
            strips.append((k, t, len(Ls), f'<div id="{sid}s{k}" class="abs" style="left:{540 - sw / 2:.0f}px;top:{360 - fh * ip / 2:.0f}px;width:{sw:.0f}px;height:{fh * ip:.0f}px"><div class="abs" style="inset:0;transform:rotate({4 * s}deg);background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 0 0 2px rgba(255,255,255,.25),0 34px 60px rgba(0,0,0,.85)"><img src="{src}" style="position:absolute;left:{-fx * im:.0f}px;top:{-fy * ip:.0f}px;width:{im:.0f}px;height:{ip:.0f}px;max-width:none">{hl}</div></div>'))
        dot = "".join(f'<div class="abs" style="left:{24 + 26 * i}px;top:25px;width:16px;height:16px;border-radius:50%;background:#a9a9b4"></div>' for i in range(3)); tilt = f"matrix(.95,{.07 * s:.2f},{-.04 * s:.2f},.95,0,0)" if ts else "none"
        page = (f'<div id="{sid}c" class="abs" style="left:{540 - bw / 2:.0f}px;top:{y:.0f}px;width:{bw}px;height:{h:.0f}px"><div class="abs" style="inset:0;transform:{tilt};border-radius:22px;overflow:hidden;background:#fff;box-shadow:0 0 0 2px rgba(127,127,127,.35),0 30px 70px rgba(0,0,0,.7)"><img src="{src}" style="position:absolute;left:0;top:{bar}px;width:{bw}px;height:{ih:.0f}px">'
                f'<div class="abs" style="left:0;top:0;width:{bw}px;height:{bar}px;background:#dcdce2">{dot}<div class="abs mid" style="left:130px;top:11px;width:{bw - 260}px;height:44px;border-radius:22px;background:#fff;color:#222;font-size:{self.fit(J["domain"], 30, bw - 320):.0f}px" dir="ltr">{J["domain"]}</div></div><div id="{sid}d" class="abs" style="inset:0;background:#000;opacity:0"></div></div></div>')
        self.art(sid, t0, t1, "", label or f"real page: {J['domain']}", "w", over=page + "".join(x[3] for x in strips), keys=[min(t1 - .2, x[1] + .55) for x in strips] or None); self.into(f"#{sid}c", t0, "pop", None, "whoosh-soft", "the real page")
        if ts: self.go(f"#{sid}d", max(t0 + .2, ts[0] - .3), {"opacity": 0}, {"opacity": .72}, .3, "power1.out")
        for k, t, nl, _ in strips:
            e = max(t0 + .22, t - .26); self.into(f"#{sid}s{k}", e, "rise", None, None); self.sfx("marker", t, "marker on the real words"); self.vis.append(t)
            for j in range(nl): self.ft(f"#{sid}m{k}{j}", {"scaleX": 0}, {"scaleX": 1, "duration": .4, "ease": "power2.inOut"}, t + .06 + .3 * j)
            if k + 1 < len(strips): self.go(f"#{sid}s{k}", max(t0 + .22, strips[k + 1][1] - .3), {"opacity": 1, "y": 0}, {"opacity": 0, "y": -24}, .2, "none")

    def solid(self, sid, t0, t1, what, tone="red", t_spin=None, tag=None, t_tag=None, enter=True, label=None):
        """A REAL 3D OBJECT, glossy, on a lit stage: the light comes on, the object comes in and turns slowly. what = a name from ICON, or an .svg file in the project (a logo: outlines, no pictures or text in it).
        tone: "red" | "green" | "ink" (white) | "two" (an icon in white with its red part) | "own" (the file's own colours, for a logo). t_spin = one time or a list: a full turn on the word. tag = a short label on the stage. How it works: tools/three/README.md"""
        t0, t1 = self.t(t0), self.t(t1); g = self.gid(sid); col = {"red": "#E3131B", "green": "#22C55E", "ink": "#F2F2F5", "own": None, "two": None}[tone]
        if tone == "two" and what not in ICON3D: raise BuildError(f"solid {sid}: tone='two' is for the icons; use tone='own' for a file")
        svg = icon3d(what) if what in ICON3D else open(self._find(what, [], "the drawing (.svg)"), encoding="utf-8").read(); shutil.copy(SOLID, os.path.join(self.P, "assets", "solid.min.js"))
        if not re.search(r"<(path|rect|circle|ellipse|polygon|polyline|line)\b", svg): raise BuildError(f"solid {sid}: {what} has no outlines (a picture or live text inside?). Export the logo as outlines")
        if col is None and re.search(r"url\(\s*#|currentColor", svg): raise BuildError(f"solid {sid}: {what} uses gradients or currentColor, which tone='own' cannot show. Use flat colours in the file, or tone='ink'")
        if not getattr(self, "_solid", False): self.add_html('<script src="assets/solid.min.js"></script>'); self._solid = True
        spins = [self.t(x) for x in (t_spin if isinstance(t_spin, (list, tuple)) else [t_spin] if t_spin is not None else [])]; cw, ch = 940, 760; rc, gl = {"red": ("#FF3038", "url(#Lr)"), "green": ("#22C55E", "url(#Lg)")}.get(tone, ("#fff", "url(#Lw)")); up = 22 if tag else 0
        stage = E(540, 628, 336, 62, "#0c0c0e", stroke="#55555e", stroke_width=3) + E(540, 602, 336, 62, "url(#k)", stroke="#7b7b86", stroke_width=2) + g("g", '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff" stop-opacity=".17"/><stop offset="1" stop-color="#fff" stop-opacity=".03"/></linearGradient>' + P("M372,14H708L880,610H200Z", "url(#cone)"), E(540, 598, 256, 44, gl), f'<g style="filter:drop-shadow(0 0 16px {rc})">' + L("M210,612A336,62 0 0 0 870,612", rc, 5) + "</g>") + g("f", E(545, 598, 120, 18, "#000", opacity=".75", filter="url(#b8)"))
        self.art(sid, t0, t1, stage, label or f"3D: {what}", None, keys=[t0 + .16, t0 + (t1 - t0) * .5] + [x + .35 for x in spins] + [t1 - .3], over=f'<div id="{sid}w" class="abs" style="left:{540 - cw // 2}px;top:{318 - ch // 2 - up}px;width:{cw}px;height:{ch}px"><canvas id="{sid}c" width="{cw}" height="{ch}" style="width:{cw}px;height:{ch}px"></canvas></div>'
                 + (f'<svg width="1080" height="720" viewBox="0 0 1080 720" style="position:absolute;left:0;top:0;overflow:visible">{self._own(sid, self.label_(f"{sid}t", tag, 540, 650, 56, 760, "g" if tone == "green" else "r"))}</svg>' if tag else ""))
        o = json.dumps({"svg": svg, "color": col, "t0": round(t0, 3), "t1": round(t1, 3), "enter": enter, "spins": [round(x, 3) for x in spins], "dir": self.sgn}).replace("</", "<\\/")
        self.js(f'(() => {{ const paint = Solid(document.getElementById("{sid}c"), {o}), P = {{u: 0}}; paint({t0:.3f}); tl.fromTo(P, {{u: 0}}, {{u: 1, duration: {t1 - t0:.3f}, ease: "none", immediateRender: false, onUpdate: () => paint({t0:.3f} + P.u * {t1 - t0:.3f})}}, {t0:.3f}); window.addEventListener("hf-seek", (e) => paint(e.detail.time)); }})();')
        if enter: self.into(f"#{sid}g", t0 + .04, "fade", None, None, d=.3); self.into(f"#{sid}f", t0 + .2, "fade", None, None, d=.3); self.ft(f"#{sid}w", {"y": -40, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .45, "ease": "power3.out"}, t0 + .06); self.sfx("whoosh-soft", t0 + .08, "3D object drops in")
        for x in spins: self.vis.append(x + .1); self.sfx("whoosh-soft", x + .1, "3D object spins")
        if tag: self.into(f"#{sid}t", self.t(t_tag) if t_tag is not None else t0 + .5, "pop", None, "pop", "tag")

    def marks(self, sid, t0, t1, items, label="marks on real sentences"):
        """up to 3 real sentences on torn strips; a red pen goes over each one and names what is typical in it. items = [(sentence, name, t), ...]"""
        t0, t1 = self.t(t0), self.t(t1); n = len(items); g = self.gid(sid); X = self.X; h, tip = [], []; gap = {1: 0, 2: 230, 3: 200}[min(n, 3)]; y0 = 350 - gap * (n - 1) / 2
        for k, (s, l, t) in enumerate(items):
            c = y0 + gap * k; fl_ = self.fit(l, 54, 300); wl = self.wd(l, fl_); f = self.fit(s, 64, 1010 - 70 - wl - 150); w = self.wd(s, f) + 64; x = 1020 - w; xx = x if self.ar else 60; tip.append((X(x + 14), c + 46))
            h.append(g(f"r{k}", sw(xx, c - 54, w, 108, k * 3 + 2), self.tx(s, X(1020 - 32), c, f, "#0b0b0d", "s")) + g(f"l{k}", L(f"M{X(x - 20)},{c}H{X(x - 72)}", "#8e8e99", 5, stroke_dasharray="1 13"), g(f"a{k}", self.tx(l, X(x - 94), c, fl_, "#fff", "s")), g(f"b{k}", self.tx(l, X(x - 94), c, fl_, "#FF4A50", "s"))) + self.dr(f"{sid}h{k}", f"M{X(1020 - 24)},{c + 42}Q{X(x + w / 2):.0f},{c + 34} {X(x + 18):.0f},{c + 46}", RED, 13))
        a = 112 * -self.sgn; self.art(sid, t0, t1, "".join(h) + g("p", rot(0, 0, a, pen(0, 0, 0, "url(#kh)"))), label, "w", keys=[min(t1 - .3, self.t(i[2]) + .45) for i in items]); ts = [self.t(i[2]) for i in items]; s = self.sgn; prev = (X(1180), 620)
        for k, t in enumerate(ts):
            a, b = (X(1020 - 24), tip[k][1] - 6), tip[k]; self.into(f"#{sid}r{k}", t0 + .07 * k, "slide", None, "paper" if k == 0 else None, "strips stick on", rotation=6 * -s); m = max(t0 + .1, t - .42, ts[k - 1] + .46 if k else 0); m = min(m, t - .12)
            self.ft(f"#{sid}p", {"x": prev[0], "y": prev[1]}, {"x": a[0], "y": a[1], "duration": min(.4, t - m), "ease": "power2.inOut"}, m); self.draw(f"#{sid}h{k}", t, .45, "marker", "the pen marks it"); self.go(f"#{sid}p", t, {"x": a[0], "y": a[1]}, {"x": b[0], "y": b[1]}, .45, "power2.inOut"); self.into(f"#{sid}l{k}", t + .4, "pop", None, None, "what is typical"); prev = b
            if k + 1 < n: self.go(f"#{sid}b{k}", ts[k + 1] + .1, {"opacity": 1}, {"opacity": 0}, .16, "none")

    def strike(self, sid, t0, t1, items, label="crossed out"):
        """up to 3 things to stop saying or doing. The first one is a slab that cracks in two; the others get a line through them. items = [(text, t in, t crossed), ...]. Bring the hook's sentence back as the first one"""
        t0, t1 = self.t(t0), self.t(t1); n = len(items); g = self.gid(sid); X = self.X; s, a, b = items[0]; f = self.fit(s, 100, 810); w = self.wd(s, f) + 110; cy = 250 if n > 1 else 350; ws = s.split(); sp = f * .27; gap = max(18, 56 - sp) if len(ws) > 1 else 0; w += gap; x0 = 540 + w / 2 - 55
        cut = min(((x0 - self.wd(" ".join(ws[:i]), f) - (sp + gap) / 2, i) for i in range(1, len(ws))), key=lambda x: abs(x[0] - 540)) if len(ws) > 1 else (540 + w * .04, 0); cut, at_ = cut
        z = [(cut + d, cy - 108 + 36 * j) for j, d in enumerate((-7, 9, -8, 10, -9, 8, -6))]; z = [(X(x), y) for x, y in z]; side = lambda x: [(x, cy + 200), (x, cy - 200)]
        slab = R(540 - w / 2, cy - 96 + 16, w, 192, 22, "#050506") + R(540 - w / 2, cy - 96, w, 192, 22, "url(#kx)", stroke="rgba(255,255,255,.3)", stroke_width=2.5) + (self.tx(" ".join(ws[:at_]), X(x0), cy + 2, f, al="s") + self.tx(" ".join(ws[at_:]), X(cut - (sp + gap) / 2), cy + 2, f, al="s") if at_ else self.tx(s, 540, cy + 2, f)); kx = '<linearGradient id="kx" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a5a63"/><stop offset="1" stop-color="#26262b"/></linearGradient>'
        part = lambda i, rest_: g(i, f'<clipPath id="c{i}"><path d="{line(z + rest_)}Z"/></clipPath>' + G(G(slab, clip_path=f"url(#c{i})"), filter="url(#sh)"), g(i + "e", L(line(z[1:6]), "#FF3038", 8), L(line(z[1:6]), "#fff", 3), filter="url(#gr)")); rest = []
        for k, (s_, _, _) in enumerate(items[1:], 1):
            m = 440 if n == 3 else 860; ls = s_; fs = self.fit(ls, 72, m); wx = self.wd(ls, fs); cx = 540 if n == 2 else X(778 if k == 1 else 292); y = 570; rest.append(g(f"r{k}", self.tx(ls, cx, y, fs, "#d6d6de")) + self.dr(f"{sid}s{k}", f"M{cx + wx / 2 + 18 if self.ar else cx - wx / 2 - 18:.0f},{y + 12}L{cx - wx / 2 - 18 if self.ar else cx + wx / 2 + 18:.0f},{y - 6}", "#FF3038", 11))
        self.art(sid, t0, t1, g("r0", kx, g("w", part("a", side(-300)), part("d", side(1380)))) + "".join(rest), label, "r", keys=[min(t1 - .3, self.t(i[2]) + .45) for i in items])
        for k, (_, a, b) in enumerate(items):
            a, b = self.t(a), self.t(b); self.into(f"#{sid}r{k}", a, "slide", None, "swipe", "a thing to stop"); self.vis.append(b)
            if k: self.draw(f"#{sid}s{k}", b, .4, "marker", "crossed out"); self.go(f"#{sid}r{k}", b + .1, {"opacity": 1}, {"opacity": .55}, .2)
            else:
                self.sfx("glitch", b, "it cracks", db=-3); pass
                for q, o, v in (("a", -1, 34), ("d", 1, -14)): self.into(f"#{sid}{q}e", b, "fade", None, None, d=.12); self.go(f"#{sid}{q}", b + .04, {"x": 0, "y": 0, "rotation": 0}, {"x": 26 * o, "y": v * .8, "rotation": 3 if o < 0 else -4}, .45, "power2.out")

    def aloud(self, sid, t0, t1, bad, good, t_bad, t_good, label="read aloud"):
        """a flat voice (red dots) goes through a speaker and comes out alive (a green wave): a sentence read aloud trips at t_bad and is said another way at t_good"""
        t0, t1, tb, tg = self.t(t0), self.t(t1), self.t(t_bad), self.t(t_good); g = self.gid(sid); X = self.X; hs = [.16, .3, .52, .42, .75, 1, .62, .86, .5, .92, .7, .36, .58, .22]; cy = 266; one = lambda s, t, fill, gl_, y, i, m: (lambda f: (lambda w: g(i, R(540 - w / 2, y - 62, w, 124, 30, fill, filter=gl_), R(540 - w / 2 + 3, y - 59, w - 6, 52, 26, "url(#gl)"), self.tx(s, 540, y, f), m(540 + self.sgn * (w / 2 - 6), y - 58, 34)))(self.wd(s, f) + 90))(self.fit(s, 66, 860))
        self.art(sid, t0, t1, "".join(g(f"g{i}", R(X(68 + i * 32 + 10) - 10, cy - h * 168, 20, h * 336, 10, "url(#g)")) for i, h in enumerate(hs)) + "".join(g(f"b{i}", R(X(1000 - i * 32 + 10) - 10, cy - (6 + 3 * (i % 3)), 20, 12 + 6 * (i % 3), 7, "url(#r)")) for i in range(13)) + g("s", C(X(540), cy, 78, "url(#ballw)", filter="url(#gw)"), ic("voice", 540, cy, 86, "#17171a"))
                 + one(bad, tb, "url(#k)", "url(#sh)", 588, "p", lambda *a: "") + one(bad, tb, "url(#rd)", "url(#gr)", 588, "h", no) + one(good, tg, "url(#g)", "url(#gg)", 588, "o", ok), label, "w", keys=[(t0 + tb) / 2, tb + .5, min(t1 - .18, tg + .45)]); s = self.sgn
        self.into(f"#{sid}s", t0, "pop", None, "panel", "the speaker"); self.into(f"#{sid}p", t0 + .06, "rise", None, None, y=90)
        for i in range(13): self.into(f"#{sid}b{i}", t0 + .1 + .05 * i, "fade", None, "tick" if i == 0 else None, "a flat voice"); self.go(f"#{sid}b{i}", tg - .06 + .02 * (12 - i), {"x": 0, "opacity": 1}, {"x": s * (150 - 10 * i), "opacity": 0}, .36, "power1.in")
        self.into(f"#{sid}h", tb, "fade", None, "error", "it trips", d=.2); [self.go(f"#{sid}{q}", tg - .14, {"opacity": 1}, {"opacity": 0}, .14, "none") for q in "ph"]
        for i in range(len(hs)):
            e = tg + .04 * (len(hs) - 1 - i); self.into(f"#{sid}g{i}", e, "growy", (0, cy), None, d=.4, ease="power2.out")
            if t1 - e > 1.6: self.go(f"#{sid}g{i}", e + .4, {"scaleY": 1}, {"scaleY": .72 + .08 * (i % 3)}, .5, "sine.inOut", (0, cy), yoyo=True, repeat=1)      # the voice moves once more, then it rests
        self.into(f"#{sid}o", tg, "pop", None, "success", "said the right way")

    def pages(self, sid, t0, t1, names, t_line=None, label="pages"):
        """two or three pages land one by one ("collect three texts"); at t_line a red paper clip is pushed down over them. names = [(name, t), ...]"""
        t0, t1 = self.t(t0), self.t(t1); n = len(names); g = self.gid(sid); X = self.X; br = lambda x, y, ws, gp: "".join(R((x - w) if self.ar else -x, y + i * gp, w, 14, 7, "#c3c3cd") for i, w in enumerate(ws))
        looks = [lambda: br(116, -92, [232, 200, 232, 140, 232, 190, 90], 40), lambda: R(-44 if self.ar else -128, -60, 172, 62, 22, "#c3c3cd") + R(-128 if self.ar else -62, 16, 190, 62, 22, "#17171a") + R(-8 if self.ar else -128, 92, 136, 62, 22, "#c3c3cd"), lambda: R(-116, -96, 232, 150, 10, "#d3d3dc") + P("M-116,54V10L-40,-50L20,20L56,-16L116,40V54Z", "#8e8e99") + br(116, 86, [232, 170], 34)]
        spot = {1: [(540, 400, 0, 1.1)], 2: [(680, 400, 9, 1.05), (400, 400, -8, 1.05)], 3: [(786, 408, 14, 1), (540, 412, 0, 1.06), (294, 408, -14, 1)]}[min(3, n)]; h = {}
        for k, (s, _) in enumerate(names):
            x, y, a, z = spot[k]; h[k] = g(f"p{k}", rot(X(x), y, a * -self.sgn, paper(-156, -224, 312, 460, 12), self.tx(s, 0, -150, 54, "#17171a", maxw=236), looks[k % 3](), s=z))
        order = [0, 2, 1] if n == 3 else list(range(n))
        self.art(sid, t0, t1, "".join(h[k] for k in order) + (G(g("u", clipd()), transform=f"translate({540 + {1: -96, 2: 0}.get(n, -132) * self.sgn} 216) scale(.76) translate(-526 -266)") if t_line is not None else ""), label, "w", keys=[self.t(names[-1][1]) + .4] + ([min(t1 - .2, self.t(t_line) + .5)] if t_line is not None else []))
        for k, (_, t) in enumerate(names): x, y, a, z = spot[k]; self.into(f"#{sid}p{k}", self.t(t), "drop", None, "paper", "a page lands", rotation=3 * (-1) ** k)
        if t_line is not None:
            t = self.t(t_line); self.ft(f"#{sid}u", {"y": -90, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .4, "ease": "power2.out"}, t); self.vis.append(t); self.sfx("click", t + .22, "the clip holds them")
            for k in range(n): self.go(f"#{sid}p{k}", t + .22, {"y": 0, "x": 0}, {"y": 6, "x": (540 - X(spot[k][0])) * .1}, .4, "power2.inOut")

    def collect(self, sid, t0, t1, icons, t_go, into="folder", label="everything in one place", name=None):
        """two to four papers fall into one red folder ("save it all in ..."). icons = names from ICON; t_go = when they go in; name = the word on the folder (else the icon `into`)"""
        t0, t1, tg = self.t(t0), self.t(t1), self.t(t_go); n = len(icons); g = self.gid(sid); X = self.X; xs = {1: [540], 2: [650, 430], 3: [740, 540, 340], 4: [790, 624, 456, 290]}[min(4, n)]; mark = self.tx(name, 540, 540, 118, maxw=640) if name else ic(into, 540, 540, 170, "#fff", "#fff") if into != "folder" else ic("check", 540, 540, 150).replace(GRN, "#fff")
        fold = g("k", self.M(P("M210,300A28,28 0 0 1 238,272H420L470,320H842A28,28 0 0 1 870,348V640H210Z", "#6a070c"))); lv = "".join(g(f"o{k}", leaf(X(x), 276 + abs(k - (n - 1) / 2) * 20, (k - (n - 1) / 2) * -9 * self.sgn * -1, icn)) for k, (icn, x) in enumerate(zip(icons, xs)))
        self.art(sid, t0, t1, fold + lv + g("f", P("M150,404A30,30 0 0 1 180,372H900A30,30 0 0 1 930,404L884,644A36,36 0 0 1 850,672H230A36,36 0 0 1 196,644Z", "url(#r)"), P("M154,404A28,28 0 0 1 180,376H900A28,28 0 0 1 926,404L914,470H166Z", "url(#gl)"), g("m", mark), filter="url(#gr)"), label, "r", keys=[tg - .1, min(t1 - .2, tg + .6)])
        for q in "kf": self.into(f"#{sid}{q}", t0, "rise", None, "pop" if q == "f" else None, "the folder")
        for k, x in enumerate(xs[:n]):
            up = -150 - 14 * (k % 2); e = t0 + .2 + .16 * k; self.ft(f"#{sid}o{k}", {"opacity": 0, "y": up - 40, "x": (X(x) - 540) * .22, "rotation": 6 * (-1) ** k, "transformOrigin": "50% 50%"}, {"opacity": 1, "y": up, "x": (X(x) - 540) * .22, "rotation": 6 * (-1) ** k, "duration": .34, "ease": "power3.out"}, e)
            u = tg + .2 * k; self.go(f"#{sid}o{k}", u, {"y": up, "x": (X(x) - 540) * .22, "rotation": 6 * (-1) ** k}, {"y": 0, "x": 0, "rotation": 0}, .45, "power2.inOut"); self.vis += [e, u]
        self.sfx("paper", tg, "papers go in"); self.sfx("success", tg + .2 * (n - 1) + .45, "saved")

    # ---- page
    def _warm(self):
        """measure every text of the video's script in one go (one Chrome start instead of one per text)"""
        self._warmed = True; f = getattr(sys.modules.get("__main__"), "__file__", None); out = set()
        if not f or not os.path.exists(f): return
        for n in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
            if not (isinstance(n, ast.Constant) and isinstance(n.value, str) and 0 < len(n.value) < 60) or re.search(r"[<>/{}=_\n]", n.value): continue
            ws = re.sub(r"[*~\[\]]", "", n.value).split(); out |= {" ".join(ws[i:j]) for i in range(len(ws)) for j in range(i + 1, len(ws) + 1)} if len(ws) < 6 else {" ".join(ws)}
        if out: self.measure([(x, self.F, self.WM) for x in sorted(out)])

    def measure(self, items):
        """the kit measures only its Arabic fonts: lend it the skill's Latin files for the call (the serif in italic, as the titles use it)"""
        if not getattr(self, "_warmed", False): self._warm()
        lent = [f for f in {i[1] for i in items} if f not in FONTS]
        for fam in lent:
            stem, wt = FR.FACES.get(fam + ":italic") or FR.FACES[fam]
            AK.FONTS[fam] = [{"weight": wt, "file": os.path.join(FR.FONTS, f"{stem}-{r}.woff2"), "range": FR.RANGES[r]} for r in ("latin", "cyrillic") if os.path.exists(os.path.join(FR.FONTS, f"{stem}-{r}.woff2"))]
        try:
            return ArReel.measure(self, items)
        finally:
            for fam in lent: AK.FONTS.pop(fam, None)

    def font_css(self, families):
        a = [f for f in families if f in FONTS]; b = [f for f in families if f not in FONTS]
        return ArReel.font_css(self, a) + "\n" + (FR.Reel.font_css(self, b) if b else "")

    def finish_style(self, still=3.0, short=2.5, busy=1.6):
        """the style's own checks, then the page. still: the longest stretch without a new element on screen (aim for one new thing a second, then rest). short: no picture stands for less; busy: more new things a second than this is a rush"""
        self.fx.finish(covered=lambda t: any(k == "face" and abs(a - t) < .14 for a, k in self.segs), opened=lambda t: any(i and k == "stage" and abs(a - t) < .3 for i, (a, k) in enumerate(self.segs))); self.notes += self.fx.notes
        self._place_sounds(); ev = sorted({round(t, 2) for t in self.vis if t < self.TV}); face = sum((self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T) - t for i, (t, k) in enumerate(self.segs) if k == "face")
        gaps = sorted(((b - a, a, b) for a, b in zip([0] + ev, ev + [self.TV]) if self.mode((a + b) / 2) == "stage"), reverse=True); pct = 100 * face / self.T
        held = lambda a: any(abs(a - h) < .6 for h in self._hold); longest = next((g for g in gaps if not held(g[1])), gaps[0])
        self.notes.append(f"Red Stage check: face full screen {pct:.0f} % (aim for 20-25 %; good reels of this kind: 11-31 %) | {len(ev)} new elements, {10 * len(ev) / self.T:.1f} per 10 s | longest still stretch {longest[0]:.2f} s at {longest[1]:.1f}")
        for g, a, b in gaps:
            if g > still and not held(a): self.notes.append(f"  TOO STILL: nothing new from {a:.2f} to {b:.2f} s")
        long_ = self.story_notes(); pages = [(sid, a, b) for sid, a, b, _ in self.scenes if not isinstance(long_.get(sid), Board)]
        if pages: self.notes.append(f"  a picture stands {sum(b - a for _, a, b in pages) / len(pages):.1f} s on average ({min(b - a for _, a, b in pages):.1f} to {max(b - a for _, a, b in pages):.1f}; aim for 3 to 6, two or three spoken lines)")
        for sid, a, b in pages:
            if b - a < short - .05: self.notes.append(f"  TOO SHORT: {sid} stands for only {b - a:.1f} s. Join it with its neighbour: one picture = one idea = two or three spoken lines")
            new = [t for t in ev if a <= t < b]; n = len(new) and 1 + sum(y - x > .18 for x, y in zip(new, new[1:]))      # what arrives together counts once
            if n > 4 and n / (b - a) > busy and sid not in long_: self.notes.append(f"  TOO BUSY: {sid} brings {n} new things in {b - a:.1f} s. One a second is enough")
        self.notes += self.too_late(pages)
        if self._map and self._map[0] > 10: self.notes.append(f"  THE MAP COMES LATE: first at {self._map[0]:.1f} s. Tease it in the first 10 s: spine(..., teaser=True)")
        if self._nohead: self.notes.append("  NO HEAD GIVEN: the speaker is placed by an example. Measure a frame scaled to 1920 px high and pass head={'cx':..,'t':..,'b':..}")
        if not self._now: self.notes.append("  EMPTY FIRST FRAME? The first title needs now=True, and the first scene must show its object at 0 (email(..., enter=False))")
        if not 8 <= pct <= 35: self.notes.append("  CHECK the balance: too much or too little full-screen face")
        for i, (sid, a, b, _) in enumerate(self.scenes):
            if any(k == "face" and a < t < b - .05 for t, k in self.segs): self.notes.append(f"  {sid} runs under a face shot: end it at the cut")
        for t, k in self.segs:
            if k == "face": self.beat(f"face{t:.0f}", "face", t, min(self.T, t + 1.2), "face", [t + .5])
        if self._defs: self.add_html('<svg width="0" height="0" style="position:absolute"><defs>' + "".join(DEFS[n].replace(f'id="{n}"', f'id="bl-{n}"') for n in sorted(self._defs)) + "</defs></svg>")
        self.build(f"Red Stage ({self.theme})", self.fonts)
