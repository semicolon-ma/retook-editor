"""Daylight: the builder. Rules, measurements and planning steps: STYLE.md next to this file. Read it first.

    import sys, os; sys.path.insert(0, os.environ["STUDIO"] + "/styles/daylight"); from daylight import *
    M = Daylight("projects/my-reel", series="Mon guide, épisode 2", head={"cx": 540, "t": 420, "b": 1010})
    M.layout([(0, "stage"), (8.7, "face"), (11.8, "stage")])               # stage = drawing + the speaker in the arched door, face = the door opens to the full screen
    M.title(0, 6.2, "Le piège des", "[3 biens]", now=True)                  # [ ] = the blue key tag; now = complete on frame 0
    M.sum("s1", 0, 6.2, [("500 MAD × 18 nuits = 9 000", 1.2), ("× 3 biens = 5 400 MAD", 4.1)], ring="5 400 MAD", homes=[.2, 3.6, 3.9])
    M.pic("p1", 6.2, 8.7, "3-12-am", times=["téléphone", "trois"])          # one of the 54 pictures, its moments on the spoken words
    M.caps(); M.finish_style()

Times are seconds or word refs ("mot", "mot#2", "^mot" = its end, "mot+0.1").
Scenes: pic (54 ready pictures, names and moments in pictures.py: INFO) | sum (a handwritten calculation) | free (your own drawing with the kit in light.py).
quiet=[(t0, t1), ...] on Daylight(...): no sound starts in there.
Files: daylight.py (this one: frame, titles, captions, door, sounds, timing), light.py (drawing kit), pictures.py (the 54 pictures).
"""
import glob, json, os, re, shutil, subprocess, sys
HOME = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HOME, os.path.join(os.environ.get("STUDIO") or os.path.join(HOME, "..", ".."), "kit")]
from ar_kit import *            # noqa: F401,F403
from storyboard import Board, Stories, View, bit, trace_      # noqa: F401  one page that stays: STYLE.md, "One page that stays"
import ar_kit as AK
import facereel as FR
import light as DL
import motion as MO             # how everything moves : kit/MOTION.md
import pictures as PX
from light import AC, HAND, K as NAVY, SO, WH, X, Z, archp, ci, gloss, house3, li, pa, rr, star8, tx, zellige      # noqa: F401  the kit, for free()

BOARD, BS, MID = 420, .82, 806    # the drawing board: 1080 x 768, shown at 82 % (886 x 630, so 97 px free at the sides and 130 to what is drawn), its middle at y 806
PUSH = 1.018                    # the slow push on a picture: 1.8 %, at rest after 78 % of the scene, like the small loops
PALE = .32                      # a caption word that has not been said yet
CAP = {"stage": (1186, 50), "face": (1300, 54)}                             # captions: top edge, size
on_page = lambda y: MID + (y - 384) * BS                                    # a height on the board -> on the page
DOOR = {"x": 128, "y": 1308, "w": 824, "h": 680, "r": 412, "hair": 1372}    # the opening of the arched door; hair = where the top of the head sits
LEFT, WIDE, TOP = 88, 904, 232                                              # titles: left edge, widest line, first line (nothing above y 220, nothing right of x 992)
TITLE_F, UI_F = "Bricolage Grotesque", "Plus Jakarta Sans"
GOOGLE = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&display=block"     # the title font is not stored here: the page loads it when it is built
GLUE = set("le la les l un une de du des d au aux à et ou en ton ta tes mon ma mes son sa ses ce cette ces pour par sur sans dans avec que qui ne n se s je tu il elle on nous vous c’est c'est est très plus fois".split())
WALL_AT = 'cx=".45" cy=".4" r=".8"'
WALL = [(0, "#F3F7FA"), (.5, "#E8EFF4"), (1, "#D4E2ED")]


def new_project(name):
    """projects/<name>, with the video's own files in it. Nothing is copied in: it stops and names what is missing"""
    p = os.path.join(where.PROJECTS, name); need = ["assets/wide.mp4", "assets/voice.wav", "build/words.cut.json", "build/lines.json", "build/face.json"]
    for d in ("assets", "build"): os.makedirs(os.path.join(p, d), exist_ok=True)
    miss = [f for f in need if not os.path.exists(os.path.join(p, f))]
    if miss: raise SystemExit(f"{name}: first make {', '.join(miss)} (STYLE.md, step 1)")
    return p


