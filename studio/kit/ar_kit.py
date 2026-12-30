"""The layer all studio styles stand on: Arabic text, sound families, fonts, the speaker's window. It extends the editor's own reel class (scripts/lib/facereel.py), which is untouched.

    import sys, os; sys.path.insert(0, os.environ["STUDIO"] + "/kit"); from ar_kit import *
    P = new_project("v1-clean-os"); R = ArReel(P, music={"id": "lo-fi-02", "db": -20.0, "duck": -8.0})   # plate = assets/wide.mp4 as shot
    R.window([(0, FULL, 1.0, (.53, .49), {}), (1.4, (320, 1200, 440, 500), .58, (.5, .5), {"r": 56, "d": .45})])   # full frame -> small window
    R.captions(R.groups(max_words=4), mode="pop", y=1400, zones=[(1.4, 5.3, {"y": 1085, "size": 64, "cls": "dark"})])  # word-timed RTL captions
    R.add_html('<div id="card" class="ar"> ... </div>'); R.add_css("#card{...}")
    R.ft("#card", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power3.out"}, R.t("كتهضر"))
    R.sound("pop-2", R.t("كتهضر")); R.beat("b1", "card", t0, t1, "label", keys=[...])
    R.full_screen("s1", a, b, "what")                           # register any window where the face is off screen
    R.build("style name", fonts=["Cairo", "Rubik"])

Rules for Arabic: put class "ar" on every Arabic text box (direction: rtl; no letter-spacing; joined letters).
NEVER split a word into letters, never use letter-spacing, uppercase or fake italics on Arabic. Animate whole words or lines, or
reveal a line with clip-path from the RIGHT: inset(0 0 0 100%) -> inset(0 0 0 0%). Wrap Latin tokens (AI, Claude, Skills) in <bdi>.
Inherited from facereel.Reel: t(ref) word refs ("كتهضر", "اللي#2", "^بنادم" = its end, "word+0.1"), ft / tween / st / js, sound, beat,
full_screen, insert, face_box, zones, guard.
"""
import base64, glob, hashlib, json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import where  # noqa: E402
SKILL = where.SKILL
sys.path.insert(0, os.path.join(SKILL, "scripts", "lib"))
import facereel as FR  # noqa: E402
from facereel import BuildError, r3, W, H, GSAP  # noqa: E402,F401
FONTS = json.load(open(os.path.join(HERE, "fonts", "fonts.json")))
FULL = (0, 0, W, H)
ARABIC = re.compile("[\u0600-\u06ff]").search
HEAD = {"cx": 572, "cy": 938, "l": 336, "t": 575, "r": 806, "b": 1300}      # where a head stands in an upright take: an example. Measure yours on a frame and pass head={...}


def bidi(s):
    return re.sub(r"([A-Za-z][A-Za-z0-9.\-]*)", r"<bdi>\1</bdi>", FR.esc(s))


