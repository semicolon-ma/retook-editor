"""Full podcast -> upright clips, ready for the style Red Stage Podcast. Rules and the choosing guide: STYLE.md next to this file.

    studio/run 'python3 $STUDIO/styles/red-stage-podcast/podcast.py scan  <episode.mp4> --name ep12 --lang ar [--cam closeA.mp4 --cam closeB.mp4]'
    studio/run 'python3 $STUDIO/styles/red-stage-podcast/podcast.py list  ep12'          # questions followed by an answer, as candidates -> projects/ep12/clips.md
    studio/run 'python3 $STUDIO/styles/red-stage-podcast/podcast.py fix   ep12'          # after writing the right words in projects/ep12/fix.json
    #  read projects/ep12/transcript.md, write projects/ep12/clips.json, name the people in projects/ep12/people.json
    studio/run 'python3 $STUDIO/styles/red-stage-podcast/podcast.py cut   ep12 [clip ...]'   # -> projects/ep12-<clip>/ : one project folder per clip

scan   words (Arabic: Cohere + forced alignment; other languages: whisper), who is on screen (face identity), camera cuts, and who speaks
       (moving lips first; the voices learned from those moments decide when the speaker is off screen). Nothing leaves your computer.
cut    removes long pauses, follows the person who speaks (nose centred, face in the upper half, never past the edge of the picture), changes the size
       at each jump cut, sets the voice to -16 LUFS, and writes everything the builder needs.
--cam  extra camera files of the same recording. They are lined up by their sound, so each one needs its own sound track.

clips.json: {"clips": [{"id": "first-clip", "title": "...", "why": "...", "spans": [[62.4, 101.2]], "drop": [[70.1, 72.0]], "wide": [[88, 90]], "react": [[95, 96.2]]}]}
            all times are episode seconds. spans: what to keep, in order. drop: words to leave out. wide: show both people. react: show the listener
people.json: {"p1": {"name": "...", "role": "...", "part": "host"}, "p2": {"name": "...", "role": "...", "part": "guest"}}
"""
import argparse, glob, json, math, os, re, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.path.join(os.environ.get("STUDIO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."), "kit"))
import where
G, PROJ, SK = where.HOME, where.PROJECTS, where.SKILL
MODELS = os.path.join(SK, "library", "models"); W, H, FPS, HOP = 1080, 1920, 30, .1          # HOP: the picture is looked at 10 times a second
X264 = open(os.path.join(SK, "scripts", "X264_THREADS")).read().strip()
ASK = re.compile(r"[?؟]|(?:^|\s)(شنو|شنا|كيفاش|كيف|علاش|لماذا|واش|فين|شكون|شحال|فوقاش|what|why|how|when|who|where|which|could|can|do you|is there)(?=\s|$)", re.I)


def sh(cmd, **k): return subprocess.run(cmd, check=True, capture_output=True, **k)
def J(p, d=None): return json.load(open(p)) if os.path.exists(p) else d
def dump(o, p): json.dump(o, open(p, "w"), ensure_ascii=False, indent=1)
def clock(t): return f"{int(t // 60)}:{t % 60:04.1f}"


def info(f):
    s = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,color_transfer,color_space:stream_side_data=rotation:format=duration", "-of", "json", f], text=True).stdout)
    v = s["streams"][0]; w, h = v["width"], v["height"]; rot = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
    return {"w": h if rot in (90, 270) else w, "h": w if rot in (90, 270) else h, "dur": float(s["format"]["duration"]), "trc": v.get("color_transfer", ""), "mat": v.get("color_space", "")}


def pcm(f, sr=16000):
    return np.frombuffer(sh(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]).stdout, np.float32).copy()


def to_rgb(meta, work):
    """the filter that turns the file into full-range BGR with its own colours (HDR phones: tone-mapped as in prep.sh)"""
    if meta["trc"] in ("arib-std-b67", "smpte2084"):
        return sh([sys.executable, os.path.join(SK, "scripts", "grade_lib.py"), "sdr-vf", meta["file"], os.path.join(work, "sdr.cube")], text=True).stdout.strip() + ",scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24"
    m = "bt601" if meta["mat"] in ("smpte170m", "bt470bg") else "bt709"
    return f"scale=in_color_matrix={m}:out_range=pc,format=bgr24"


# ---------------------------------------------------------------- words
def quiet(x, sr=16000, below=24, least=.16):
    n = sr // 50; r = 20 * np.log10(np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, 1)) + 1e-6); lv = np.array([np.percentile(r[max(0, i - 1500):i + 1500], 95) for i in range(0, len(r), 250)])
    q = r < np.repeat(lv, 250)[:len(r)] - below; e = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
    return [(round(a * .02, 2), round(b * .02, 2)) for a, b in zip(e[::2], e[1::2]) if (b - a) * .02 >= least]


def chunks(gaps, T, lo=9, hi=22):
    """pieces of 9 to 22 s, always cut in the middle of the longest pause in reach"""
    out, a = [], 0.0
    while T - a > .4:
        if T - a <= hi: out.append((a, T)); break
        c = [(q - p, (p + q) / 2) for p, q in gaps if a + lo < (p + q) / 2 < a + hi]; b = max(c)[1] if c else a + hi - 2; out.append((a, b)); a = b
    return out