class Daylight(Stories, ArReel):
    Broken = BuildError
    def __init__(self, project, series="", head=None, music=None, quiet=(), rate=8, soft=-2.5, motion=None, **k):
        """series: the small line over every title. head: {"cx", "t", "b"} = middle, top of the hair and chin of the speaker, in px on the take scaled to 1920 px high.
        quiet: [(t0, t1), ...] windows where no sound starts. rate: sounds per 10 s at most. soft: dB added to every effect.
        motion: "full" (the normal movement : kit/MOTION.md) or "calm" (the quiet look before it, exactly as it was)"""
        if not os.path.isabs(project) and not os.path.isdir(project): project = where.project(project)
        super().__init__(project, music=music, **k)
        if not head: raise SystemExit("Daylight: head={'cx':..,'t':..,'b':..} is needed, measured on a frame scaled to 1920 px high")
        a, b = (int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", self.plate_src], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(",")[:2])
        self.PW, self.HD, self.series = round(H * a / b), head, series
        self.quiet, self.rate, self.soft, self._q = quiet, rate, soft, []
        self.segs, self.scenes, self.titles, self.vis, self.white, self._cap, self._now = [], [], [], [], [], None, False
        self.fx = MO.Fx(self, motion, 1, font=TITLE_F, weight=800, main=(AC, AC), ok=(AC, AC), on=NAVY, z=3); DL.movement(self.fx.full)      # K.fx: the big moments, and every move by hand
        self.add_css(f"""#wall,#wall svg,.sc,.sc>svg{{position:absolute;inset:0}} .sc{{z-index:1;visibility:hidden}}
.bm{{position:absolute;left:0;top:{MID - 384}px;width:{W}px;height:768px;transform-origin:540px 384px;transform:scale({BS})}} .bm>.bd{{left:-30px;width:1140px;transform-origin:570px 384px;--v:linear-gradient(transparent,#000 40px,#000 728px,transparent);-webkit-mask-image:linear-gradient(90deg,transparent,#000 44px,#000 1088px,transparent),var(--v);-webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent,#000 44px,#000 1088px,transparent),var(--v);mask-composite:intersect}} .bm.fr>.bd{{--v:linear-gradient(transparent,#000 40px)}} .bm.op>.bd{{-webkit-mask-image:none;mask-image:none}}
.bd{{position:absolute;left:0;top:0;width:{W}px;height:768px;transform-origin:540px 384px}} .bd>svg{{position:absolute;left:0;top:0;overflow:visible}} .bm>.bd>svg{{left:30px}}
.tt{{position:absolute;left:{LEFT}px;top:{TOP}px;z-index:1;visibility:hidden;white-space:nowrap;color:{NAVY}}} .tt .sr{{font:700 34px/42px "{UI_F}",Alexandria;color:{SO}}}
.tt .ln{{display:block;font-family:"{TITLE_F}",Alexandria;font-weight:800;letter-spacing:-.02em;transform-origin:0 100%}} .tg{{position:absolute;left:0;top:0;z-index:1;visibility:hidden;overflow:visible}}
#door{{position:absolute;left:0;top:0;z-index:2;--r:{DOOR["r"]}px}} #door>div{{position:absolute}} .d1{{inset:-44px -44px 0;border-radius:calc(var(--r) + 44px) calc(var(--r) + 44px) 0 0;background:linear-gradient(90deg,#C9D6E1,#FFFFFF 9%,#F0F4F8 55%,#FFFFFF 90%,#BDCCD9);box-shadow:0 14px 46px rgba(36,43,77,.38),inset 0 3px 0 #fff}}
.d2{{inset:-22px -22px 0;border-radius:calc(var(--r) + 22px) calc(var(--r) + 22px) 0 0;background:linear-gradient(180deg,#72D9FE,#2BB4E7 60%,#28AADF)}} .d3{{inset:-5px -5px 0;border-radius:calc(var(--r) + 5px) calc(var(--r) + 5px) 0 0;background:#fff}}
#win{{inset:0;border-radius:var(--r) var(--r) 0 0;overflow:hidden;background:{DL.SL}}} #cam{{position:absolute;left:0;top:0;width:{self.PW}px;height:{H}px;transform-origin:0 0}}
#caps .g{{position:absolute;left:0;width:{W}px;text-align:center;visibility:hidden;font-family:"{UI_F}",Alexandria;font-weight:800;line-height:1.3;color:{NAVY};white-space:nowrap}} #caps .n{{color:{WH}}} #caps .f b{{display:inline-block;padding:10px 34px 14px;border-radius:26px;background:#fff;box-shadow:0 10px 34px rgba(19,21,53,.34)}} #caps b{{font-weight:800}} #caps i{{font-style:normal}}""")

    def ft(self, sel, frm, to, at): super().ft(sel, frm, self.fx.ease(to), at)
    def tween(self, sel, frm, to, at): super().tween(sel, frm, self.fx.ease(to), at)

    # ---- layout: the speaker stands in the arched door; when they make a point it opens to the full screen
    def layout(self, segs):
        """[(t, "stage" | "face"), ...]"""
        self.segs = [(FR.r3(round(self.t(t) * 30) / 30), k) for t, k in segs]; h, D, PW = self.HD, dict(DOOR), self.PW
        side = min(h["cx"], PW - h["cx"]); w = min(D["w"], max(620, round(2 * side * 447 / (h["b"] - h["t"])))); D.update(x=(W - w) / 2, w=w, r=w / 2)      # a selfie: the head fills the take, so the door is narrower and the head never taller than 447 px
        s = max(330 / (h["b"] - h["t"]), D["w"] / 2 / h["cx"], D["w"] / 2 / (PW - h["cx"]), (H - D["hair"]) / (H - h["t"]))      # the head at its usual size, but the take always fills the door
        stage = ({"x": D["x"], "y": D["y"], "width": D["w"], "height": D["h"], "--r": f'{D["r"]}px'}, {"x": D["w"] / 2 - h["cx"] * s, "y": D["hair"] - D["y"] - h["t"] * s, "scale": s})
        cam = lambda z: {"x": min(0, max(W - PW * z, 540 - h["cx"] * z)), "y": min(0, max(H - H * z, 700 - (h["t"] + h["b"]) / 2 * z)), "scale": z}
        z0 = max(1.0, W / PW); face = ({"x": 0, "y": 0, "width": W, "height": H, "--r": "0px"}, cam(z0))
        for i, (t, k) in enumerate(self.segs):
            new, old = (stage, face) if k == "stage" else (face, stage); t1 = self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T
            if i == 0: self.st("#door", new[0], 0); self.st("#cam", new[1], 0)
            else:
                full = self.fx.full; d, a, e = (.44, t - .1, "whip") if full else (.46, t - .38, "power2.inOut")      # full: the door is there at once and brakes
                if self.segs[i - 1][1] == "face": old = (face[0], cam(z0 * (1.05 if full else 1.03)))
                self.tween("#door", old[0], {**new[0], "duration": d, "ease": e}, a); self.tween("#cam", old[1], {**new[1], "duration": d, "ease": e}, a)
                self.sfx("whoosh-soft", a + .05, "the door opens" if k == "face" else "the door closes", db=-2); self.vis.append(t)
            if k == "face" and self.fx.full: self.tween("#cam", cam(z0), {**cam(z0 * 1.05), "duration": max(.1, t1 - .1 - t - (.35 if i else 0)), "ease": "cruise"}, t + (.35 if i else 0))
            elif k == "face": self.tween("#cam", cam(z0), {**cam(z0 * 1.03), "duration": max(.1, t1 - t - .46), "ease": "sine.inOut"}, t + .09)

    def mode(self, t):
        return next((k for a, k in reversed(self.segs) if t >= a - .02), "stage")

    def plate_html(self, z=2):
        u = "wl"; g, m, q, r = 17, 840, 516, 280                              # the light: sun through a Moroccan arch, high on the right
        a = pa(f"M{m - g},{q - g}H560V370A{r},{r} 0 0 1 {m - g},90Z", DL.SUN) + pa(f"M{m + g},{q - g}H1120V370A{r},{r} 0 0 0 {m + g},90Z", DL.SUN) + pa(f"M{m - g},{q + g}H560V910H{m - g}Z", DL.SUN) + pa(f"M{m + g},{q + g}H1120V910H{m + g}Z", DL.SUN)
        wall = f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{DL._gr(u + "w", WALL, WALL_AT)}{DL._bl(u + "b", 5)}</defs>{rr(0, 0, W, H, 0, f"url(#{u}w)")}{zellige(u, W, H, NAVY, .06, 120, (.42, .12))}<g id="sun"><g transform="translate(150,0) skewX(-13)" filter="url(#{u}b)" opacity=".75">{a}</g></g></svg>'
        self.tween("#sun", {"x": -34}, {"x": 34, "duration": self.T, "ease": "none"}, 0)
        return (f'<div id="wall">{wall}</div><div id="door" style="z-index:{z}"><div class="d1"></div><div class="d2"></div><div class="d3"></div><div id="win"><div id="cam"><video id="plate" src="{self.held_plate()}" muted playsinline data-start="0" '
                f'data-duration="{self.T:.3f}" data-track-index="0" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video></div></div></div>')

    # ---- words
    def title(self, t0, t1, *lines, now=False, stay=False, small=None):
        """1 or 2 short lines (3 to 7 words in all), on the left. "[3 biens]" as the last line = the blue key tag, for a scene that has none of its own (sum, free); a picture brings its own tag, so its title is plain.
        now: complete on frame 0 (the hook). stay: no exit (the last page). small: another small line than the series"""
        t0, t1 = self.t(t0), self.t(t1); self.titles.append((t0, t1, [x.strip() for x in lines], now, stay, self.series if small is None else small)); self._now |= now and t0 < .05

    def _titles(self):
        """drawn at the end, when their final size is known"""
        ink = self._ink([(x, TITLE_F, 800) for *_, ls, _, _, _ in self.titles for x in ls if x[0] != "["] + [(s, UI_F, 700) for *_, s in self.titles if s])
        for n, (t0, t1, lines, now, stay, small) in enumerate(self.titles):
            i = f"tt{n}"
            tag = lines[-1][1:-1] if lines[-1][0] == "[" else None; plain = lines[:-1] if tag else lines; h, y = [], 0
            if small: h.append(f'<div class="sr">{FR.esc(small)}</div>'); y = 52
            top = {1: 84, 2: 68}[min(2, len(plain))] if not tag else 74
            for j, x in enumerate(plain):
                px = min(top, WIDE / ink[(x, TITLE_F, 800)] * 100 / .985); ar = AK.ARABIC(x); lh = round(px * (1.36 if ar else 1.05)); y += lh
                h.append(f'<span class="ln{" ar" if ar else ""}" id="{i}l{j}" style="font-size:{px:.0f}px;line-height:{lh}px">{FR.esc(x)}</span>')
            self.html.append(f'<div class="tt" id="{i}">{"".join(h)}</div>'); self._on(f"#{i}", t0, None if stay else t1); self.vis.append(t0)
            if self.fx.full: self.fx.lines([f"#{i}l{j}" for j in range(len(plain))], None, t0, t1, now, stay, y=56, away="left")      # they leave as the picture does: upwards they would cross the small line
            if not now:
                for j in range(len(plain) if not self.fx.full else 0): self.ft(f"#{i}l{j}", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0, "duration": .24, "ease": "power2.out"}, t0 + .14 * j)
                self.sfx("tick", t0 + .04, "title lands", db=-4)
            if tag:
                a = t0 + .08 * len(plain) + .12; DL.CLOCK = DL.Clock(t0, t1 - t0, [(40, 0), (96, max(.3, t1 - t0))] if now else [(0, a - t0), (30, a - t0 + 1.5), (96, max(a - t0 + 1.6, t1 - t0))]); s = Z("T"); size = 84
                while DL.tw(tag, size) > WIDE - 160: size -= 2
                hh = round(size * 1.14); s += s.ltag(LEFT + 16, TOP + y + 16 + hh / 2, hh, tag, size, 0 if now else 1); g = "".join(s.o)
                self._put(f"{i}t", s, f'<svg id="{i}t" class="tg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{s.defs(g)}</defs>{g}</svg>'); self._on(f"#{i}t", t0, None if stay else t1); self.vis.append(a)
                if not now: self.sfx("stamp", a + .26, "the key tag lands", db=-5)
            if not stay:
                for q in [f"#{i}"] + ([f"#{i}t"] if tag else []): self.tween(q, {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "power1.in"}, t1 - .14)

    def caps(self, max_words=4, max_chars=22, off=()):
        """one short line at a time: it waits in a pale tone and each word turns on when it is said; over the door on the stage, on a white card under the chin when the door is open (over the hair when the chin is too low for that: a selfie). off = [(t0, t1), ...] hides it where the drawing already shows the same words"""
        self._cap = (max_words, max_chars, [(self.t(a), self.t(b)) for a, b in off])

    def _groups(self, max_words, max_chars):
        """break at punctuation, at a cut and at a pause; never leave a small word (le, de, à ...) alone at the end of a line"""
        ws = []
        for w in self.words:                                                 # " ?" and "%" said as their own word stay with the word before
            if ws and not re.search(r"\w", w["raw"]): ws[-1] = {**ws[-1], "raw": ws[-1]["raw"] + "\u00a0" + w["raw"], "e": max(w["e"], ws[-1]["e"])}
            else: ws.append(dict(w))
        cuts, out, cur = [t for t, _ in self.segs], [], []
        for i, w in enumerate(ws):
            cur.append(w); n = ws[i + 1] if i + 1 < len(ws) else None
            if n is None or w["raw"][-1] in ".,;:?!…" or n["s"] - w["e"] > .5 or any(w["s"] < c <= n["s"] + .01 for c in cuts): out.append(cur); cur = []; continue
            line = lambda k: len(re.sub(r"[.,;:]+$", "", " ".join(x["raw"] for x in cur + ws[i + 1:i + 1 + k])))
            last = n["raw"][-1] in ".,;:?!…" and len(cur) <= max_words          # the last word of a phrase stays with it when it fits
            hangs = cur[-1]["raw"].lower() in GLUE or cur[-1]["raw"].isdigit()  # "à 3" waits for "heures"
            if len(cur) >= max_words and not ((last or hangs) and line(1) <= max_chars) or line(1) > max_chars:
                back = []
                while len(cur) > 1 and cur[-1]["raw"].lower() in GLUE: back.insert(0, cur.pop())
                out.append(cur); cur = back
        return out

    def _over(self, t):
        """the head is low in the take: one height for the whole time the door is open, just over the highest place the hair reaches there (build/face.json)"""
        i = max(j for j, (a, _) in enumerate(self.segs) if t >= a - .02); a = self.segs[i][0]; b = self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T
        tops = [x[1] for x in json.load(open(os.path.join(self.P, "build", "face.json")))["samples"] if x[1] is not None and a <= x[0] <= b]
        return max(TOP, min(900, round(min([min(q, 1.05 * q - 96) for q in tops] or [700]) - 130)))

    def _captions(self):
        mw, mc, off = self._cap; gs = self._groups(mw, mc); h = []
        for i, g in enumerate(gs):
            t0 = max(0, g[0]["s"] - .05); t1 = gs[i + 1][0]["s"] - .05 if i + 1 < len(gs) else self.T; t1 = min(t1, g[-1]["e"] + .45)
            if any(a - .05 <= t0 < b for a, b in off): continue
            k = self.mode(t0 + .06)
            for c, _ in self.segs[1:]:                                       # nothing over the door while it moves
                if self.fx.full:
                    a, b = c - .12, c + (.24 if self.mode(c) == "stage" else .1)
                    if a < t0 < b: t0 = b; k = self.mode(c)
                    elif t0 < a < t1 and k != self.mode(c): t1 = max(t0 + .1, a)
                    continue
                if c - .38 < t0 < c: t0 = c; k = self.mode(c)
                elif t0 < c - .34 < t1 and k != self.mode(c): t1 = max(t0 + .1, min(t1, c - .34))
            if t1 < t0 + .08: continue
            y, size = CAP[k]; y = self._over(t0) if k == "face" and self.HD["b"] > y - 20 else y; night = k == "stage" and any(a <= (t0 + t1) / 2 < b for a, b in self.white); txt = re.sub(r"[.,;:]+$", "", " ".join(w["raw"] for w in g)); words = " ".join(f'<i id="cp{i}w{j}">{FR.esc(re.sub(r"[.,;:]+$", "", w["raw"]) if j == len(g) - 1 else w["raw"])}</i>' for j, w in enumerate(g))
            h.append(f'<div class="g{" f" if k == "face" else " n" if night else ""}" id="cp{i}" style="top:{y}px;font-size:{size}px"{" dir=rtl" if AK.ARABIC(txt) else ""}><b>{words}</b></div>'); self._on(f"#cp{i}", t0, t1); self.tween(f"#cp{i}", {"opacity": 0}, {"opacity": 1, "duration": .12, "ease": "none"}, t0)
            for j, w in enumerate(g):                                        # each word turns on with the voice
                if w["s"] - .04 > t0 + .02: self.tween(f"#cp{i}w{j}", {"opacity": PALE}, {"opacity": 1, "duration": .12, "ease": "none"}, w["s"] - .04)
        self.html.append(f'<div id="caps" style="position:absolute;inset:0;z-index:50">{"".join(h)}</div>')

    # ---- scenes
    def pic(self, sid, t0, t1, name, times=(), words=None, start=0, sounds=True, stay=False, label=None, via=None):
        """one of the 54 pictures (INFO in pictures.py: what it is for, its moments; pictures.jpg: what it looks like).
        times: the spoken words (or seconds) of its moments, in order, None = leave that one where it falls. words: {"contrats": "clients"} your words in place of its own.
        start: begin at this % of the picture (the hook: something must be there on frame 0). stay: it holds to the end of the video"""
        if name not in PX.PICS: raise BuildError(f"no picture {name!r}. There are: {', '.join(PX.PICS)}")
        return self._draw(sid, t0, t1, PX.PICS[name], PX.INFO[name][1], times, words, start, sounds, stay, label or name, own_tag=True, via=via)

    def free(self, sid, t0, t1, draw, moments=(), times=(), start=0, sounds=True, stay=False, label="own drawing", tag=False, via=None):
        """your own drawing: a function that makes a Z (light.py), draws on its 1080 x 768 board and returns s.done("what it shows"); look at pictures.py for how. moments = [(% of its 5 s, "what", sound family), ...], tag: it has a key tag of its own"""
        return self._draw(sid, t0, t1, draw, moments, times, None, start, sounds, stay, label, own_tag=tag, via=via)

    def sum(self, sid, t0, t1, rows, ring=None, t_ring=None, homes=(), stay=False, label="the sum", via=None):
        """a calculation written by hand (1 to 3 rows), then a blue ring around the result. A row is (text, when), or its parts on their own words: [("500 MAD", 4.1), ("× 18 nuits", 5.2), ("= 9 000", 6.4)].
        ring: the result, the end of the last row. homes: times at which a home lands on the shelf over it (0 to 3)"""
        t0, t1 = self.t(t0), self.t(t1); rows = [[(a, self.t(b)) for a, b in ([r] if isinstance(r, tuple) else r)] for r in rows]; hm = [self.t(x) for x in homes]; n = len(rows); wd = lambda a: min(14, 1 + len(a) * .42)
        if ring:                                                             # the result is a part of its own, with a little air for the ring
            a, t = rows[-1][-1]
            if not a.endswith(ring): raise BuildError(f"{sid}: the last row must end with {ring!r}")
            if a != ring: rows[-1][-1:] = [(a[:-len(ring)].strip(), t), (ring, t + (wd(a[:-len(ring)]) * .05 if t > t0 + .05 else 0))]
        tr = self.t(t_ring) if t_ring is not None else rows[-1][-1][1] + .7; full = [" ".join(a for a, _ in r) for r in rows]
        pre = lambda r, k: " ".join(a for a, _ in r[:k]) + " " if k else ""; ink = self._ink([(x, "Caveat", 700) for x in full + [a for r in rows for a, _ in r] + [pre(r, k) for r in rows for k in range(1, len(r))]])
        pc = lambda t: (t - t0) / .05                                        # seconds to % of a picture that runs at its natural speed

        def draw():
            s = Z("sum"); s.day(0); s.open = True; F = s.f; top = 404 if hm else 200; hh = 40 + 98 * n
            if hm: s += s.fx("s2", rr(40, 364, 1000, 22, 11, F("w")))
            for i, t in enumerate(hm):
                x = {1: [540], 2: [370, 710], 3: [200, 540, 880]}[len(hm)][i]; a = pc(t); wn = lambda f: "".join(pa(archp(x + q, 188, 48, 64), f) for q in (-84, -24, 36)); home = s.cast(x, 370, 120, 9, .45) + f'<g transform="translate({x},366)">{s.fx("sh", house3(s, 1, "k", "a"))}</g>'
                s += s.land(home + wn("#2F395B") + s.g(s.fx("gy", wn(DL.LIT)), s.an([(0, "opacity:0"), (a + 4, "opacity:0"), (a + 4.6, "opacity:1"), (100, "opacity:1")])), a, 0, -900, 0, (x, 366), d=5) if a > 1 else home + s.fx("gy", wn(DL.LIT))
            s += s.fx("sh", f'<g transform="rotate(-.6 540 {top + hh / 2})">{rr(56, top, 968, hh, 18, F("w"))}</g>') + "".join(li(f"M90,{top + 20 + 98 * (i + 1)}H990", "#D8E2EC", 2.5) for i in range(n - 1))
            for i, r in enumerate(rows):
                gap = 34 if ring and i == n - 1 and len(r) > 1 else 0; size = min(98 if i == n - 1 else 88, (868 - gap) / ink[(full[i], "Caveat", 700)] * 100); y = top + 20 + 98 * i + 70
                for k, (a, t) in enumerate(r):
                    x = 96 + (ink[(pre(r, k), "Caveat", 700)] * size / 100 if k else 0) + (gap if k == len(r) - 1 else 0); g = tx(x, y, a, size, NAVY, HAND, 700); s += s.write(g, pc(t), wd(a)) if pc(t) > 1 else g
            if ring:
                w = ink[(ring, "Caveat", 700)] * size / 100; cx, cy, rx, ry = x + w / 2, y - size * .26, w / 2 + 40, 51
                s += s.draw(f"M{cx - rx * .96:.0f},{cy + 4:.0f}C{cx - rx:.0f},{cy - ry * 1.25:.0f} {cx + rx * .2:.0f},{cy - ry * 1.3:.0f} {cx + rx * .8:.0f},{cy - ry * .8:.0f}C{cx + rx * 1.2:.0f},{cy - ry * .4:.0f} {cx + rx * 1.1:.0f},{cy + ry * .9:.0f} {cx + rx * .2:.0f},{cy + ry:.0f}C{cx - rx * .6:.0f},{cy + ry * 1.1:.0f} {cx - rx * 1.12:.0f},{cy + ry * .7:.0f} {cx - rx * .98:.0f},{cy - ry * .2:.0f}C{cx - rx * .9:.0f},{cy - ry * .7:.0f} {cx - rx * .5:.0f},{cy - ry:.0f} {cx - rx * .2:.0f},{cy - ry * 1.02:.0f}", pc(tr), 8, AC, 9)
            return s.done("; ".join(full))
        self._draw(sid, t0, t1, draw, [], [], None, 0, False, stay, label, own_tag=False, natural=True, via=via); self.beats[-1]["keys"] = sorted({FR.r3(min(t1 - .15, r[-1][1] + .6)) for r in rows} | {FR.r3(t1 - .12)}) if hasattr(self, "beats") else None
        for t in hm: self.vis.append(t); self.sfx("pop", t, "a home lands") if t > t0 + .05 else None
        for r in rows:
            for k, (_, t) in enumerate(r): self.vis.append(t); self.sfx("marker", t, "written by hand", db=-3) if t > t0 + .05 and k == 0 else None
        if ring: self.vis.append(tr); self.sfx("marker", tr, "the ring", db=-1)

    def _knots(self, ms, length, start):
        """where the picture stands at each second: natural speed (1 % = 0.05 s) around its moments; the time that is left over goes between two moves, the time that is missing is taken from everything between them"""
        k = [(start, 0.0)]; pts = [(start, 0.0)] + ms
        for (p, x), (q, y) in zip(pts, pts[1:]):
            room, need = y - x, (q - p) * .05; lead = min(8, (q - p) * .55); rest = min(6, max(0, q - p - lead - .5)) if p > start else 0
            if room > 1.3 * need and q - p > 1:                              # up to 1.3 times slower than drawn, evenly; beyond that it waits
                if rest: k.append((p + rest, x + rest * .062))
                k.append((q - lead, y - lead * .062))
            k.append((q, y))
        p, x = pts[-1]
        if length - x > (96 - p) * .062: k.append((min(95, p + 10), x + (min(95, p + 10) - p) * .062))
        k.append((96, max(length, x + .05))); return k

    def _draw(self, sid, t0, t1, make, moments, times, words, start, sounds, stay, label, own_tag, natural=False, via=None):
        t0, t1 = self.t(t0), self.t(t1); L = t1 - t0; ms = [(p, self.t(t) - t0) for (p, *_), t in zip(moments, times) if t is not None]
        if len(times) > len(moments): raise BuildError(f"{sid}: {label} has {len(moments)} moments: " + ", ".join(f"{i + 1} {w}" for i, (_, w, _) in enumerate(moments)))
        if any(b[1] <= a[1] for a, b in zip(ms, ms[1:])) or any(not -.01 <= x <= L for _, x in ms): raise BuildError(f"{sid}: its times must rise and stay inside {t0:.2f}-{t1:.2f} s: {[round(t0 + x, 2) for _, x in ms]}")
        end = moments[-1][0] if moments else 0                               # the key tag must have landed well before the scene ends
        if moments and (not ms or ms[-1][0] < end):
            p, x = ms[-1] if ms else (start, 0); late = x + (end - p) * .05; lim = max(x + .25, L - max(.55, .28 * L))
            late = max(late, min(x + (end - p) * .065, .66 * L)); ms.append((end, min(late, lim)))      # what is left of the story takes its time: up to 1.3 times slower than drawn
        kn = [(0, 0), (L / .05, L)] if natural else self._knots(ms, L, start)
        DL.CLOCK = DL.Clock(t0, L, kn); DL.WORDS = words or {}; s = make(); DL.WORDS = {}; at = lambda p: t0 + DL.CLOCK.at(p)
        for w in (words or {}):
            if FR.esc(words[w]) not in s.art and words[w] not in s.art: self.notes.append(f"  {sid}: the word {w!r} is not in {label}")
        self._page(sid, s, t0, t1, stay, L, via=via)
        self.scenes.append((sid, t0, t1, s.kind, own_tag, label)); self.vis.append(t0); keys = [at(p) + .3 for p, *_ in moments] or [t0 + L * .5]; self.beat(sid, "scene", t0, t1, label, sorted({round(min(t1 - .15, x), 2) for x in keys[-3:]} | {round(t1 - .15, 2)}))
        for i, (p, what, fam) in enumerate(moments):
            if p < start: continue
            self.vis.append(at(p))
            if sounds: self.sfx(fam, at(p), what, db=-5 if fam == "stamp" else -2)

    def _floor(self, sid, y, wide=0):
        """the edge of the table or the ground, on the page; wide = that much further on both sides, for a view that moves"""
        a, e = WH, .3; return f'<g filter="url(#{sid}gs)" opacity="{e}">{rr(-20 - wide, y - 14, W + 40 + 2 * wide, 22, 0, "#6B7D99")}</g>' + rr(0 - wide, y, W + 2 * wide, H - y + wide, 0, f"url(#{sid}gf)") + rr(0 - wide, y, W + 2 * wide, 5, 0, a)

    def _page(self, sid, s, t0, t1, stay, L, push=True, via=None):
        """a drawing on its wall, with its floor, from t0 to t1. Full movement: the drawing comes in and goes out as via says (kit/MOTION.md), its wall and its floor only change under it"""
        full = self.fx.full; pg = (f'<div id="{sid}_pg" style="position:absolute;inset:0;transform-origin:540px {MID}px">', "</div>") if full else ("", ""); gd = f' id="{sid}_gd"' if full else ""
        bg = {"day": "", "sky": lambda u: DL._gr(u + "a", [(0, "#C5DAEB"), (.6, "#E8EFF4"), (1, "#F9FBFC")]) + rr(0, 0, W, H, 0, f"url(#{u}a)") + zellige(u, W, H, NAVY, .035, 120) + DL._gr(u + "b", [(0, DL.HALO, .95), (.5, DL.HALO, .4), (1, DL.HALO, 0)], 'cx=".5" cy=".5" r=".5"') + (f'<ellipse cx="800" cy="670" rx="440" ry="420" fill="url(#{u}b)"></ellipse>' + ci(800, 670, 84, DL.LIT) if s.sun else ""),
              "night": lambda u: DL._gr(u + "a", [(0, "#DCE8F2"), (.55, "#C6D7E6"), (1, "#A9C1D7")], 'cx=".5" cy=".42" r=".75"') + rr(0, 0, W, H, 0, f"url(#{u}a)") + zellige(u, W, H, "#5D78A0", .05, 120)}[s.kind]
        bg = bg(sid + "g") if bg else ""
        if s.floor:                                                          # the table or the ground runs down to the bottom of the frame, behind the door
            y = on_page(s.floor); b, c = "#F9FBFC", "#CBD8E4"
            bg += DL._gr(sid + "gf", [(0, b), (1, c)]) + DL._bl(sid + "gs", 10) + self._floor(sid, y)
        front = ""
        if s.front:                                                          # the drawing is cut at the bottom (a bust, a town): a table stands in front of it
            y = on_page(762); a, b, c, e = WH, "#F9FBFC", "#CBD8E4", .3
            front = f'<svg{gd.replace("_gd", "_fr")} width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DL._gr(sid + "ff", [(0, b), (1, c)])}{DL._bl(sid + "fs", 10)}<g filter="url(#{sid}fs)" opacity="{e}">{rr(-20, y - 12, W + 40, 22, 0, "#6B7D99")}</g>{rr(0, y, W, H - y, 0, f"url(#{sid}ff)")}{rr(0, y, W, 5, 0, a)}</svg>'
        if s.words == "w": self.white.append((t0, t1))
        self.__dict__.setdefault("_made", {})[sid] = (s, t0, t1)
        self._put(sid, s, f'<div id="{sid}" class="sc">' + (f'<svg{gd} width="{W}" height="{H}" viewBox="0 0 {W} {H}">{bg}</svg>' if bg else "") + f'{pg[0]}<div class="bm{" op" if s.open else " fr" if s.front else ""}"><div class="bd" id="{sid}b"><svg role="img" aria-label="{FR.esc(s.aria)}" width="{W}" height="768" viewBox="0 0 {W} 768"><defs>{s.defs_}</defs>{s.art}</svg></div></div>{pg[1]}{front}</div>')
        opens = any(k == "face" and abs(t - t1) < .1 for t, k in self.segs); shuts = any(k == "stage" and i and abs(t - t0) < .1 for i, (t, k) in enumerate(self.segs)); hold = stay or t1 > self.T - .05
        if full:
            self._on(f"#{sid}", max(0, t0 - (.1 if shuts else .05)) if t0 > .05 else t0, None if hold else t1 + (.36 if opens else .06)); self.fx.page(sid, f"#{sid}_pg", t0, t1, via, push, f"#{sid}", hold)
            for q in ([f"#{sid}_gd"] if bg else []) + ([f"#{sid}_fr"] if front else []):
                if t0 > .05 and not shuts: self.fx.raw(q, {"opacity": 0}, {"opacity": 1, "duration": .16, "ease": "cruise"}, t0 - .05)
            return
        self._on(f"#{sid}", t0 - (.32 if shuts else 0), None if hold else t1 + (.1 if opens else 0))
        if push: self.tween(f"#{sid}b", {"scale": 1}, {"scale": PUSH, "duration": max(.4, .78 * L), "ease": "sine.inOut"}, t0)
        if not shuts and t0 > .05: self.tween(f"#{sid}", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "power1.out"}, t0)      # a new picture fades in where it stands
        if not hold and not opens: self.tween(f"#{sid}b", {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "power1.in"}, t1 - .14)

    # ---- one page that stays, and a view that moves over it (kit/storyboard.py: every move is explained there)
    VIEW = dict(mid=(540, 384), room=(860, 600), frame=(1040, 690), sgn=1)
    def kit(self, t0, t1, uid="K"):
        """the drawing kit for the parts of a storyboard: s = M.kit(3.1, 12.2); s.fx("sh", rr(...)), house3(s), phone3(s, ...), M.tag(s, "5 400 MAD")"""
        t0, t1 = self.t(t0), self.t(t1); DL.CLOCK = DL.Clock(t0, t1 - t0, [(0, 0), (100, t1 - t0)]); s = Z(uid); s.day(0); return s

    def tag(self, s, text, h=118):
        """the sky-blue key tag as a part of a storyboard: (its drawing around 0,0, width, height). It lands last, on the answer; one per page"""
        size = round(h * .65); w = round(h * 1.1 + DL.tw(text, size) * .97); n = len(s.css); g = s.ltag(round(-w / 2 + h * .12), 0, h, text, size, 1); del s.css[n:]; s.tagged = True; return re.sub(r'^<g class="mv" style="[^"]*">', "<g>", g), round(w + h * .26), h

    def story(self, sid, t0, t1, s, parts, label="storyboard", over=(), sounds=True, stay=False, via=None):
        """one page that stays, on the wall, without a floor: s = the kit the parts were drawn with, parts = {"name": (its drawing around 0,0, width, height)} on the board of 1080 x 768.
        Returns the page: put, to, row, room, rise, hide, reveal, show, dim, gone, back, look, everything (storyboard.py)"""
        t0, t1 = self.t(t0), min(self.t(t1), self.T); B = Board(self, sid, t0, t1, parts, rise=(210, .42, .1) if self.fx.full else (80, .45, .14), low=768, over=over, sounds=sounds, seen=self.vis.append, **self.VIEW); s += f'<g id="{sid}cam">{B.svg()}</g>'; s.done(label); self._page(sid, s, t0, t1, stay, t1 - t0, push=False, via=via)
        self.scenes.append((sid, t0, t1, s.kind, getattr(s, "tagged", False), label)); self.vis.append(t0); self.beat(sid, "scene", t0, t1, label, [t0 + (t1 - t0) * q for q in (.15, .32, .5, .68, .84)] + [t1 - .2]); return self._board(B)

    def camera(self, sid, sounds=True):
        """the view over a picture that is already there: V = M.camera("p1"); V.look(13.2, (800, 330), 1.3); V.look(14.4). Its floor goes with it, the wall and the sky stay"""
        if sid not in self.__dict__.get("_made", {}): raise BuildError(f"camera({sid!r}): make the picture first, with pic()")
        s, t0, t1 = self._made[sid]; follow = []
        if sid in self.fx.pages: self.fx.pages[sid]["drift"] = False      # here the view moves
        if s.open: raise BuildError(f"{sid}: this picture runs on to the edges of the page (a street, a corridor, a sum): the view cannot move over it")
        i = next(n for n, h in enumerate(self.html) if f'id="{sid}b"' in h); h, n = re.subn(rf'(?s)(id="{sid}b"><svg[^>]*><defs>.*?</defs>)(.*)(</svg></div></div>)', rf'\1<g id="{sid}cam">\2</g>\3', self.html[i], count=1)
        if s.floor:
            y = on_page(s.floor); old = self._floor(sid, y)
            if n != 1 or h.count(old) != 1: raise BuildError(f"{sid}: the drawing was not found on its page")
            h = h.replace(old, f'<g id="{sid}floor">{self._floor(sid, y, 1200)}</g>'); x0, y0 = 540 - 540 * BS, on_page(0)
            follow = [(f"#{sid}floor", lambda v: {"x": round(x0 * (1 - v["scale"]) + BS * v["x"], 2), "y": round(y0 * (1 - v["scale"]) + BS * v["y"], 2), "scale": v["scale"]}, {"svgOrigin": "0 0"})]
        self.html[i] = h; return self._board(View(self, sid, t0, t1, seen=self.vis.append, follow=follow, sounds=sounds, **self.VIEW))

    def slab(self, sid): return f"#{sid}b"

    def _put(self, sid, s, html):
        """a drawing goes on the page under names of its own, so that the same picture can be used twice"""
        own = lambda x: re.sub(rf"(?<![\w-]){re.escape(s.u)}(?=_)", f"{sid}{s.u}", x)
        html = re.sub(r"animation-delay: -([\d.]+)s;? ?([^\"]*?animation: \S+ [\d.]+s linear )([\d.]+)s", lambda m: f"{m[2]}{float(m[3]) - float(m[1]):.3f}s", html)      # small loops that must not all be in step
        self.css.append(own("\n".join(s.css))); self.html.append(own(html))

    def _on(self, sel, t0, t1=None):
        self.st(sel, {"visibility": "hidden"}, 0) if t0 > .001 else None
        self.st(sel, {"visibility": "visible"}, t0 if t0 > .001 else 0)
        if t1 and t1 < self.T - .01: self.st(sel, {"visibility": "hidden"}, t1)

    # ---- sound: big ones first, then small ones where there is air (the same thinning as in Red Stage)
    BIG = ("impact", "error", "success", "notify", "whoosh-soft", "stamp", "shimmer", "tear", "camera", "rewind", "data")

    def sfx(self, family, at, why="", db=0.0, maxlen=None, gap=0.3):
        self._q.append((family, at, why, db, maxlen))

    def _place_sounds(self, air=.4):
        room, put, hush = max(1, round(self.rate / 2)), [], lambda t: any(a <= t < b for a, b in self.quiet)
        full = lambda t: any(sum(p <= x < p + 5 for x in put + [t]) > room for p in put + [t] if p <= t < p + 5)
        for big in (True, False):
            for f, t, why, db, ml in sorted((q for q in self._q if (q[0] in self.BIG) == big and not hush(q[1])), key=lambda q: q[1]):
                if full(t) or any(abs(t - p) < (.3 if big else air) for p in put): continue
                fam = self.fam[f]; ids = fam["ids"]; ok = [i for i in ids if not hush(t - self._sfx_man[i]["hit"])]
                if not ok: continue
                fam["ids"] = ok
                if ArReel.sfx(self, f, t, why, db=db + self.soft, maxlen=ml, gap=.05): put.append(t)
                fam["ids"] = ids

    # ---- fonts and page
    def _faces(self, base):
        d = os.path.join(HOME, "fonts", "plus-jakarta-sans-latin.woff2"); c = os.path.join(FR.FONTS, "caveat-latin.woff2"); al = [(os.path.join(AK.HERE, "fonts", f["file"]), f["range"]) for f in AK.FONTS["Alexandria"] if "arabic" in f["file"]][0]
        return "".join(f'@font-face{{font-family:"{n}";font-weight:{w};src:url({base(f)}) format("woff2");unicode-range:{r}}}\n' for n, w, f, r in ((UI_F, "200 800", d, FR.RANGES["latin"]), ("Caveat", "400 700", c, FR.RANGES["latin"]), ("Alexandria", "100 900", *al)))

    def font_css(self, families):
        d = os.path.join(self.P, "assets", "fonts"); os.makedirs(d, exist_ok=True)
        return f'@import url("{GOOGLE}");\n' + self._faces(lambda f: (shutil.copy(f, d), "assets/fonts/" + os.path.basename(f))[1])

    def _ink(self, items):
        """widths of texts at 100 px, measured in Chrome and kept in build/ink-daylight.json: {(text, font, weight): px}"""
        cf = os.path.join(self.P, "build", "ink-daylight.json"); have = json.load(open(cf)) if os.path.exists(cf) else {}; key = lambda i: "|".join(map(str, i)); todo = [i for i in dict.fromkeys(items) if key(i) not in have]
        if todo:
            sh = [f for f in sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/**/chrome-headless-shell"), recursive=True) + glob.glob(os.path.expanduser("~/.cache/puppeteer/**/chrome-headless-shell"), recursive=True)) if os.path.isfile(f)]
            page = os.path.join(self.P, "build", "ink-daylight.html")
            open(page, "w").write(f"""<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="{GOOGLE.replace("&", "&amp;")}"><style>{self._faces(lambda f: "file://" + f)}</style><pre id="o"></pre><script>(async()=>{{const I={json.dumps(todo, ensure_ascii=False)},c=document.createElement("canvas").getContext("2d"),r=[];
for(const [t,f,w] of I){{const n=`${{w}} 100px "${{f}}"`;await document.fonts.load(n,t);c.font=n+', Alexandria';r.push(document.fonts.check(n,t)?c.measureText(t).width:-1)}}document.getElementById("o").textContent="INK"+JSON.stringify(r)+"END"}})()</script>""")
            out = subprocess.run([sh[-1], "--headless", "--no-sandbox", "--allow-file-access-from-files", "--virtual-time-budget=9000", "--dump-dom", "file://" + page], capture_output=True, text=True, timeout=60).stdout if sh else ""
            m = re.search(r"INK(\[.*?\])END", out); got = json.loads(m[1]) if m else []
            if not got or min(got) <= 0: raise BuildError("Daylight: the texts could not be measured. The title font comes from Google Fonts: is there an internet connection?")
            have.update({key(i): v for i, v in zip(todo, got)}); json.dump(have, open(cf, "w"), ensure_ascii=False)
        return {i: have[key(i)] for i in items}

    def finish_style(self, still=3.0, short=2.5):
        """the style's own checks, then the page"""
        door = lambda what, t, r: any(i and k == what and abs(a - t) < r for i, (a, k) in enumerate(self.segs)); self.fx.finish(lambda t: door("face", t, .14), lambda t: door("stage", t, .3)); self.notes += self.fx.notes
        self._titles(); self._place_sounds()
        if self._cap: self._captions()
        ev = sorted({round(t, 2) for t in self.vis if t < self.TV}); face = sum((self.segs[i + 1][0] if i + 1 < len(self.segs) else self.T) - t for i, (t, k) in enumerate(self.segs) if k == "face"); say = self.notes.append
        gaps = sorted(((b - a, a, b) for a, b in zip([0] + ev, ev + [self.TV]) if self.mode((a + b) / 2) == "stage"), reverse=True)
        say(f"Daylight check: face full screen {100 * face / self.T:.0f} % (aim for 15-30 %) | {len(ev)} new elements, {10 * len(ev) / self.T:.1f} per 10 s | longest wait {gaps[0][0]:.2f} s at {gaps[0][1]:.1f}")
        for g, a, b in gaps:
            if g > still: say(f"  TOO STILL: nothing new from {a:.2f} to {b:.2f} s")
        long_ = self.story_notes(); stand = [(b - a, a, sid, label) for sid, a, b, *_, label in self.scenes if not isinstance(long_.get(sid), Board)]
        if stand:
            say(f"  a picture stands {sum(x[0] for x in stand) / len(stand):.1f} s on average (aim for 4 to 6 s: one idea, two or three spoken lines)")
            for d, a, sid, label in stand:
                if d < short: say(f"  TOO SHORT: {sid} ({label}) stands {d:.1f} s at {a:.1f}: give it more of the text, or leave it out")
        if not self._now: say("  EMPTY FIRST FRAME? The first title needs now=True, and the first scene something at 0 (pic(..., start=12), sum with a home at 0)")
        for sid, a, b, _, own, label in self.scenes:
            late = [t for t in ev if a < t < b - .1 and t > b - .6]
            if late and b < self.T - .05 and sid not in long_: say(f"  TOO LATE: {sid} ({label}) goes at {b:.2f} s, but its last part only starts at {late[-1]:.2f}: give the picture a second more")
            if own and any(x[-1][0] == "[" and t0 < b - .1 and t1 > a + .1 for t0, t1, x, *_ in self.titles): say(f"  TWO KEY TAGS: {label} brings its own, write its title without [ ]")
            if any(k == "face" and a < t < b - .1 for t, k in self.segs): say(f"  {sid} runs under the open door: end it at the cut")
        for (_, a, b, *_), (sid, c, *_) in zip(sorted(self.scenes, key=lambda x: x[1]), sorted(self.scenes, key=lambda x: x[1])[1:]):
            if c < b - .02: say(f"  {sid} starts before the scene in front of it ends")
        for t, k in self.segs:
            if k == "face": self.beat(f"face{t:.0f}", "face", t, min(self.T, t + 1.2), "face", [t + .04, t + .7])
        css = "#root *{box-sizing:border-box} .ar{direction:rtl;unicode-bidi:isolate;letter-spacing:0!important}\n" + "\n".join(self.css)
        page = "\n".join([self.plate_html()] + self.html + self._audio()); ids = re.findall(r'\bid="([^"]+)"', page); twice = {i for i in ids if ids.count(i) > 1}
        if twice: raise BuildError(f"two things share a name: {sorted(twice)[:6]}")
        self.write_page(css, page, [], lang="fr"); return self.finish("Daylight")