class ArReel(FR.Reel):
    def __init__(self, project, plate="assets/wide.mp4", music=None, tail=0.6, sounds="families", **k):
        """sounds="families": every sound is picked from studio/sounds (see sfx); "classic": the single files as before"""
        super().__init__(project, plate=plate, music=music, tail=tail, **k)
        self.fam, self._used = {}, {}
        if sounds == "families":
            d = json.load(open(where.sounds()))
            self.fam = d["families"]; self._sfx_man = {**self._sfx_man, **d["sounds"]}
        self.RU = False
        self.lines = json.load(open(os.path.join(self.P, "build", "lines.json")))

    # ---- sound
    ALIAS = {"pop-1": "pop", "pop-2": "pop", "pop-3": "pop", "click-1": "click", "tick-1": "tick", "whoosh-1": "whoosh-fast", "whoosh-2": "whoosh-soft",
             "whoosh-3": "whoosh-fast", "whoosh-cine": "whoosh-big", "impact-1": "impact", "impact-2": "impact", "wood-hit": "stamp", "paper-flip": "paper",
             "marker-scribble": "marker", "pencil-write": "marker", "typing-1": "typing", "tech-keyboard-burst": "typing", "ding-1": "notify",
             "tech-notification-2": "notify", "tech-ui-confirm": "success", "tech-ui-error": "error", "shutter-1": "camera", "send-swoosh": "swipe"}

    def sfx(self, family, at, why="", db=0.0, maxlen=None, gap=0.3):
        """A sound of this family whose loudest moment lands ON the movement that starts at `at`; versions rotate, so no file repeats before all were used.
        riser: `at` is the reveal it leads into. Families and what each is for: sounds/README.md."""
        f = self.fam[family]
        ids = sorted(f["ids"], key=lambda i: (self._used.get(i, (0, 0)), hashlib.md5(f"{os.path.basename(self.P)}{i}".encode()).hexdigest()))
        i = ids[0]; m = self._sfx_man[i]
        land = 0.0 if family == "riser" or f["role"] == "impact" else 0.12 if f["role"] == "whoosh" else None   # a move is fastest ~0.12 s after it starts
        if family == "riser":
            maxlen = min(maxlen or 99, m["hit"] + 0.25)
        elif maxlen:
            maxlen = max(maxlen, m["hit"] + 0.15)          # never cut a version before its loudest moment
        start = at if land is None else max(0.0, at + land - m["hit"])
        if land is None and m["hit"] < 0.12:
            start = max(0.0, at - m["hit"] / 2)
        ev = super().sound(i, start, why, db=db + m["trim_db"], maxlen=maxlen, gap=gap, fade=0.12 if maxlen and maxlen < m["duration"] else None,
                           **({"foley_gap": 0.45} if f["role"] == "foley" else {}))
        if ev:
            self._used[i] = (self._used.get(i, (0, 0))[0] + 1, len(self.events)); ev["family"] = family
        return ev

    def sound(self, sid, at, why="", db=0.0, maxlen=None, gap=0.3, **k):
        fam = self.ALIAS.get(sid, sid if sid in self.fam else None)
        if self.fam and fam:
            return self.sfx(fam, at, why, db=db, maxlen=maxlen, gap=gap)
        return super().sound(sid, at, why, db=db, maxlen=maxlen, gap=gap, **k)

    def reveal(self, at, why="reveal", riser=True):
        """the big moment (once or twice a video): a quiet riser that ends on `at`, an impact on it, low weight underneath"""
        if riser:
            self.sfx("riser", at, why + ": riser", db=-6)
        self.sfx("impact", at, why, db=-3, gap=0); self.sfx("bass", at, why + ": weight", db=-9, gap=0)

    def title(self, at, why="title"):
        """a full-screen page or title lands: a big whoosh into an impact"""
        self.sfx("whoosh-big", at, why, gap=0); self.sfx("impact", at + .14, why, db=-3, gap=0)

    # ---- giant words behind the speaker (the "pop" look)
    BOX = (60, 236, 960, 460)                              # the word stands on the box's bottom edge, ~110 px below the top of the hair (framing 1.0)

    def measure(self, items):
        """[(text, family, weight), ...] -> ink boxes at 100 px: (left, right, up, down) from the text's middle and baseline, measured in Chrome (cached)"""
        cf = os.path.join(self.P, "build", "ink.json"); cache = json.load(open(cf)) if os.path.exists(cf) else {}
        key = lambda it: "|".join(map(str, it)); todo = [it for it in items if key(it) not in cache]
        if todo:
            sh = sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/**/chrome-headless-shell"), recursive=True) + glob.glob(os.path.expanduser("~/.cache/puppeteer/**/chrome-headless-shell"), recursive=True), key=os.path.isfile)
            if not sh or not os.path.isfile(sh[-1]):
                raise BuildError("measure: no chrome-headless-shell found (run a HyperFrames snapshot once)")
            face = "".join(f'@font-face{{font-family:"{fam}";font-weight:{f["weight"]};src:url(data:font/woff2;base64,{base64.b64encode(open(os.path.join(HERE, "fonts", f["file"]), "rb").read()).decode()}) format("woff2");unicode-range:{f["range"]};}}'
                           for fam in {i[1] for i in todo} for f in FONTS[fam])
            page = os.path.join(self.P, "build", "ink.html")
            open(page, "w").write(f"""<!DOCTYPE html><meta charset="utf-8"><style>{face}</style><pre id="o"></pre><script>(async()=>{{const I={json.dumps(todo, ensure_ascii=False)},c=document.createElement("canvas").getContext("2d"),r=[];
for(const [t,f,w] of I){{await document.fonts.load(`${{w}} 100px "${{f}}"`,t);c.font=`${{w}} 100px "${{f}}"`;c.textAlign="center";c.direction=/[\u0600-\u06ff]/.test(t)?"rtl":"ltr";const m=c.measureText(t);r.push([m.actualBoundingBoxLeft,m.actualBoundingBoxRight,m.actualBoundingBoxAscent,m.actualBoundingBoxDescent])}}
document.getElementById("o").textContent="INK"+JSON.stringify(r)+"END"}})()</script>""")
            out = subprocess.run([sh[-1], "--headless", "--no-sandbox", "--virtual-time-budget=8000", "--dump-dom", "file://" + page], capture_output=True, text=True, timeout=60).stdout
            m = re.search(r"INK(\[\[.*?\]\])END", out)
            if not m:
                raise BuildError("measure: Chrome gave no sizes")
            cache.update({key(it): b for it, b in zip(todo, json.loads(m[1]))}); json.dump(cache, open(cf, "w"), ensure_ascii=False)
        return [cache[key(it)] for it in items]

    def behind(self, words, color="#FFE11A", font="Lalezar", weight=400, model="birefnet-general-lite", floor=790):
        """[(text, t0, t1, {"box": (x, y, w, h), "color":, "font":, "weight":, "still": no entrance, "sound": family or None, "stretch": how much taller than normal it may get}), ...]
        Each word fills its box between the wall and the speaker and rises from behind them. Call it after window(); keep the framing still while a word is up.
        floor: words never show below this line (the pillow, a table, the shoulders), so they rise from behind it."""
        ink = self.measure([(w, o.get("font", font), o.get("weight", weight)) for w, _, _, o in words]); h, spans = [], []
        for i, ((w, t0, t1, o), (l, r, up, dn)) in enumerate(zip(words, ink)):
            x, y, bw, bh = o.get("box", self.BOX); k = min(bw / (l + r), bh / (up + dn)); sy = min(o.get("stretch", 1.45 if ARABIC(w) else 1.75), bh / ((up + dn) * k)); base = y + bh - dn * k * sy; cx = x + bw / 2 + (l - r) * k / 2
            h.append(f'<div id="bh{i}" style="position:absolute;inset:0;opacity:0"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;inset:0;overflow:visible"><text transform="translate({cx:.1f} {base:.1f}) scale(1 {sy:.3f})" text-anchor="middle" '
                     f'direction="{"rtl" if ARABIC(w) else "ltr"}" font-family="{o.get("font", font)}" font-weight="{o.get("weight", weight)}" font-size="{100 * k:.1f}" fill="{o.get("color", color)}">{w}</text></svg></div>')
            if o.get("still"):
                self.show(f"#bh{i}", t0)
            else:
                self.ft(f"#bh{i}", {"opacity": 0}, {"opacity": 1, "duration": .05}, t0); self.tween(f"#bh{i}", {"y": 260, "scaleY": 1.25}, {"y": 0, "scaleY": 1, "duration": .34, "ease": "back.out(1.5)"}, t0)
            self.tween(f"#bh{i}", {"opacity": 1}, {"opacity": 0, "duration": .12, "ease": "power2.in"}, t1 - .12)
            if o.get("sound", "impact"):
                self.sfx(o.get("sound", "impact"), t0 + .08, f"behind word {w}", gap=.2)
            spans.append([round(t0, 2), round(t1, 2)])
        self._floor = floor                                  # below it the picture is always the untouched plate (the renderer shows alpha video ~2 levels darker)
        spans.sort(); m = [spans[0][:]]
        for a, b in spans[1:]:
            if a - m[-1][1] < .6: m[-1][1] = max(m[-1][1], b)
            else: m.append([a, b])
        self._behind = f'<div id="behind" style="position:absolute;inset:0;clip-path:inset(0 0 {H - floor}px 0)">{"".join(h)}</div>'; self._cutout([f"{a}-{b}" for a, b in m], model)

    def _cutout(self, ranges, model):
        if os.environ.get("AR_DRAFT"):                       # layout check only: the words sit in front of the speaker
            self._draft = True; self.notes.append("DRAFT without the cut-out: don't render this"); return
        """assets/cut.webm: the speaker without the wall, only for the seconds a word is behind them (kept until the plate, the times or the model change)"""
        if os.path.exists(os.path.join(self.P, "assets", "cut.ready")):          # a trial opening: tools/trials/trials.py cut it out of the approved reel's file
            try: have = json.load(open(os.path.join(self.P, "assets", "cut.ready")))
            except ValueError: have = None                                       # a short opening made before full versions: all of it is there
            for x in ranges if have is not None else ():
                a, b = map(float, x.split("-")); b = min(b, self.TV)
                if not any(p - .2 <= a and b <= q + .2 for p, q in have):
                    raise BuildError(f"no cut-out of the speaker for {a:.2f}-{b:.2f} s (ready: {have}). Show the full-screen face on the same words as the approved reel, or delete assets/cut.ready to make a new cut-out (slow)")
            self.notes.append("cut-out ready: from the approved reel"); return
        py = os.path.join(os.environ.get("MATTE_VENV", ""), "bin", "python"); dst = os.path.join(self.P, "assets", "cut.webm")
        if not os.path.exists(py):
            raise BuildError("the cut-out tool is missing: bash studio/setup.sh --cutout")
        r = subprocess.run([py, os.path.join(SKILL, "scripts", "matte.py"), os.path.realpath(self.plate_src), "-o", dst, "--model", model, "--pad", "0.1", "--ranges", ",".join(ranges)], stderr=subprocess.PIPE, text=True)
        if r.returncode:
            raise BuildError("cut-out failed: " + r.stderr[-600:])
        # the skill's file has no colour labels with this ffmpeg, so Chrome shows it ~5 levels brighter than the plate: write a labelled copy
        out = os.path.join(self.P, "assets", "cut_out.webm")
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(dst):
            tag = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", dst, "-vf", tag, "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "12", "-b:v", "0", "-deadline", "good", "-cpu-used", "5",
                            "-row-mt", "1", "-tile-columns", "2", "-threads", "6", "-auto-alt-ref", "0", "-g", "60", "-metadata:s:v:0", "alpha_mode=1", out + ".part.webm"], check=True)
            os.replace(out + ".part.webm", out)
            got = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_transfer,color_primaries", "-of", "csv=p=0", out], capture_output=True, text=True).stdout
            if got.count("bt709") != 2:
                raise BuildError("cut-out: the colour labels are still missing: " + got)
        self.notes.append("cut-out ready: " + ", ".join(ranges))

    # ---- picture
    def window(self, states, ease="power3.inOut"):
        """[(t, box (x, y, w, h), scale, (fx, fy), {"r": radius, "d": seconds, "ease": ..}), ...]: where the plate sits on the page. The head's centre
        lands at (fx, fy) of the box, clamped so the picture always fills the box. d = 0: a hard change. Use box FULL for the whole frame."""
        self.wins, prev = [], None
        for i, (t, box, s, (fx, fy), o) in enumerate(states):
            t = r3(round(self.t(t) * 30) / 30)
            x, y, w, h = box
            tx = min(0, max(w - W * s, fx * w - HEAD["cx"] * s))
            ty = min(0, max(h - H * s, fy * h - HEAD["cy"] * s))
            win = {"x": x, "y": y, "width": w, "height": h, "borderRadius": o.get("r", 0)}
            cam = {"x": r3(tx), "y": r3(ty), "scale": s}
            d = o.get("d", 0) if prev else 0
            if d:
                e = {"duration": d, "ease": o.get("ease", ease)}
                self.tween("#win", prev[0], {**win, **e}, t)
                self.tween("#cam", prev[1], {**cam, **e}, t)
            else:
                self.st("#win", win, t)
                self.st("#cam", cam, t)
            prev = (win, cam)
            self.wins.append((t, d, win, cam))

    def head_box(self, t):
        """[l, t, r, b] of the head on screen in the state that holds at t"""
        _, _, w, c = [x for x in self.wins if x[0] + x[1] <= t + 1e-6][-1]
        f = lambda px, py: (w["x"] + c["x"] + px * c["scale"], w["y"] + c["y"] + py * c["scale"])
        return [round(v) for v in (*f(HEAD["l"], HEAD["t"]), *f(HEAD["r"], HEAD["b"]))]

    def plate_html(self, z=2):
        return (f'<div id="win" style="position:absolute;left:0;top:0;overflow:hidden;z-index:{z}"><div id="cam" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:0 0">'
                f'<video id="plate" src="{self.held_plate()}" muted playsinline data-start="0" data-duration="{self.T:.3f}" data-track-index="0" '
                f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>' + (getattr(self, "_behind", "") and self._behind + ("" if getattr(self, "_draft", False) else
                f'<div id="cutwrap" style="position:absolute;inset:0;-webkit-mask-image:linear-gradient(to bottom,#000 {self._floor}px,transparent {self._floor + 90}px);mask-image:linear-gradient(to bottom,#000 {self._floor}px,transparent {self._floor + 90}px)">'
                f'<video id="cutout" src="assets/cut_out.webm" muted playsinline data-start="0" data-duration="{self.TV:.6f}" data-track-index="1" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video></div>')) + '</div></div>')

    # ---- small helpers
    def show(self, sel, t0, t1=None):
        self.st(sel, {"opacity": 0}, 0) if t0 > 0.001 else None
        self.st(sel, {"opacity": 1}, max(t0, 0.001) if t0 > 0.001 else 0)
        if t1:
            self.st(sel, {"opacity": 0}, t1)

    def wipe(self, sel, at, d=0.3, ease="power2.out"):
        """a right-to-left reveal (Arabic reading direction)"""
        self.ft(sel, {"clipPath": "inset(-20% 0% -20% 100%)"}, {"clipPath": "inset(-20% 0% -20% 0%)", "duration": d, "ease": ease}, at)

    def pop(self, sel, at, d=0.32, frm=None, ease="back.out(1.6)"):
        f = {"opacity": 0, "scale": 0.7, "y": 24, **(frm or {})}
        self.ft(sel, f, {**{k: (1 if k in ("opacity", "scale") else 0) for k in f}, "duration": d, "ease": ease}, at)

    def out(self, sel, at, d=0.2, to=None):
        """leave: explicit start values so any seek order renders the same"""
        to = to or {"opacity": 0, "y": -40}
        self.tween(sel, {k: (1 if k in ("opacity", "scale") else 0) for k in to}, {**to, "duration": d, "ease": "power2.in"}, at)

    # ---- words
    def groups(self, max_words=4, max_chars=22, a=None, b=None, breaks=()):
        """caption groups of spoken words: they break at punctuation, at line ends, at max_words / max_chars, and never strand لـ / فـ / ما"""
        glue = {"لـ", "فـ", "ما", "أن", "هو", "هي", "من", "كل", "غا", "اللي", "ديال"}
        out, cur = [], []
        ends = [l["b"] for l in self.lines]
        ws = [w for w in self.words if (a is None or w["s"] >= a - 0.01) and (b is None or w["s"] < b)]
        for i, w in enumerate(ws):
            cur.append(w)
            n = ws[i + 1] if i + 1 < len(ws) else None
            brk = n is None or w["raw"][-1] in ".,،:؟!" or any(w["s"] < e <= n["s"] + 0.01 for e in [*ends, *breaks])
            full = len(cur) >= max_words or (n and len(" ".join(x["raw"] for x in cur + [n])) > max_chars)
            if brk or (full and w["raw"] not in glue):
                out.append(cur)
                cur = []
        return out

    def captions(self, groups, id="cap", mode="pop", zones=(), y=1400, size=84, cls="", keep_punct=False, hold=0.35, css="", key=(), lead=0.04):
        """One block per group, centred, right to left, on screen from its first word to the next group (or `hold` s after its end).
        zones = [(t0, t1, {"y":, "size":, "cls":, "off": True, "from": not before this time}), ...] change the place / size / extra class, or hide captions, for a stretch.
        mode: "pop" (each word lands on its onset), "blur" (each word resolves from blur), "karaoke" (all shown, the spoken word takes --on),
        "sweep" (the spoken word gets a --on background), "line" (the block at once). key = words in the --key colour.
        Markup: div.g > span.b (style it as a pill or slab) > span.w words. CSS variables: --ink, --on, --key."""
        self.css.append(f"#{id} .g{{position:absolute;left:70px;right:70px;text-align:center;direction:{'rtl' if getattr(self, 'ar', True) else 'ltr'};line-height:1.35;opacity:0;color:var(--ink,#fff)}} "
                        f"#{id} .b{{display:inline-block}} #{id} .w{{display:inline-block;white-space:pre}} #{id} .k{{color:var(--key,var(--ink,#fff))}} {css}")
        h, info = [], []
        kn = {FR.norm(x) for x in key}
        for gi, g in enumerate(groups):
            z0, z1, z = next(((a, b, c) for a, b, c in zones if a - 0.02 <= g[0]["s"] < b), (0, 1e9, {}))
            if z.get("off"):
                continue
            t0 = max(0.0, g[0]["s"] - 0.05, z0, z.get("from", 0))
            t1 = groups[gi + 1][0]["s"] - 0.05 if gi + 1 < len(groups) else self.T
            t1 = r3(min(t1, max(g[-1]["e"] + hold, t0 + 0.5), z1))
            spans = " ".join(f'<span class="w{" k" if w["n"] in kn else ""}" id="{id}{gi}_{i}">{bidi(w["raw"] if keep_punct else w["raw"].rstrip(".,،:!"))}</span>'
                             for i, w in enumerate(g))
            h.append(f'<div class="g {z.get("cls", cls)}" id="{id}{gi}" style="top:{z.get("y", y)}px;font-size:{z.get("size", size)}px"><span class="b">{spans}</span></div>')
            self.st(f"#{id}{gi}", {"opacity": 1}, t0)
            self.st(f"#{id}{gi}", {"opacity": 0}, t1)
            for i, w in enumerate(g):
                s, sel = max(t0, w["s"] - lead), f"#{id}{gi}_{i}"
                e = r3(g[i + 1]["s"] - lead if i + 1 < len(g) else t1)
                if mode == "pop":
                    self.ft(sel, {"opacity": 0, "y": 18, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.14, "ease": "power3.out"}, s)
                elif mode == "blur":
                    self.ft(sel, {"opacity": 0, "y": 14, "filter": "blur(14px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)", "duration": 0.24, "ease": "power2.out"}, s)
                elif mode == "karaoke":
                    self.st(sel, {"color": "var(--on,#ffd400)"}, s)
                    self.st(sel, {"color": "var(--key,#fff)" if w["n"] in kn else "var(--ink,#fff)"}, e)
                elif mode == "sweep":
                    self.ft(sel, {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.12, "ease": "none"}, s)
                    self.st(sel, {"backgroundSize": "0% 100%"}, e)
            info.append({"id": f"{id}{gi}", "t0": r3(t0), "t1": t1, "text": " ".join(w["raw"] for w in g)})
        self.html.append(f'<div id="{id}" style="position:absolute;inset:0;z-index:50;pointer-events:none">{"".join(h)}</div>')
        return info

    def add_html(self, s):
        self.html.append(s)

    def add_css(self, s):
        self.css.append(s)

    # ---- page
    def font_css(self, families):
        d = os.path.join(self.P, "assets", "fonts")
        os.makedirs(d, exist_ok=True)
        out = []
        for fam in families:
            if fam not in FONTS:
                raise BuildError(f"font {fam!r} is not in kit/fonts ({', '.join(FONTS)})")
            for f in FONTS[fam]:
                shutil.copy(os.path.join(HERE, "fonts", f["file"]), d)
                out.append(f'@font-face{{font-family:"{fam}";font-weight:{f["weight"]};src:url(assets/fonts/{f["file"]}) format("woff2");unicode-range:{f["range"]};}}')
        return "\n".join(out)

    def build(self, recipe, fonts, plate=True):
        css = "#root *{box-sizing:border-box} .ar{direction:rtl;unicode-bidi:isolate;letter-spacing:0} .ltr{direction:ltr;unicode-bidi:isolate}\n" + "\n".join(self.css)
        self.write_page(css, "\n".join(([self.plate_html()] if plate else []) + self.html + self._audio()), fonts, lang="ar")
        return self.finish(recipe)


def new_project(name):
    """projects/<name> in your private folder. Nothing is copied in: it stops and names what is missing (studio/README.md, "A new video")"""
    p = os.path.join(where.PROJECTS, name); need = ["assets/wide.mp4", "assets/voice.wav", "build/words.cut.json", "build/lines.json", "build/face.json"]
    for d in ("assets", "build"): os.makedirs(os.path.join(p, d), exist_ok=True)
    miss = [f for f in need if not os.path.exists(os.path.join(p, f))]
    if miss: raise SystemExit(f"{name}: first make {', '.join(miss)} (studio/README.md, A new video)")
    return p