def aligner(x, gaps, lang="ar"):
    """-> align(a, b, text): when each word of the text is said between a and b (whisper's attention), and how well the text fits the voice (0 to 1)"""
    import mlx.core as mx
    from mlx_whisper.load_models import load_model
    from mlx_whisper.audio import log_mel_spectrogram, pad_or_trim, N_FRAMES
    from mlx_whisper.tokenizer import get_tokenizer
    from mlx_whisper.timing import find_alignment
    d = next(p for p in (os.path.join(G, "models", "whisper-turbo-mlx"), os.path.expanduser("~/.cache/mlxw-turbo")) if os.path.exists(p)); wm = load_model(d, mx.float16)
    tk = get_tokenizer(True, num_languages=wm.num_languages, language=lang, task="transcribe")
    def align(a, b, t):
        toks = [w for w in re.sub(r"\s+([،,.؟?!:;؛])", r"\1", t).split() if re.search(r"\w", w)]
        if not toks: return [], 0.0
        seg = x[int(max(0, a) * 16000):int(b * 16000)]; mel = pad_or_trim(log_mel_spectrogram(seg, n_mels=wm.dims.n_mels, padding=480000), N_FRAMES, axis=-2).astype(mx.float16); a = max(0, a)
        al = find_alignment(wm, tk, tk.encode(" " + " ".join(toks)), mel, len(seg) // 160); pos = [(float(w.start), float(w.end)) for w in al for _ in re.sub(r"\s", "", w.word)]; i, out = 0, []       # the aligner cuts words its own way: join by characters
        for w in toks:
            k = len(w); p = pos[min(i, len(pos) - 1)][0]; q = pos[min(i + k, len(pos)) - 1][1]; i += k; out.append({"w": w, "s": round(a + p, 2), "e": round(a + max(q, p + .06), 2)})
        n = re.findall(r"\w+", t); top = max([n.count(w) for w in set(n) if len(w) > 2] or [0]); rate = len(re.sub(r"\s", "", t)) / talk(gaps, a, b)
        fit = float(np.mean([w.probability for w in al if re.search(r"\w", w.word)] or [0])); return out, fit * min(1, rate / 8) * min(1, 24 / max(rate, 1)) * (.3 if top >= 4 and top > .16 * len(n) else 1)
    return align


def talk(gaps, a, b): return max(.3, (b - a) - sum(max(0, min(b, q) - max(a, p)) for p, q in gaps))


def one_at_a_time():
    """two scans at once fill the memory and both crawl"""
    import fcntl
    f = open(os.path.join(G, "cache", "podcast-scan.lock"), "w"); fcntl.flock(f, fcntl.LOCK_EX); return f


def words_ar(x, gaps):
    """Cohere writes the Arabic, whisper's attention says when each word was said"""
    import transcribe_cpp as tc
    g = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--handy-computer--cohere-transcribe-arabic-07-2026-gguf/snapshots/*/*.gguf"))
    if not g: sys.exit("the Arabic speech model is not on this Mac. Ask the user, then get it (2.4 GB): bash studio/setup.sh --arabic   Or run scan with --whisper: weaker in Arabic")
    T = len(x) / 16000; align = aligner(x, gaps)
    with tc.Model(g[0]) as m, m.session() as s:
        def tx(a, b): return align(a, b, s.run(x[int(max(0, a) * 16000):int(min(T, b) * 16000)], language="ar").text.strip())
        L = chunks(gaps, T); R = [tx(a, b) for a, b in L]; ref = float(np.median([r[1] for r in R])); out = []
        for (a, b), r in zip(L, R):
            if r[1] < .82 * ref and b - a > 2:                             # a weak piece: the model is touchy about where a piece starts, so try other cuts and keep the text that fits the voice best
                c = sorted(((q - p, (p + q) / 2) for p, q in gaps if a + 1.2 < (p + q) / 2 < b - 1.2), reverse=True)[:3]; alt = []
                for _, z in c: u, v = tx(a, z), tx(z, b); k = talk(gaps, a, z) / talk(gaps, a, b); alt.append((u[0] + v[0], u[1] * k + v[1] * (1 - k)))
                for da, db in ((-.25, .1), (.12, 0), (0, .3)):
                    if a + da >= 0: q = tx(a + da, b + db); alt.append((q[0], q[1]))
                q = max(alt, key=lambda z: z[1], default=r); r = q if q[1] > r[1] * 1.05 else r
                if r[1] < .6 * ref: print(f"  CHECK THE WORDS from {clock(a)} to {clock(b)} (weak fit {r[1]:.2f}, usual {ref:.2f})", flush=True)
            out += [w for w in r[0] if not out or w["s"] >= out[-1]["s"]]
    return out


def words_any(f, work, lang):
    r = os.path.join(work, "whisper.json"); sh([sys.executable, os.path.join(SK, "scripts", "transcribe.py"), f, "--out", r, "--backend", "mlx", "--mlx-model", os.path.join(G, "models", "whisper-turbo-mlx")] + (["--lang", lang] if lang else []))
    d = J(r); ws = [w for s in d.get("segments", []) for w in s.get("words", [])] if isinstance(d, dict) else d
    return [{"w": str(w.get("word", w.get("w"))).strip(), "s": round(w.get("start", w.get("s")), 2), "e": round(w.get("end", w.get("e")), 2)} for w in ws]


def sounds(gaps, T, least=.1):
    """the stretches with sound: everything between the pauses"""
    z = [(0, 0)] + [tuple(g) for g in gaps] + [(T, T)]; return [(a[1], b[0]) for a, b in zip(z, z[1:]) if b[0] - a[1] >= least]


def on_sound(ws, gaps, was=None, far=.7, lo=0, hi=1e9):
    """whisper often puts a word after a pause 0.2 to 0.4 s late: a word starts and ends where its sound does. was: the times before tidy(). lo, hi: where the neighbours' words end and start"""
    if not ws: return ws
    mid = lambda w: (w["s"] + w["e"]) / 2
    for a, b in sounds(gaps, max(w["e"] for w in ws) + 1):
        i = [k for k, w in enumerate(ws) if a - .06 <= mid(w) <= b + .06]
        if not i:                                                             # sound without a word: the word before it was pushed out of it
            k = max((k for k, w in enumerate(ws) if w["s"] < a), default=None)
            if was and k and was[k][1] > a + .1 and ws[k]["s"] - ws[k - 1]["e"] < .1: ws[k]["s"], ws[k]["e"] = round(a, 2), round(b, 2)
            continue
        p, q = ws[i[0]], ws[i[-1]]
        if 0 < p["s"] - a < far and a >= lo - .06 and (i[0] == 0 or ws[i[0] - 1]["e"] <= a + .06): p["s"] = round(a, 2)
        if 0 < b - q["e"] < far and b <= hi + .06 and (i[-1] + 1 == len(ws) or ws[i[-1] + 1]["s"] >= b - .06): q["e"] = round(b, 2)
    return ws


def tidy(ws, gaps, lo=0, hi=1e9):
    """no word reaches into a pause, no word overlaps the next one"""
    was = [(w["s"], w["e"]) for w in ws]
    for w in ws:
        for a, b in gaps:
            if b - a < .24: continue
            if w["s"] < a - .04 and a < w["e"]: w["e"] = max(w["s"] + .06, a + .04)
            elif a - .04 <= w["s"] < b - .06 and w["e"] > b + .04: w["s"] = b - .04
    for a, b in zip(ws, ws[1:]): b["s"] = max(b["s"], a["s"] + .04); a["e"] = max(a["s"] + .04, min(a["e"], b["s"]))
    return on_sound(ws, gaps, was, lo=lo, hi=hi)


# ---------------------------------------------------------------- picture
def look(f, meta, work):
    """10 looks a second: the faces (YuNet, with nose and mouth), how much each mouth moves, and the camera cuts"""
    import cv2
    k = min(1, 960 / max(meta["w"], meta["h"])); w, h = round(meta["w"] * k / 2) * 2, round(meta["h"] * k / 2) * 2
    if not all(os.path.exists(os.path.join(MODELS, m)) for m in ("face_detection_yunet_2023mar.onnx", "face_recognition_sface_2021dec.onnx")): sys.exit("the face models are not on this Mac (39 MB). Get them: bash studio/setup.sh")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "auto", "-i", f, "-an", "-vf", f"fps={1 / HOP:g},scale={w}:{h}:flags=area,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    det = cv2.FaceDetectorYN.create(os.path.join(MODELS, "face_detection_yunet_2023mar.onnx"), "", (w, h), .7); rec = cv2.FaceRecognizerSF.create(os.path.join(MODELS, "face_recognition_sface_2021dec.onnx"), "")
    S, cuts, tracks, live, prev, i = [], [0.0], [], [], None, 0
    def patch(g, cx, cy, a, b): return cv2.resize(cv2.getRectSubPix(g, (max(4, int(a)), max(4, int(b))), (float(cx), float(cy))), (32, 24)).astype(np.float32)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        fr = np.frombuffer(b, np.uint8).reshape(h, w, 3); g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); th = cv2.resize(fr, (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32); t = round(i * HOP, 2)
        if prev is not None and np.abs(th - prev).mean() > 16: cuts.append(t); live = []
        prev = th; _, fs = det.detect(fr); now, row = [], []
        for q in (fs if fs is not None else []):
            if q[2] < h * .035: continue
            d = math.hypot(q[4] - q[6], q[5] - q[7]) + 1; mx, my = (q[10] + q[12]) / 2, (q[11] + q[13]) / 2; m, r = patch(g, mx, my + .1 * d, 1.25 * d, .95 * d), patch(g, (q[4] + q[6]) / 2, (q[5] + q[7]) / 2, 1.5 * d, .6 * d)
            c = (q[0] + q[2] / 2, q[1] + q[3] / 2); old = min((o for o in live if math.hypot(o["c"][0] - c[0], o["c"][1] - c[1]) < .6 * q[2] and .6 < o["w"] / q[2] < 1.7), key=lambda o: math.hypot(o["c"][0] - c[0], o["c"][1] - c[1]), default=None)
            act = 0.0
            if old: act = float(np.abs((m - m.mean()) - (old["m"] - old["m"].mean())).mean() / (m.std() + 6) - .7 * np.abs((r - r.mean()) - (old["r"] - old["r"].mean())).mean() / (r.std() + 6)); live = [o for o in live if o is not old]
            tr = old["tr"] if old else len(tracks)
            if not old: tracks.append({"n": 0, "f": None})
            T = tracks[tr]
            T.setdefault("t0", i); T["t1"] = i
            if T["n"] % 15 == 0 and T["n"] < 150: v = rec.feature(rec.alignCrop(fr, q)).ravel(); v = v / np.linalg.norm(v); T["f"] = v if T["f"] is None else T["f"] + v
            T["n"] += 1; now.append({"c": c, "w": q[2], "m": m, "r": r, "tr": tr}); row.append([tr, round(act, 4)] + [round(float(v) / k, 1) for v in (q[0], q[1], q[2], q[3], q[8], q[9], (q[5] + q[7]) / 2, my)])
        live = now; S.append(row); i += 1
    p.wait(); return {"hop": HOP, "samples": S, "cuts": cuts, "tracks": [(x["n"], (x["f"] / np.linalg.norm(x["f"])).tolist(), x["t0"], x["t1"]) for x in tracks]}


def people(views):
    """the same face in any camera gets the same name: p1, p2 ... by time on screen"""
    C = []; n = sum(len(v["samples"]) for v in views); span = {(vi, ti): (a, b) for vi, v in enumerate(views) for ti, (_, _, a, b) in enumerate(v["tracks"])}
    def together(c, vi, a, b): return any(vj == vi and min(b, span[(vj, tj)][1]) - max(a, span[(vj, tj)][0]) > 4 for vj, tj in c["t"])          # both in the picture at the same time: two people, however alike
    for vi, ti, num, f in sorted(((vi, ti, z[0], np.array(z[1])) for vi, v in enumerate(views) for ti, z in enumerate(v["tracks"])), key=lambda x: -x[2]):
        c = max((c for c in C if not together(c, vi, *span[(vi, ti)])), key=lambda c: float(c["f"] @ f / np.linalg.norm(c["f"])), default=None)
        if c is None or float(c["f"] @ f / np.linalg.norm(c["f"])) < .34: c = {"f": np.zeros_like(f), "n": 0, "t": set()}; C.append(c)
        c["f"] = c["f"] + f * num; c["n"] += num; c["t"].add((vi, ti))
    C = sorted((c for c in C if c["n"] > max(20, .02 * n)), key=lambda c: -c["n"]); who = {t: f"p{i + 1}" for i, c in enumerate(C) for t in c["t"]}
    for vi, v in enumerate(views):
        for row in v["samples"]:
            row[:] = [[who[(vi, r[0])]] + r[1:] for r in row if (vi, r[0]) in who]
        v.pop("tracks")
    return [f"p{i + 1}" for i in range(len(C))]


# ---------------------------------------------------------------- who speaks
def mfcc(x, sr=16000, n=26, keep=19):
    x = np.append(x[0], x[1:] - .97 * x[:-1]); k = 1 + (len(x) - 400) // 160; idx = np.arange(400)[None] + 160 * np.arange(k)[:, None]; out = []
    mel = lambda f: 2595 * np.log10(1 + f / 700); pts = 700 * (10 ** (np.linspace(mel(80), mel(7600), n + 2) / 2595) - 1); b = np.floor(513 * pts / sr).astype(int); F = np.zeros((n, 257))
    for i in range(n): F[i, b[i]:b[i + 1] + 1] = np.linspace(0, 1, b[i + 1] - b[i] + 1); F[i, b[i + 1]:b[i + 2] + 1] = np.linspace(1, 0, b[i + 2] - b[i + 1] + 1)
    D = np.cos(np.pi / n * (np.arange(n) + .5)[None] * np.arange(1, keep + 1)[:, None])
    for s in range(0, k, 20000): out.append(np.log(np.abs(np.fft.rfft(x[idx[s:s + 20000]] * np.hamming(400), 512)) ** 2 @ F.T + 1e-6) @ D.T)
    return np.concatenate(out)


def who_speaks(x, ws, views, P):
    n = int(len(x) / 16000 / HOP) + 1; talk = np.zeros(n, bool); A = np.full((len(P), n), np.nan)
    for w in ws: talk[int(w["s"] / HOP):int(w["e"] / HOP) + 1] = True
    if len(P) < 2: return np.zeros(n, int), 1.0, "one person"
    for v in views:
        o = int(round(v.get("offset", 0) / HOP))
        for i, row in enumerate(v["samples"]):
            j = i + o
            if 0 <= j < n:
                for r in row: a = P.index(r[0]); A[a, j] = np.nanmax([A[a, j], r[1]])
    K = np.ones(9) / 9; sm = []
    for a in A:                                                         # lips: about one second around each moment, against this person's own silent level
        s, c = np.convolve(np.nan_to_num(np.clip(a, 0, None)), K, "same"), np.convolve((~np.isnan(a)).astype(float), K, "same"); v = np.where(c > .4, s / np.maximum(c, .01), np.nan); sm.append(v)
    sm = np.array(sm); ref = np.nanmedian(sm[:, talk]) + 1e-6; vis = np.log(np.maximum(sm, 1e-4) / ref)                       # above 0: this mouth is moving
    see = ~np.isnan(vis); V = np.where(see, np.clip(vis, -1.6, 1.6), -.25); top = np.argsort(-np.where(see, vis, -9), 0); m = np.take_along_axis(np.where(see, vis, -9), top[:2], 0)
    sure = talk & (m[0] > .15) & (m[0] - np.maximum(m[1], -1) > .55); C = mfcc(x); cs = np.cumsum(np.r_[np.zeros((1, C.shape[1])), C], 0); c2 = np.cumsum(np.r_[np.zeros((1, C.shape[1])), C ** 2], 0)
    a, b = np.clip((np.arange(n) * HOP - .5) * 100, 0, len(C) - 2).astype(int), np.clip((np.arange(n) * HOP + .6) * 100, 2, len(C)).astype(int); N = (b - a)[:, None]; mu = (cs[b] - cs[a]) / N
    X = np.c_[mu, np.sqrt(np.maximum((c2[b] - c2[a]) / N - mu ** 2, 1e-6))]; lab = np.where(sure, top[0], -1); ok = [p for p in range(len(P)) if (lab == p).sum() >= 25]; how = "lips only"
    if len(ok) >= 2:                                                     # the voices, learned from the moments when the lips leave no doubt
        for _ in range(3):
            M = {p: X[lab == p].mean(0) for p in ok}; Z = np.concatenate([X[lab == p] - M[p] for p in ok]); S = np.cov(Z.T); S = .8 * S + .2 * np.diag(np.diag(S)) + 1e-6 * np.eye(len(S)); Q = np.linalg.inv(S)
            L = np.full((len(P), n), -4.0)
            for p in ok: d = X - M[p]; L[p] = -.5 * np.einsum("ij,jk,ik->i", d, Q, d)
            L[ok] -= L[ok].max(0); L[ok] = np.clip(L[ok] / 3, -3, 0); tot = V + 1.3 * L; o = np.sort(tot, 0); lab = np.where(talk & (o[-1] - o[-2] > 1.2), tot.argmax(0), -1); ok = [p for p in ok if (lab == p).sum() >= 25]
            if len(ok) < 2: break
        if len(ok) >= 2: V, how = tot, "lips and voices"
    cost = np.full(n, 14.0)                                                # changing speaker: dear inside a running sentence, cheaper at the end of one, cheap in a real pause
    for w, q in zip(ws, ws[1:]):
        g, i0, i1 = q["s"] - w["e"], int(w["e"] / HOP), int(q["s"] / HOP) + 1; end = w["w"][-1] in ".?!؟"; cost[i0:i1 + 1] = 1.2 if g > .9 or (end and g > .35) else 4 if end or g > .5 else 9 if g > .25 or q["w"][:1].isupper() and q["w"].split("'")[0] != "I" else 14
    V, sc, bk = V * .45, V[:, 0] * .45, []                                 # neighbouring moments share the same second of sound: ten of them are not ten proofs
    for j in range(1, n):
        c = cost[j]; best = sc.argmax(); keep = sc >= sc[best] - c; bk.append(np.where(keep, np.arange(len(P)), best)); sc = np.where(keep, sc, sc[best] - c) + (V[:, j] if talk[j] else 0)
    path = [int(sc.argmax())]
    for b_ in reversed(bk): path.append(int(b_[path[-1]]))
    path = np.array(path[::-1]); o = np.sort(V, 0) / .45; return path, float((o[-1] - o[-2])[talk].mean()), how


def turns_of(ws, path, P):
    for w in ws: w["p"] = P[np.bincount(path[int(w["s"] / HOP):int(w["e"] / HOP) + 1], minlength=len(P)).argmax()] if P else "p1"
    out = []
    for i, w in enumerate(ws):
        if out and out[-1]["p"] == w["p"]: out[-1]["j"] = i
        else: out.append({"p": w["p"], "i": i, "j": i})
    k = 1
    while k < len(out) - 1:                                                 # one or two words inside somebody else's sentence, with no pause around them: a slip
        a, t, b = out[k - 1:k + 2]
        run_on = ws[a["j"]]["w"][-1] not in ".?!؟" and ws[t["j"]]["w"][-1] not in ".?!؟" and ws[t["i"]]["w"][:1].islower() and ws[b["i"]]["w"][:1].islower() and ws[t["i"]]["w"].lower() not in ("yeah", "yes", "right", "mhm", "mm", "wow", "okay", "no")
        if t["j"] - t["i"] < 2 and a["p"] == b["p"] and (run_on or ws[t["i"]]["s"] - ws[a["j"]]["e"] < .3 and ws[b["i"]]["s"] - ws[t["j"]]["e"] < .3):
            for q in range(t["i"], t["j"] + 1): ws[q]["p"] = a["p"]
            a["j"] = b["j"]; del out[k:k + 2]; k = max(1, k - 1)
        else: k += 1
    return [{"p": t["p"], "a": ws[t["i"]]["s"], "b": ws[t["j"]]["e"], "text": " ".join(w["w"] for w in ws[t["i"]:t["j"] + 1])} for t in out]


def sentences(ws, gap=.7):
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w); n = ws[i + 1] if i + 1 < len(ws) else None
        if n is None or n["p"] != w["p"] or w["w"][-1] in ".?!؟" or n["s"] - w["e"] > gap or (w["w"][-1] in "،," and w["e"] - cur[0]["s"] > 5): out.append({"p": w["p"], "a": cur[0]["s"], "b": w["e"], "text": " ".join(x["w"] for x in cur)}); cur = []
    return out


def lag(a, b, sr=16000):
    """how many seconds camera b started after the episode (from the loudness of both sound tracks)"""
    e = lambda x: (lambda r: (r - r.mean()) / (r.std() + 1e-9))(np.log(np.sqrt(np.mean(x[:len(x) // 160 * 160].reshape(-1, 160) ** 2, 1)) + 1e-4)); p, q = e(a), e(b); n = 1 << int(np.ceil(np.log2(len(p) + len(q))))
    c = np.fft.irfft(np.fft.rfft(p, n) * np.conj(np.fft.rfft(q, n)), n); k = int(c.argmax()); return (k if k < n // 2 else k - n) / 100, float(c[k] / min(len(p), len(q)))


def scan(a):
    lock = one_at_a_time()                                                 # noqa: F841 (held until the end)
    E = os.path.join(PROJ, a.name); os.makedirs(os.path.join(E, "build"), exist_ok=True); B = os.path.join(E, "build"); src = [os.path.abspath(os.path.expanduser(f)) for f in [a.episode] + a.cam]
    x = pcm(src[0]); gaps = quiet(x); print(f"{clock(len(x) / 16000)} of sound, {len(gaps)} pauses", flush=True)
    from concurrent.futures import ProcessPoolExecutor
    meta = [{**info(f), "file": f} for f in src]; pool = ProcessPoolExecutor(2); jobs = [pool.submit(look, f, m, B) for f, m in zip(src, meta)]            # the picture is read while the words are written
    ws = tidy(words_ar(x, gaps) if a.lang == "ar" and not a.whisper else words_any(src[0], B, a.lang), gaps); print(f"{len(ws)} words", flush=True); views = []
    for i, f in enumerate(src):
        m = meta[i]; v = jobs[i].result(); v.update(m); v["offset"], q = (0.0, 1.0) if i == 0 else lag(x, pcm(f)); views.append(v)
        print(f"{os.path.basename(f)}: {m['w']}x{m['h']}, {len(v['cuts'])} shots" + ("" if i == 0 else f", starts at {v['offset']:.2f} s (match {q:.2f}{', TOO LOW: check the sync' if q < .4 else ''})"), flush=True)
    P = people(views); path, conf, how = who_speaks(x, ws, views, P); T = turns_of(ws, path, P); sen = sentences(ws)
    dump({"name": a.name, "lang": a.lang, "dur": len(x) / 16000, "people": P, "gaps": gaps, "words": ws, "turns": T, "sentences": sen}, os.path.join(B, "episode.json")); dump(views, os.path.join(B, "views.json"))
    pf = os.path.join(E, "people.json"); pj = J(pf, {})
    for p in P: pj.setdefault(p, {"name": "", "role": "", "part": ""})
    dump(pj, pf); faces(E, views, P); spk = {p: sum(t["b"] - t["a"] for t in T if t["p"] == p) for p in P}
    script(E)
    print(f"people: {', '.join(f'{p} speaks {clock(spk[p])}' for p in P) or 'no face found'} | who speaks: {how}, certainty {conf:.2f}{' (LOW: check transcript.md against the picture)' if conf < .8 and len(P) > 1 else ''}\n-> {E}/transcript.md, people.json, build/people.jpg")


def script(E):
    d = J(os.path.join(E, "build", "episode.json")); last = None
    with open(os.path.join(E, "transcript.md"), "w") as f:
        f.write(f"# {d['name']}, {clock(d['dur'])}\n\n" + "".join(f"{p}: {clock(sum(t['b'] - t['a'] for t in d['turns'] if t['p'] == p))} of speech. " for p in d["people"]) + "Who is who: build/people.jpg\n")
        for s in d["sentences"]: f.write(("" if s["p"] == last else f"\n**{s['p']}**\n") + f"- `{s['a']:.2f} - {s['b']:.2f}` {s['text']}\n"); last = s["p"]


def fix(a):
    """projects/<name>/fix.json: [[from, to, "the right words", "p2" (only to correct the speaker)], ...]: replaces those seconds and times the new words on the voice"""
    lock = one_at_a_time(); E = os.path.join(PROJ, a.name); f = os.path.join(E, "build", "episode.json"); d = J(f); v = J(os.path.join(E, "build", "views.json"))              # noqa: F841
    x = pcm(v[0]["file"]); al = aligner(x, d["gaps"], d["lang"] or "en"); ws = d["words"]
    for q in J(os.path.join(E, "fix.json")):
        t0, t1, txt = q[:3]; old = [w for w in ws if t0 <= (w["s"] + w["e"]) / 2 < t1]; new, ok = al(t0, t1, txt); rest = [w for w in ws if w not in old]; new = tidy(new, d["gaps"], max([w["e"] for w in rest if w["s"] < t0], default=0), min([w["s"] for w in rest if w["s"] >= t0], default=1e9))
        for w in new: w["p"] = q[3] if len(q) > 3 else min(old or ws, key=lambda o: abs(o["s"] - w["s"]))["p"]
        ws = sorted([w for w in ws if w not in old] + new, key=lambda w: w["s"]); print(f"{t0:.2f}-{t1:.2f}: {len(old)} words -> {len(new)}, fit {ok:.2f}" + ("  LOW: listen to it" if ok < .3 else ""))
    ws = on_sound(ws, d["gaps"]); d["words"] = ws; d["sentences"] = sentences(ws); T = []
    for w in ws:
        if T and T[-1]["p"] == w["p"]: T[-1]["b"] = w["e"]; T[-1]["text"] += " " + w["w"]
        else: T.append({"p": w["p"], "a": w["s"], "b": w["e"], "text": w["w"]})
    d["turns"] = T; dump(d, f); script(E); print(f"-> {E}/transcript.md. Now cut the clips again")


def faces(E, views, P):
    """build/people.jpg: three stills of each person, so that they can be named"""
    import cv2
    rows = []
    for p in P:
        r, all_ = [], [(q, i, v) for v in views for i, row in enumerate(v["samples"]) for q in row if q[0] == p]
        for q, i, v in [all_[int(len(all_) * z)] for z in (.15, .5, .85)]:
            b = sh(["ffmpeg", "-v", "error", "-ss", f"{i * HOP:.2f}", "-i", v["file"], "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]).stdout
            if not b: continue
            im = cv2.imdecode(np.frombuffer(b, np.uint8), 1); s = 1.1 * q[5]; cx, cy = q[2] + q[4] / 2, q[3] + q[5] / 2; c = im[int(max(0, cy - s)):int(cy + s), int(max(0, cx - s)):int(cx + s)]; r.append(cv2.resize(c, (260, 260)))
        row = np.hstack((r + [np.zeros((260, 260, 3), np.uint8)] * 3)[:3]); cv2.putText(row, p, (10, 40), 0, 1.2, (0, 0, 0), 6); cv2.putText(row, p, (10, 40), 0, 1.2, (255, 255, 255), 2); rows.append(row)
    if rows: cv2.imwrite(os.path.join(E, "build", "people.jpg"), np.vstack(rows))


# ---------------------------------------------------------------- candidates
def list_(a):
    """a question, then an answer of 15 to 75 s that ends on a full sentence. Only a shortlist: read the transcript, and judge"""
    E = os.path.join(PROJ, a.name); d = J(os.path.join(E, "build", "episode.json")); S = d["sentences"]; out = []
    for i, s in enumerate(S):
        if not ASK.search(s["text"]) or s["b"] - s["a"] > 25: continue
        ends = [k for k in range(i + 1, len(S)) if 18 <= S[k]["b"] - s["a"] <= a.max]
        if not ends: continue
        other = any(S[k]["p"] != s["p"] for k in range(i + 1, ends[-1] + 1)); stop = next((k for k in ends if k + 1 < len(S) and (S[k + 1]["p"] == s["p"] != S[k]["p"] or S[k + 1]["a"] - S[k]["b"] > 1.2)), ends[-1])
        mark = s["text"].rstrip()[-1] in "?؟"; score = (3 if other else 0) + (2 if mark else 0) + (1 if stop != ends[-1] else 0) + (1 if s["b"] - s["a"] < 9 else 0); out.append((score, i, stop))
    keep = []
    for sc, i, k in sorted(out, key=lambda z: (-z[0], z[1])):
        if all(k < p or i > q for _, p, q in keep): keep.append((sc, i, k))
    with open(os.path.join(E, "clips.md"), "w") as f:
        f.write(f"# Candidates of {a.name}\n\nFound by shape only (a question, then an answer). Read them, keep the good ones, write clips.json.\n")
        for n, (sc, i, k) in enumerate(sorted(keep, key=lambda z: z[1])): f.write(f"\n## {n + 1}. {S[i]['a']:.2f} to {S[k]['b']:.2f} ({S[k]['b'] - S[i]['a']:.0f} s, score {sc})\n" + "".join(f"- {q['p']} `{q['a']:.2f}` {q['text']}\n" for q in S[i:k + 1]))
    print(f"{len(keep)} candidates -> {E}/clips.md")


# ---------------------------------------------------------------- cut
def pieces(d, c, pause, pre=.1, post=.16):
    """the words that stay, as [start, end] stretches of the episode. A pause longer than `pause` is shortened to pre + post"""
    drop = c.get("drop", []); out = []
    for a, b in c["spans"]:
        ws = [w for w in d["words"] if w["e"] > a + .02 and w["s"] < b - .02 and not any(x <= (w["s"] + w["e"]) / 2 < y for x, y in drop)]
        if not ws: raise SystemExit(f"{c['id']}: no words between {a} and {b}")
        cur = [ws[0]]
        for p, q in zip(ws, ws[1:] + [None]):
            cut = q is None or q["s"] - p["e"] > pause or any(p["e"] - .05 <= x and y <= q["s"] + .05 for x, y in drop)
            if cut: out.append(cur); cur = []
            if q: cur.append(q)
    R = []
    for k, g in enumerate(out):
        i, j = d["words"].index(g[0]), d["words"].index(g[-1]); lo = d["words"][i - 1]["e"] if i else 0; hi = d["words"][j + 1]["s"] if j + 1 < len(d["words"]) else d["dur"]
        a = max(g[0]["s"] - pre, min(lo + .02, g[0]["s"])); b = min(g[-1]["e"] + (post if k + 1 < len(out) else .45), max(hi - .03, g[-1]["e"])); R.append([a, b, g])
    return R


def left_out(d, c, R):
    """sound inside the clip's own stretches that no piece keeps, and that no word explains: a breath, or a word the cut lost"""
    out = []
    for a, b in sounds(d["gaps"], d["dur"], .06):
        for s0, s1 in c["spans"]:
            t = max(a, s0)
            for x, y in sorted([(p, q) for p, q, _ in R] + [tuple(z) for z in c.get("drop", [])]) + [(min(b, s1), 1e9)]:
                if min(x, b, s1) - t > .06: out.append((round(t, 2), round(min(x, b, s1), 2)))
                t = max(t, y)
    return out


def pick(views, t0, t1, who, mode="speaker"):
    """the camera in which this person is biggest between t0 and t1: (view index, person)"""
    best = None
    for vi, v in enumerate(views):
        rows = v["samples"][max(0, int((t0 - v["offset"]) / HOP)):int((t1 - v["offset"]) / HOP) + 1]
        for p in {r[0] for row in rows for r in row}:
            hs = [r[5] for row in rows for r in row if r[0] == p]
            if len(hs) < .5 * len(rows): continue
            sc = np.median(hs) / min(v["h"], v["w"] * 16 / 9) + (10 if (p == who) == (mode != "listener") else 0)
            if best is None or sc > best[0]: best = (sc, vi, p)
    return best[1:] if best else None


def exact(v, z):
    """a camera cut found on the 0.1 s grid -> the time of the first frame of the new shot"""
    memo = v.setdefault("exact", {})
    if z not in memo:
        a = max(0, z - .2); b = sh(["ffmpeg", "-v", "quiet", "-ss", f"{a:.3f}", "-i", v["file"], "-t", "0.34", "-an", "-vf", f"fps={FPS},scale=32:18:flags=area,format=gray", "-f", "rawvideo", "-"]).stdout
        x = np.frombuffer(b, np.uint8)[:len(b) // 576 * 576].reshape(-1, 576).astype(float); memo[z] = a + (int(np.abs(np.diff(x, axis=0)).mean(1).argmax()) + 1) / FPS if len(x) > 2 else z
    return memo[z]


def segments(d, c, views, pause):
    """[{a, b (episode s), t (clip s), v (camera), p (person in frame), size}], cut at pauses, at changes of speaker and at the episode's own camera cuts"""
    R, out, t = pieces(d, c, pause), [], 0.0; wide, react = c.get("wide", []), c.get("react", [])
    for r_ in R:
        a, b, g = r_; cams = {exact(v, z) + v["offset"] for v in views for z in v["cuts"] if z and a - .2 < z + v["offset"] < b + .2}
        for z in cams:                                                     # a camera cut in the air around the words: the piece starts or ends exactly there
            if a < z <= g[0]["s"] + .03 and z - a < .5: a = z
            if g[-1]["e"] - .03 <= z < b and b - z < .5: b = z
        n = max(3, round((b - a) * FPS)); b = a + n / FPS; marks = {a, b}; r_[0] = a; r_[1] = b; cams = {z for z in cams if a + .02 < z < b - .02}
        for p, q in zip(g, g[1:]):
            if p["p"] != q["p"]: m = (p["e"] + q["s"]) / 2; marks |= {m} if all(abs(m - z) > .5 for z in cams) else set()      # the camera changes with the speaker: one cut, not two
        for x, y in wide + react: marks |= {z for z in (x, y) if a + .2 < z < b - .2}
        marks |= cams
        ms = sorted({a + round((z - a) * FPS) / FPS for z in marks})
        for x, y in zip(ms, ms[1:]):
            mid = (x + y) / 2; near = min(g, key=lambda w: abs((w["s"] + w["e"]) / 2 - mid)); sp = near["p"]; md = "wide" if any(i <= mid < j for i, j in wide) else "listener" if any(i <= mid < j for i, j in react) else "speaker"
            pk = pick(views, x, y, sp, md); out.append({"a": x, "b": y, "t": t + x - a, "v": pk[0] if pk else 0, "p": pk[1] if pk else None, "speaker": sp, "mode": md, "g": len(out)})
        t += n / FPS
    k = 0
    while k < len(out):                                                      # shorter than .6 s: it belongs to the shot next to it, unless the camera itself changes there
        s = out[k]; j = k - 1 if k and abs(out[k - 1]["b"] - s["a"]) < .02 else k + 1 if k + 1 < len(out) and abs(out[k + 1]["a"] - s["b"]) < .02 else None
        if s["b"] - s["a"] < .6 and j is not None and out[j]["v"] == s["v"] and not any(abs(exact(views[s["v"]], z) + views[s["v"]]["offset"] - max(s["a"], out[j]["a"])) < .06 for z in views[s["v"]]["cuts"] if abs(z + views[s["v"]]["offset"] - max(s["a"], out[j]["a"])) < .3):
            o = out[j]; o["a"], o["b"], o["t"] = min(o["a"], s["a"]), max(o["b"], s["b"]), min(o["t"], s["t"]); del out[k]; k = max(0, k - 1)
        else: k += 1
    last = {}
    for i, s in enumerate(out):                                               # a jump cut on the same person changes the size, so that it reads as another camera
        prev = out[i - 1] if i else None; same = prev and prev["p"] == s["p"] and prev["v"] == s["v"]; z = last.get(s["p"], 1); s["size"] = 0 if s["mode"] == "wide" else (1 - z if same else z); last[s["p"]] = s["size"]
    return out, t, R


def crop_path(s, v, maxup=2.6):
    """the upright window for this shot, 10 times a second: nose in the middle, eyes about a third down, smoothed; still when the person hardly moves"""
    n = max(2, int(math.ceil((s["b"] - s["a"]) / HOP)) + 1); i0 = (s["a"] - v["offset"]) / HOP; T, F = [], []
    for k in range(-4, n + 5):
        i = int(round(i0 + k)); row = v["samples"][i] if 0 <= i < len(v["samples"]) else []; r = next((r for r in row if r[0] == s["p"]), None)
        if r: T.append(k); F.append(r[2:])
    cw0, ch0 = (v["w"], v["w"] * 16 / 9) if v["w"] / v["h"] < 9 / 16 else (v["h"] * 9 / 16, v["h"])
    if s["mode"] == "wide" or not F: return None, (cw0, ch0), np.full(n, v["w"] / 2), np.full(n, v["h"] / 2), None
    F = np.array(F); k = np.arange(n); f = np.stack([np.interp(k, T, F[:, j]) for j in range(8)], 1); fh = float(np.median(f[:, 3])); want = (.40, .335)[s["size"]] if v["h"] < 1.2 * v["w"] else (.36, .30)[s["size"]]
    ch = min(ch0, max(fh / want, H / maxup)); cw = ch * 9 / 16
    eyes = float(np.median(f[:, 6])); fit = max(.62 * ch0, fh / .52, min(ch0, (v["h"] - eyes) / .67))                       # as much picture as still lets the eyes sit a third down (text goes under the chin)
    if ch > fit * .93: ch = min(ch0, fit * (1 if s["size"] else .87)); cw = ch * 9 / 16                                        # there is no room for two real sizes: use the full height and a bit less
    def smooth(z):
        med = np.median(z);
        if np.percentile(np.abs(z - med), 92) < .035 * cw: return np.full(n, med)                                     # a locked camera, no nervous corrections
        g = np.exp(-.5 * (np.arange(-12, 13) / 4.5) ** 2); q = np.pad(z, 12, mode="edge"); return np.convolve(q, g / g.sum(), "valid")
    x = np.clip(smooth(f[:, 4]), cw / 2, v["w"] - cw / 2); up = min(.33, max(.25, .6 - float(np.median(f[:, 1] + f[:, 3] - f[:, 6])) / ch)); y = np.clip(smooth(f[:, 6]) + (.5 - up) * ch, ch / 2, v["h"] - ch / 2); return f, (cw, ch), x, y, fh


def cut(a):
    import cv2
    E = os.path.join(PROJ, a.name); d, views, pj, cj = J(os.path.join(E, "build", "episode.json")), J(os.path.join(E, "build", "views.json")), J(os.path.join(E, "people.json"), {}), J(os.path.join(E, "clips.json"))
    if not cj: sys.exit(f"write {E}/clips.json first (see the top of this file)")
    for c in cj["clips"]:
        if a.clip and c["id"] not in a.clip: continue
        P = os.path.join(PROJ, f"{a.name}-{c['id']}"); A, B = os.path.join(P, "assets"), os.path.join(P, "build"); os.makedirs(A, exist_ok=True); os.makedirs(B, exist_ok=True)
        S, T, R = segments(d, c, views, c.get("pause", a.pause)); plate = os.path.join(A, "wide.mp4")
        for x0, x1 in left_out(d, c, R): print(f"  {c['id']}: sound left out at {x0:.2f} to {x1:.2f} s of the episode. Listen: a breath is fine, a word is not")
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", X264, "-crf", "13", "-preset", "fast",
                                "-g", str(FPS), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", plate], stdin=subprocess.PIPE)
        face, shots, soft = [], [], []
        for s in S:
            v = views[s["v"]]; f, (cw, ch), x, y, fh = crop_path(s, v); n = round((s["b"] - s["a"]) * FPS); x0, x1, y0, y1 = max(0, math.floor((x.min() - cw / 2) / 2) * 2), min(v["w"], math.ceil((x.max() + cw / 2) / 2) * 2), max(0, math.floor((y.min() - ch / 2) / 2) * 2), min(v["h"], math.ceil((y.max() + ch / 2) / 2) * 2)
            bw, bh = int(x1 - x0) // 2 * 2, int(y1 - y0) // 2 * 2; both = s["mode"] == "wide"
            if both:                                                          # two people: the whole picture, on its own blurred copy
                bw, bh, x0, y0 = v["w"], v["h"], 0, 0
                q = [r for row in v["samples"][max(0, int((s["a"] - v["offset"]) / HOP)):int((s["b"] - v["offset"]) / HOP) + 1] for r in row]; u0, u1 = (min(r[2] - .7 * r[4] for r in q), max(r[2] + 1.7 * r[4] for r in q)) if q else (0, bw)
                m_, h_ = (u0 + u1) / 2, max((u1 - u0) / 2, bw * .32); u0, u1 = int(max(0, m_ - h_)), int(min(bw, m_ + h_))                     # just wide enough for every face
            p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", f"{max(0, s['a'] - v['offset']):.6f}", "-i", v["file"], "-t", f"{n / FPS + .2:.3f}", "-an", "-vf", f"fps={FPS},crop={bw}:{bh}:{int(x0)}:{int(y0)},{to_rgb(v, B)}", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); fr = None
            for i in range(n):
                b = p.stdout.read(bw * bh * 3)
                if len(b) == bw * bh * 3: fr = np.frombuffer(b, np.uint8).reshape(bh, bw, 3)
                if fr is None: raise SystemExit(f"{c['id']}: no picture at {s['a']:.2f} s")
                if both:
                    im = fr[:, u0:u1]; k = W / im.shape[1]; im = cv2.resize(im, (W, round(bh * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); z = H / bh * 1.1
                    bg = cv2.GaussianBlur(cv2.resize(fr, (round(bw * z / 8), round(H * 1.1 / 8))), (0, 0), 9); bg = cv2.resize(bg[(bg.shape[0] - 240) // 2:, (bg.shape[1] - 135) // 2:][:240, :135], (W, H), interpolation=cv2.INTER_CUBIC); out = (bg * .5).astype(np.uint8); y_ = 300; h_ = min(im.shape[0], H - y_); out[y_:y_ + h_] = im[:h_]
                else:
                    q = i / FPS / HOP; cx, cy = np.interp(q, np.arange(len(x)), x) - x0, np.interp(q, np.arange(len(y)), y) - y0; k = H / ch
                    out = cv2.warpAffine(fr, np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]]), (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
                enc.stdin.write(out.tobytes())
            p.stdout.close(); p.kill(); box = None
            if f is not None:
                k = H / ch; bx = []
                for i in range(len(f)):
                    q = f[i]; ox, oy = x[i] - cw / 2, y[i] - ch / 2; l, tp, w_, h_ = (q[0] - ox) * k, (q[1] - oy) * k, q[2] * k, q[3] * k; r = [round(max(0, tp - .35 * h_)), round(min(H, tp + 1.12 * h_)), round(max(0, l - .08 * w_)), round(min(W, l + 1.08 * w_)), round((q[6] - oy) * k), round((q[7] - oy) * k)]
                    ts = s["t"] + i * HOP
                    if ts < s["t"] + s["b"] - s["a"] - .01: face.append([round(ts, 3)] + r); bx.append(r)
                box = [int(np.median([r[j] for r in bx])) for j in (2, 0, 3, 1)]; soft += [k] if k > 2 else []
            shots.append({"t0": round(s["t"], 3), "t1": round(s["t"] + s["b"] - s["a"], 3), "who": s["p"], "speaker": s["speaker"], "mode": s["mode"], "size": s["size"], "head": box, "ep": [round(s["a"], 2), round(s["b"], 2)], "cam": s["v"]})
        enc.stdin.close()
        if enc.wait(): sys.exit("the plate could not be written")
        x = pcm(views[0]["file"], 48000); vo, ws, t = [], [], 0.0                                                      # the voice: the same pieces, cut on the same frames
        for a_, b_, g in R:
            n = max(3, round((b_ - a_) * FPS)); q = x[int(round(a_ * 48000)):int(round(a_ * 48000)) + n * 1600].copy(); q = np.pad(q, (0, n * 1600 - len(q))); e = np.linspace(0, 1, 480); q[:480] *= e; q[-480:] *= e[::-1]; vo.append(q)
            ws += [{"w": w["w"], "s": round(max(t, w["s"] - a_ + t), 3), "e": round(w["e"] - a_ + t, 3), "p": w["p"]} for w in g]; t += n / FPS
        raw = os.path.join(B, "voice.raw.wav"); y = np.clip(np.concatenate(vo) * 32767, -32768, 32767).astype(np.int16)
        with wave.open(raw, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(y.tobytes())
        ln = "loudnorm=I=-16:TP=-1.5:LRA=11"; m = json.loads(re.search(r"\{[^{}]+\}", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)[0])
        sh(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", os.path.join(A, "voice.wav")])
        fx = {k: v_ for k, v_ in c.get("fixes", {}).items()}
        for w in ws: w["w"] = fx.get(w["w"], w["w"])
        sen = sentences(ws, .9); dump(ws, os.path.join(B, "words.cut.json")); dump([{"line": i + 1, **s} for i, s in enumerate(sen)], os.path.join(B, "lines.json")); dump({"fps": 10, "w": W, "h": H, "samples": face}, os.path.join(B, "face.json"))
        dump({"clip": c, "episode": a.name, "lang": d["lang"], "people": pj, "shots": shots}, os.path.join(B, "shots.json")); pal = palettes(plate, face, B); plan(P, c, sen, shots, pj, pal); sheet(P, shots)
        got = info(plate)["dur"]; first = next((p for p in (ws[0]["p"],)), None); print(f"{c['id']}: {T:.1f} s, {len(shots)} shots ({10 * len(shots) / T:.1f} per 10 s), opens on {pj.get(first, {}).get('part') or first} -> projects/{a.name}-{c['id']}" + (f" | picture {got:.2f} s, voice {t:.2f} s: NOT THE SAME LENGTH" if abs(got - t) > .05 else "")
                                                        + (f" | SOFT PICTURE: enlarged up to {max(soft):.1f}x, a 4K camera would be sharper" if soft else "") + (" | THE FIRST SHOT IS A LEFTOVER of the sentence before: start the span later" if len(shots) > 1 and shots[0]["t1"] < .8 else "") + ("" if 20 <= T <= 90 else " | LENGTH: aim for 30 to 60 s"))


def palettes(plate, face, B):
    """up to three accents that are really in the shot (never the skin), each as bright, dark, off-white and near-black"""
    import cv2, colorsys
    cap = cv2.VideoCapture(plate); n = int(cap.get(7)); px = []
    for i in np.linspace(5, n - 5, 10).astype(int):
        cap.set(1, int(i)); ok, fr = cap.read()
        if not ok: continue
        k = min(face, key=lambda s: abs(s[0] - i / FPS)) if face else None; im = cv2.cvtColor(cv2.resize(fr, (108, 192), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV).astype(np.float32); m = np.ones(im.shape[:2], bool)
        if k: m[int(k[1] / 10):int(k[2] / 10) + 14, max(0, int(k[3] / 10) - 4):int(k[4] / 10) + 4] = False
        px.append(im[m])
    px = np.concatenate(px); h, s, v = px[:, 0] * 2, px[:, 1] / 255, px[:, 2] / 255; w = s * np.sqrt(v) * (v > .12) * (s > .16); w = np.where((h > 8) & (h < 32) & (s < .62), w * .35, w); hist = np.histogram(h, 36, (0, 360), weights=w)[0]; g = np.convolve(np.r_[hist[-2:], hist, hist[:2]], [.2, .6, 1, .6, .2], "valid"); out = []
    for _ in range(3):
        k = int(g.argmax())
        if g[k] <= 0 or (out and g[k] < .06 * out[0]["weight"]): break
        near = np.abs((h - k * 10 - 5 + 180) % 360 - 180) < 16; hue = float(np.average(h[near], weights=w[near] + 1e-6)); c = lambda s_, l: "#%02X%02X%02X" % tuple(round(255 * z) for z in colorsys.hls_to_rgb(hue / 360, l, s_))
        out.append({"hue": round(hue), "weight": float(g[k]), "bright": c(.82, .74), "main": c(.62, .47), "dark": c(.62, .24), "white": c(.30, .955), "black": c(.30, .055)})
        for q in range(-4, 5): g[(k + q) % 36] = 0
    if not out: out = [{"hue": 40, "weight": 0, "bright": "#F2D98A", "main": "#B8862B", "dark": "#5C3D0E", "white": "#F6F4F0", "black": "#100E0B"}]
    dump(out, os.path.join(B, "palettes.json")); im = np.zeros((150 * len(out), 750, 3), np.uint8)
    for i, p in enumerate(out):
        for j, k in enumerate(("bright", "main", "dark", "white", "black")): im[150 * i:150 * i + 150, 150 * j:150 * j + 150] = [int(p[k][q:q + 2], 16) for q in (5, 3, 1)]
    cv2.imwrite(os.path.join(B, "palettes.jpg"), im); return out


def plan(P, c, sen, shots, pj, pal):
    f = os.path.join(P, "plan.md");
    if os.path.exists(f): f = os.path.join(P, "build", "plan.new.md")                                                  # a plan somebody worked on is never overwritten
    nm = lambda p: pj.get(p, {}).get("name") or p; o = [f"# {c.get('title') or c['id']}", "", c.get("why", ""), "", "Colours found in the shot (build/palettes.jpg, one row each): " + ", ".join(f"{i}: {p['bright']} / {p['dark']}" for i, p in enumerate(pal)), "",
                                                 "A-roll = the face with captions. B-roll = a real picture with text. Page = a full-screen animation.", "", "| time | who | line | on screen |", "|---|---|---|---|"]
    o += [f"| {s['a']:.1f} - {s['b']:.1f} | {nm(s['p'])} | {s['text']} | {'A-roll, name card' if i == 0 or s['p'] not in [z['p'] for z in sen[:i]] else ''} |" for i, s in enumerate(sen)]; open(f, "w").write("\n".join(o) + "\n")


def sheet(P, shots):
    import cv2
    cap = cv2.VideoCapture(os.path.join(P, "assets", "wide.mp4")); ims = []
    for s in shots[:40]:
        cap.set(1, int((s["t0"] + min(.5, (s["t1"] - s["t0"]) / 2)) * FPS)); ok, fr = cap.read()
        if ok: fr = cv2.resize(fr, (180, 320)); cv2.putText(fr, f"{s['t0']:.1f} {s['who']}", (6, 20), 0, .55, (0, 0, 0), 4); cv2.putText(fr, f"{s['t0']:.1f} {s['who']}", (6, 20), 0, .55, (255, 255, 255), 1); ims.append(fr)
    ims += [np.zeros((320, 180, 3), np.uint8)] * (-len(ims) % 10); cv2.imwrite(os.path.join(P, "build", "shots.jpg"), np.vstack([np.hstack(ims[i:i + 10]) for i in range(0, len(ims), 10)]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="do", required=True)
    s = sp.add_parser("scan"); s.add_argument("episode"); s.add_argument("--name", required=True); s.add_argument("--lang", default="ar"); s.add_argument("--cam", action="append", default=[]); s.add_argument("--whisper", action="store_true", help="Arabic without the Cohere model")
    s = sp.add_parser("list"); s.add_argument("name"); s.add_argument("--max", type=float, default=75)
    s = sp.add_parser("cut"); s.add_argument("name"); s.add_argument("clip", nargs="*"); s.add_argument("--pause", type=float, default=.45, help="longer pauses are shortened")
    s = sp.add_parser("fix"); s.add_argument("name")
    a = ap.parse_args(); {"scan": scan, "list": list_, "cut": cut, "fix": fix}[a.do](a)
