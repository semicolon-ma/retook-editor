"""Measure how a video is edited, on your computer only: no upload. Numbers first, then YOU look at the sheet and name the style. How to turn it into a style: README.md next to this file.

    studio/measure <study name> <video> [<video> ...] [--lang ar|en|...] [--no-words]

One folder per video in projects/_studies/<study name>/<video>/: REPORT.md, style.json, sheet.jpg (a frame at every change), hook.jpg (the first 3 s). With two or more videos also RANGES.md: what they share.
"""
import argparse, collections, difflib, concurrent.futures as cf, glob, json, math, os, re, shutil, statistics as st, subprocess, sys, tempfile, time
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
import where
HERE = os.path.dirname(os.path.abspath(__file__)); G, S = where.HOME, where.SKILL
sys.path.insert(0, os.path.join(S, "scripts")); med = lambda x, d=None: st.median(x) if len(x) else d; r2 = lambda x, n=2: None if x is None else round(float(x), n)
YUNET = os.path.join(S, "library", "models", "face_detection_yunet_2023mar.onnx")

def info(f):
    try: j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", f], capture_output=True, text=True, check=True).stdout); assert float(j["format"]["duration"]) > .5 and not any(s.get("avg_frame_rate") == "0/0" for s in j["streams"] if s["codec_type"] == "video")
    except Exception: sys.exit(f"✗ not a video I can read: {f}")
    v = [s for s in j["streams"] if s["codec_type"] == "video"]
    if not v: sys.exit(f"✗ no picture in {f}")
    v = v[0]; a, b = map(int, v["avg_frame_rate"].split("/")); w, h = v["width"], v["height"]
    if any(abs(int(d.get("rotation", 0))) % 180 == 90 for d in v.get("side_data_list", [])): w, h = h, w
    return {"w": w, "h": h, "fps": a / max(1, b), "dur": float(j["format"]["duration"]), "audio": any(s["codec_type"] == "audio" for s in j["streams"])}

def frames(f, w, h, fps, pix="bgr24", crop=""):
    n = w * h * (3 if pix == "bgr24" else 1); p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", f"fps={fps},{crop}scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, bufsize=n * 4)
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((h, w, 3) if pix == "bgr24" else (h, w))
    p.stdout.close()
    if p.wait(): sys.exit(f"✗ ffmpeg could not read {f}")

ORB = cv2.ORB_create(900, fastThreshold=8); BF = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def same_shot(a, b):
    """across a cut: is it the same camera picture at another size? -> the scale, or None"""
    (k1, d1), (k2, d2) = ORB.detectAndCompute(a, None), ORB.detectAndCompute(b, None)
    if d1 is None or d2 is None or len(k1) < 30 or len(k2) < 30: return None
    m = [x for x in BF.match(d1, d2) if x.distance < 48]
    if len(m) < 22: return None
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]), np.float32([k2[x.trainIdx].pt for x in m]), method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or not ((inl.sum() >= 18 and inl.mean() >= .4) or (inl.sum() >= 45 and inl.mean() >= .24)): return None
    s = math.hypot(M[0, 0], M[1, 0]); return s if .4 < s < 2.6 and abs(math.degrees(math.atan2(M[1, 0], M[0, 0]))) < 6 else None

def flow(a, b):
    """scale of the picture between two frames of one shot, from most of the points that move together"""
    p = cv2.goodFeaturesToTrack(a, 160, .01, 7)
    if p is None or len(p) < 24: return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(17, 17), maxLevel=3); ok = ok.ravel() == 1
    if ok.sum() < 20: return None
    M, inl = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.2); return math.hypot(M[0, 0], M[1, 0]) if M is not None and inl.mean() > .5 else None

def picture(f, I):
    """one pass over the video: cuts, new elements, camera moves, faces, colours"""
    fps = min(30, I["fps"]); W = 270 if I["w"] <= I["h"] else 480; H = round(I["h"] * W / I["w"] / 2) * 2; det = cv2.FaceDetectorYN.create(YUNET, "", (W, H), .7)
    prev = None; mean, share, small, faces, zoom, cols, lum, spread = [], [], [], [], {}, [], [], []; pairs = {}; ref = None; SW = 72; SH = round(H * SW / W)
    for i, fr in enumerate(frames(f, W, H, fps)):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        small.append(cv2.resize(g, (SW, SH), interpolation=cv2.INTER_AREA))
        if prev is not None:
            d = cv2.absdiff(g, prev); mean.append(d.mean()); share.append((d > 22).mean()); spread.append((cv2.resize((d > 8).astype(np.float32), (6, 8), interpolation=cv2.INTER_AREA) > .15).mean() if share[-1] > .14 else 0)
            if share[-1] > .14: pairs[i] = (prev, g)
        if i % 6 == 0:
            _, fc = det.detect(fr); fc = [] if fc is None else [x for x in fc if x[3] > H * .035]; b = max(fc, key=lambda x: x[2] * x[3]) if len(fc) else None; faces.append((i / fps, None if b is None else [b[0] / W, b[1] / H, b[2] / W, b[3] / H], len(fc)))
        if i % 10 == 0:
            if ref is not None: zoom[i] = (ref, flow(ref, g))
            zoom[i] = (g, zoom[i][1] if i in zoom else None); ref = g
            if i - 10 in zoom: zoom[i - 10] = (None, zoom[i - 10][1])
        if i % 15 == 0:
            m = np.ones((H, W), bool)
            if faces and faces[-1][1]:
                x, y, w, h = faces[-1][1]; m[int(max(0, (y - h * .5) * H)):int((y + h * 2.2) * H), int(max(0, (x - w) * W)):int((x + 2 * w) * W)] = False      # skin and clothes are not the style's colours
            cols.append(cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)[m][::7]); lum.append(float(np.median(g)))
        prev = g
    n = len(mean) + 1; mean, share = map(np.array, (mean, share)); cuts, soft = [], []
    for k in range(len(mean)):                                              # frame k + 1 is new
        near = np.concatenate([mean[max(0, k - 6):k], mean[k + 1:k + 7]]); base = np.median(near) if len(near) else 0; peak = mean[k] >= mean[max(0, k - 2):k + 3].max()
        if peak and mean[k] > 9 and spread[k] > .5 and ((share[k] > .3 and mean[k] > 2.6 * base + 3) or (share[k] > .14 and mean[k] > 12 and mean[k] > 5 * base + 2)): cuts.append(k + 1)      # second case: a jump cut in the same frame, only the person moves. spread: a graphic that pops changes one part (0.35), a cut all of it (0.6 and more)
    k = 0
    while k < len(mean):                                                    # a fade, wipe or fast slide: many changed frames in a row that no cut explains
        j = k
        while j < len(mean) and share[j] > .22: j += 1
        if j - k >= 4 and not any(k - 1 <= c <= j + 1 for c in cuts) and np.abs(small[k].astype(int) - small[min(n - 1, j + 1)]).mean() > 15: soft.append((k + 1, j + 1))
        k = max(j, k + 1)
    run, lvl = 0, max(3, 1.8 * float(np.median(mean)))                      # a cross-fade: little per frame, but the middle frame is the mix of both ends
    for k in range(len(mean) + 1):
        if k < len(mean) and mean[k] > lvl and not any(abs(k + 1 - c) < 2 for c in cuts): run += 1; continue
        if run >= 5:
            A0, M0, B0 = (small[max(0, min(n - 1, x))].astype(int) for x in (k - run, k - run // 2, k)); net = np.abs(A0 - B0).mean()
            if net > 15 and (np.abs(A0 - B0) > 6).mean() > .7 and np.abs(M0 - (A0 + B0) / 2).mean() < .3 * net and not any(a - 3 <= k <= b + 3 for a, b in soft): soft.append((k - run + 1, k + 1))
        run = 0
    soft.sort()
    jump = []
    for c in cuts:
        s = same_shot(*pairs[c]) if c in pairs else None
        if s: jump.append((c / fps, s))
    shots = []; e = [0] + cuts + [n]
    for a, b in zip(e, e[1:]):
        z = [zoom[i][1] for i in sorted(zoom) if a + 10 <= i < b and zoom[i][1]]; need = max(1, int((b - a - 10) / 10 * .5)); s = math.prod(z) if len(z) >= need and b - a >= 25 else None; shots.append({"t0": r2(a / fps), "t1": r2(b / fps), "scale": r2(s, 3), "push_pct_per_s": r2((s - 1) / (len(z) * 10 / fps) * 100) if s else None})
    return {"fps": fps, "n": n, "cuts": [c / fps for c in cuts], "soft": [(a / fps, b / fps) for a, b in soft], "small": np.stack(small), "cutf": cuts, "jump": jump, "shots": shots, "faces": faces, "hsv": np.concatenate(cols), "lum": lum, "W": W, "H": H}

def arrivals(P, off):
    """when something new arrives: parts of the picture that change within 0.2 s and are quiet otherwise. off = the captions' strips [(y0, y1), ...], they change with every word"""
    fps, X = P["fps"], P["small"].astype(np.int16); n, h, w = X.shape; g = max(2, round(.2 * fps)); keep = np.ones(h, bool)
    for a, b in off: keep[max(0, int(a * h)):int(math.ceil(b * h))] = False
    D = np.abs(X[g:] - X[:-g])[:, keep]; D = D[:, :D.shape[1] // 4 * 4, :w // 4 * 4]; D = D.reshape(len(D), D.shape[1] // 4, 4, D.shape[2] // 4, 4).mean((2, 4))              # blocks of 4 x 4
    win, sc = round(1.0 * fps), np.zeros(len(D)); step = 3; Q = D[::step]; k = max(1, win // step)
    usual = np.stack([np.percentile(Q[max(0, i - k):i + k + 1], 40, axis=0) for i in range(len(Q))])                                                                          # what moves there anyway (the speaker, a slow push)
    for i in range(len(D)): sc[i] = ((D[i] > 9) & (D[i] > 3 * usual[min(len(Q) - 1, i // step)] + 5)).mean()
    out = []; Z = X[:, keep]; Z = Z[:, :Z.shape[1] // 4 * 4, :w // 4 * 4]; rows = np.flatnonzero(keep)[:Z.shape[1]][::4] / h; cols = (np.arange(w // 4) * 4 + 2) / w; blk = lambda a: a.reshape(a.shape[0] // 4, 4, a.shape[1] // 4, 4).mean((1, 3)); tf = np.array([t for t, _, _ in P["faces"]]); cache = {}
    for i in np.flatnonzero(sc >= .012):                                                                                                      # keep only what stays where it landed, and is not the person's body or hands
        a, b = min(n - 1, i + g + round(.12 * fps)), min(n - 1, i + g + round(.4 * fps)); stay = blk(np.abs(Z[b] - Z[a]).astype(float)) < 9; bx = P["faces"][int(np.abs(tf - (i + g) / fps).argmin())][1]; m = (D[i] > 9) & (D[i] > 3 * usual[min(len(Q) - 1, i // step)] + 5) & stay
        if bx: x, y, bw, bh = bx; m &= ~((rows[:, None] > y - .5 * bh) & (cols[None] > x - 1.9 * bw) & (cols[None] < x + 2.9 * bw))
        sc[i] = m.mean()
    for i in range(len(sc)):
        lo = sc[max(0, i - g):i].min() if i else 0
        if sc[i] >= .012 and sc[i] >= sc[max(0, i - 3):i + 4].max() and sc[i] > lo + .008 and (not out or i - out[-1] >= g): out.append(i)
    ev = [i + g // 2 for i in out]; ev = [e for e in ev if all(abs(e - c) > g for c in P["cutf"])]; return [e / fps for e in sorted(ev + P["cutf"])]

def arabic(f):
    """Arabic (Darija too): the Arabic model hears it far better than whisper. It gives the text without times, so the pauses come from the sound level"""
    g = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--handy-computer--cohere-transcribe-arabic-*/snapshots/*/*.gguf"))
    if not g: return None
    import transcribe_cpp as t
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768; k = 320
    d = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-6); d = np.convolve(d, np.ones(3) / 3, "same"); on = d > np.percentile(d, 80) - 13; run, gaps = 0, []; i0, i1 = np.argmax(on), len(on) - np.argmax(on[::-1])
    for v in on[i0:i1]:
        if v: gaps += [run * .02] * (run * .02 > .1); run = 0
        else: run += 1
    txt, a, n = [], 0, len(d)
    with t.Model(g[0]) as m, m.session() as ss:
        while a < n:
            b = n if n - a <= 1400 else a + 900 + int(np.argmin(d[a + 900:a + 1400])); txt.append(ss.run(x[a * k:b * k], language="ar").text); a = b          # pieces of 18 to 28 s, cut at the quietest moment
    w = " ".join(txt).split(); talk = (i1 - i0) * .02
    return {"words": len(w), "wpm": round(60 * len(w) / talk), "first_word_s": r2(i0 * .02), "after_last_word_s": r2((len(on) - i1) * .02), "pauses_over_0.3s_per_min": r2(60 * sum(g > .3 for g in gaps) / talk, 1), "longest_pause_s": r2(max(gaps, default=0)), "first_words": " ".join(w[:14]), "last_words": " ".join(w[-10:])}

def words(f, tmp, lang):
    if lang == "ar":
        a = arabic(f)
        if a: return a, None
    c = ["python3", os.path.join(S, "scripts", "transcribe.py"), f, "--out", os.path.join(tmp, "w.json"), "--backend", "mlx", "--mlx-model", os.path.join(G, "models", "whisper-turbo-mlx")] + (["--lang", lang] if lang else [])
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: return None, (r.stderr or r.stdout)[-300:]
    from transcribe import load_words
    w = [x for x in load_words(os.path.join(tmp, "w.json")) if x["w"].strip()]; return w, None

def ocr(paths, lang):
    n = math.ceil(len(paths) / 4) or 1; out = {}
    def one(p):
        r = subprocess.run(["osascript", "-l", "JavaScript", os.path.join(HERE, "ocr.js"), lang] + p, capture_output=True, text=True); return [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    with cf.ThreadPoolExecutor(4) as ex:
        for l in ex.map(one, [paths[i:i + n] for i in range(0, len(paths), n)]):
            for x in l: out[x["img"]] = x["lines"]
    return out

def bands(texts, times):
    """lines of text that keep the same height on screen: captions (the text changes all the time) and titles (it stays)"""
    L = [(t, *l) for t in times for l in texts.get(t, []) if len(l[0].strip()) > 1]; B = []
    for l in sorted(L, key=lambda l: l[3] + l[5] / 2):
        y = l[3] + l[5] / 2
        if B and y - B[-1]["y1"] < .012: B[-1]["y1"] = y; B[-1]["l"].append(l)
        else: B.append({"y1": y, "l": [l]})
    out = []
    for b in B:
        by = collections.defaultdict(list)
        for l in b["l"]: by[l[0]].append(l)
        if len(by) < max(4, .08 * len(times)): continue
        tx = [" ".join(x[1] for x in sorted(v, key=lambda x: x[2])) for _, v in sorted(by.items())]; ch = sum(difflib.SequenceMatcher(None, p.lower(), q.lower()).ratio() < .55 for p, q in zip(tx, tx[1:])) / max(1, len(tx) - 1)
        out.append({"y": r2(med([l[3] + l[5] / 2 for l in b["l"]]), 3), "box_h": r2(med([l[5] for l in b["l"]]), 4), "share": r2(len(by) / len(times)), "changes": r2(ch), "words": r2(st.mean(len(t.split()) for t in tx), 1), "width": r2(med([sum(x[4] for x in v) for v in by.values()])), "examples": list(dict.fromkeys(tx))[:6], "times": sorted(by)})
    return sorted(out, key=lambda b: -b["share"])

def caption_rate(f, I, b, seen):
    """how long one caption stays: the bright (or dark) letters in the caption's strip, frame by frame"""
    h = min(.12, b["box_h"] * 1.5); y = max(0, b["y"] - h / 2); fps = min(30, I["fps"]); w, hh = 320, max(24, round(320 * h * I["h"] / (I["w"] * .9))); F = np.stack(list(frames(f, w, hh, fps, "gray", f"crop=iw*0.9:ih*{h:.4f}:iw*0.05:ih*{y:.4f},")))
    best = None
    for m in (F > 215, F < 38):
        on = m.mean((1, 2)); idx = [min(len(F) - 1, round(t * fps)) for t in seen]
        if med([on[i] for i in idx], 0) < .01: continue
        ch = [0]; ref = 0
        for i in range(1, len(F)):
            a, c = m[i - 1], m[i]; u = (a | c).sum(); iou = (a & c).sum() / u if u > 25 else 1
            if iou < .55 and i - ch[-1] >= 2: ch.append(i)
        ln = [q - p for p, q in zip(ch, ch[1:]) if .01 < m[(p + q) // 2].mean() < .45 and q - p < 2.5 * fps]
        if len(ln) > 5 and (best is None or len(ln) > len(best)): best = ln
    return best and {"median_s": r2(med(best) / fps), "count": len(best)}

def sound(f, W, dur):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; g = lambda p: (re.findall(p, e) or [None])[-1]
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); k = 320; d = 20 * np.log10(np.sqrt((a[:len(a) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-7); t = np.arange(len(d)) * k / 16000
    o = {"lufs": float(g(r"I:\s+(-?[\d.]+) LUFS") or 0), "peak_db": float(g(r"Peak:\s+(-?[\d.]+) dBFS") or 0)}
    if len(d) > 100: o["voice_db"], o["under_voice_db"] = r2(np.percentile(d, 80), 1), r2(np.percentile(d, 5), 1)
    return o

def speech(W, dur):
    if isinstance(W, dict): return W if W["words"] >= 8 else None
    if not W or len(W) < 8: return None
    gaps = [b["a"] - a["b"] for a, b in zip(W, W[1:])]; talk = W[-1]["b"] - W[0]["a"]
    return {"words": len(W), "wpm": round(60 * len(W) / talk), "first_word_s": r2(W[0]["a"]), "after_last_word_s": r2(dur - W[-1]["b"]), "pauses_over_0.3s_per_min": r2(60 * sum(g > .3 for g in gaps) / talk, 1), "longest_pause_s": r2(max(gaps)), "first_words": " ".join(w["w"].strip() for w in W[:14]), "last_words": " ".join(w["w"].strip() for w in W[-10:])}

def colours(P):
    h = P["hsv"].astype(int); H, s, v = h.T; vivid = (s > 150) & (v > 110); out = []; hist = np.bincount(H[vivid] // 6, minlength=30) / max(1, len(h)); used = set()
    for b in np.argsort(-hist):
        if hist[b] < .002 or len(out) == 4: break
        if any(min(abs(b - u), 30 - abs(b - u)) < 2 for u in used): continue
        used.add(b); m = vivid & (H // 6 == b); c = cv2.cvtColor(np.uint8([[np.median(h[m], 0)]]), cv2.COLOR_HSV2RGB)[0, 0]; out.append({"hex": "#%02X%02X%02X" % tuple(c), "share": r2(sum(hist[(b + k) % 30] for k in (-1, 0, 1)), 3)})
    L = P["lum"]; return {"accents": out, "ground": "dark" if med(L) < 60 else "light" if med(L) > 185 else "in between", "median_brightness": round(med(L)), "gray_share": r2(((s < 40) | (v < 40)).mean())}

def sheet(f, ts, out, w=200, cols=10, dur=0):
    ims = []
    def one(t): return t, subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, min(t, dur - .1)):.3f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
    import io
    with cf.ThreadPoolExecutor(4) as ex: ims = [(t, Image.open(io.BytesIO(b)).convert("RGB")) for t, b in ex.map(one, ts) if b]
    if not ims: return
    h = ims[0][1].height; n = math.ceil(len(ims) / cols); sh = Image.new("RGB", (min(cols, len(ims)) * (w + 4), n * (h + 22)), (24, 24, 24)); d = ImageDraw.Draw(sh); fo = ImageFont.load_default(15)
    for i, (t, im) in enumerate(ims): x, y = i % cols * (w + 4), i // cols * (h + 22); sh.paste(im, (x, y + 20)); d.text((x + 4, y + 1), f"{t:.2f}", (255, 214, 0), font=fo)
    sh.save(out, quality=84)

def study(f, out, lang, do_words):
    t0 = time.time(); I = info(f); os.makedirs(out, exist_ok=True)
    if I["dur"] > 600: sys.exit("✗ longer than 10 minutes: cut out the part to study first")
    with tempfile.TemporaryDirectory() as tmp, cf.ThreadPoolExecutor(4) as ex:
        fw = ex.submit(words, f, tmp, lang) if do_words and I["audio"] else None; fp = ex.submit(picture, f, I); q = min(2.0, 220 / I["dur"])
        subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", f"fps={q},scale={540 if I['w'] <= I['h'] else 960}:-2", "-q:v", "4", os.path.join(tmp, "o%05d.jpg")], check=True, stderr=subprocess.DEVNULL); js = sorted(glob.glob(os.path.join(tmp, "o*.jpg"))); at = {j: (i + .5) / q for i, j in enumerate(js)}
        tx = ocr(js, lang or "en"); T = {at[j]: tx.get(j, []) for j in js}; B = bands(T, sorted(T)); caps = [b for b in B if b["changes"] >= .55 and b["words"] <= 7 and b["share"] >= .08]; cap = caps[0] if caps else None; caps = [b for b in caps if b is cap or len(set(b["times"]) & set(cap["times"])) < .25 * len(b["times"])]
        fr = ex.submit(caption_rate, f, I, cap, cap["times"]) if cap else None; P = fp.result(); (W, werr) = fw.result() if fw else (None, None); rate = fr.result() if fr else None; A = sound(f, W, I["dur"]) if I["audio"] else None
    D = I["dur"]; e = [0] + P["cuts"] + [D]; ln = [b - a for a, b in zip(e, e[1:])]; z = [s["push_pct_per_s"] for s in P["shots"] if s["scale"]]; F = P["faces"]; news = arrivals(P, [(b["y"] - b["box_h"] * .8, b["y"] + b["box_h"] * .8) for b in caps]); gap = [b - a for a, b in zip([0] + news, news + [D])]; G3 = []
    for _, y, x, h, n in ((0, b[1] + b[3] / 2, b[0] + b[2] / 2, b[3], 0) for _, b, _ in F if b):                                          # the places where the face usually is
        q = next((q for q in G3 if abs(med([v[0] for v in q[-40:]]) - y) < .07 and abs(med([v[2] for v in q[-40:]]) / h - 1) < .45), None); (q.append if q is not None else lambda v: G3.append([v]))((y, x, h))
    G3 = sorted((q for q in G3 if len(q) >= .06 * len(F)), key=len, reverse=True)
    ins = [s for _, s in P["jump"] if s > 1.07]; outs = [s for _, s in P["jump"] if s < .935]
    if rate and cap: cap = {**cap, "stays_s": rate["median_s"], "counted": rate["count"]}
    R = {"file": os.path.basename(f), "seconds": r2(D, 1), "size": f'{I["w"]}x{I["h"]}', "fps": r2(I["fps"]),
         "cuts": {"count": len(P["cuts"]), "per_min": r2(60 * len(P["cuts"]) / D, 1), "median_shot_s": r2(med(ln)), "longest_shot_s": r2(max(ln)), "first_cut_s": r2(P["cuts"][0]) if P["cuts"] else None, "soft_transitions": len(P["soft"]), "at": [r2(c) for c in P["cuts"]], "soft_at": [r2(a) for a, _ in P["soft"]], "shots": P["shots"]},
         "something_new": {"per_10s": r2(10 * len(news) / D, 1), "median_gap_s": r2(med(gap)), "longest_still_s": r2(max(gap)), "in_first_3s": sum(n < 3 for n in news)},
         "zoom": {"punch_ins": len(ins), "punch_in_size": r2(med(ins)), "at": [[r2(t), r2(s)] for t, s in P["jump"]], "punch_outs": len(outs), "same_size_jump_cuts": len(P["jump"]) - len(ins) - len(outs), "slow_push_pct_per_s": r2(med(z), 2), "shots_with_a_push": f"{sum(abs(x) > .3 for x in z)} of {len(z)}"},
         "face": {"on_screen_pct": round(100 * sum(1 for x in F if x[1]) / len(F)), "places": [{"centre_x": r2(med([v[1] for v in q])), "centre_y": r2(med([v[0] for v in q])), "height_pct": r2(100 * med([v[2] for v in q]), 1), "time_pct": round(100 * len(q) / len(F))} for q in G3], "two_or_more_pct": round(100 * sum(x[2] > 1 for x in F) / len(F))},
         "captions": {**{k: v for k, v in cap.items() if k != "times"}, "also_at": [{"y": b["y"], "box_h": b["box_h"], "share": b["share"]} for b in caps[1:]]} if cap else None, "other_text": [{k: v for k, v in b.items() if k != "times"} for b in B if all(b is not c for c in caps)][:5], "speech": speech(W, D), "speech_error": werr, "sound": A, "colours": colours(P)}
    json.dump(R, open(os.path.join(out, "style.json"), "w"), ensure_ascii=False, indent=1)
    pick = news if len(news) <= 60 else [news[round(i * (len(news) - 1) / 59)] for i in range(60)]; sheet(f, [0] + [min(D - .1, t + .12) for t in pick], os.path.join(out, "sheet.jpg"), dur=D); sheet(f, [i * .25 for i in range(12)], os.path.join(out, "hook.jpg"), 240, 6, D)
    open(os.path.join(out, "REPORT.md"), "w").write(report(R)); print(f"✓ {os.path.relpath(out, G)}  ({time.time() - t0:.0f} s)"); return R

def report(R):
    c, n, z, fa, k, s, a, co = (R[x] for x in ("cuts", "something_new", "zoom", "face", "captions", "speech", "sound", "colours")); px = lambda v: round(v * 1920)
    L = [f"# {R['file']}", f"{R['seconds']} s, {R['size']}, {R['fps']} fps. Measured on this computer; nothing was uploaded.", "", "| what | measured |", "|---|---|",
         f"| Cuts | {c['count']} hard cuts, {c['per_min']} a minute; a shot lasts {c['median_shot_s']} s (median), the longest {c['longest_shot_s']} s; first cut at {c['first_cut_s']} s |", f"| Fades, wipes, slides | {c['soft_transitions']} |",
         f"| Something new on screen | at least {n['per_10s']} times per 10 s, every {n['median_gap_s']} s (median); longest still stretch {n['longest_still_s']} s; {n['in_first_3s']} in the first 3 s |",
         f"| Zooms at a cut | {z['punch_ins']} in" + (f" (x{z['punch_in_size']})" if z["punch_in_size"] else "") + f", {z['punch_outs']} out; {z['same_size_jump_cuts']} jump cuts at the same size |", f"| Slow push of the whole picture | {z['slow_push_pct_per_s'] if z['slow_push_pct_per_s'] is not None else 'not measurable'} % a second (median); {z['shots_with_a_push']} shots move |",
         f"| Face | on screen {fa['on_screen_pct']} % of the time" + "".join(f"; {p['time_pct']} % of the video with the face {p['height_pct']} % high, centre at x {round(100 * p['centre_x'])} % y {round(100 * p['centre_y'])} %" for p in fa["places"][:4]) + f"; two or more people {fa['two_or_more_pct']} % |",
         f"| Captions | " + (f"{k['words']} words at a time" + (f", each stays {k['stays_s']} s" if k.get("stays_s") else "") + f"; centre y {px(k['y'])} of 1920, letters' box {px(k['box_h'])} px high; on screen {round(100 * k['share'])} % of the time" + "".join(f"; also at y {px(b['y'])} ({px(b['box_h'])} px, {round(100 * b['share'])} %)" for b in k["also_at"]) + " |" if k else "none found |")]
    for t in R["other_text"]: L.append(f"| Other text at y {px(t['y'])} | box {px(t['box_h'])} px high, {round(100 * t['share'])} % of the time, {t['words']} words, e.g. {' / '.join(x.replace('|', '/')[:40] for x in t['examples'][:3])} |")
    L.append("| Voice | " + (f"{s['wpm']} words a minute; first word at {s['first_word_s']} s; {s['pauses_over_0.3s_per_min']} pauses over 0.3 s a minute, longest {s['longest_pause_s']} s |" if s else "not measured" + (f" ({R['speech_error']})".replace("\n", " ") if R["speech_error"] else "") + " |"))
    if a: L.append(f"| Sound | {a['lufs']} LUFS, peak {a['peak_db']} dB" + (f"; in the quietest moments the sound is {round(a['voice_db'] - a['under_voice_db'])} dB under the loud ones (over 35: no music; less: music or room sound, listen)" if "voice_db" in a else "") + " |")
    L += [f"| Colours | {co['ground']} ground (brightness {co['median_brightness']} of 255), {round(100 * co['gray_share'])} % black, white or gray; accents " + (", ".join(f"{x['hex']} ({100 * x['share']:.1f} %)" for x in co["accents"]) or "none") + " |", "",
          "Opening words: " + (s["first_words"] if s else "?"), "", "**Not measured, look or listen yourself:** which graphics there are and why, the font's name, how things move in, sound effects, music, transitions' exact type. Use `sheet.jpg` (a frame at every change) and `hook.jpg`.", ""]
    return "\n".join(L)

def ranges(name, RS):
    G2 = lambda R, p: __import__("functools").reduce(lambda d, k: d.get(k) if isinstance(d, dict) else None, p.split("."), R)
    rows = [("length, s", "seconds"), ("cuts a minute", "cuts.per_min"), ("shot length, s (median)", "cuts.median_shot_s"), ("first cut, s", "cuts.first_cut_s"), ("fades, wipes, slides", "cuts.soft_transitions"), ("something new per 10 s", "something_new.per_10s"), ("longest still stretch, s", "something_new.longest_still_s"), ("new things in the first 3 s", "something_new.in_first_3s"),
            ("zoom-ins at a cut", "zoom.punch_ins"), ("size of a zoom-in", "zoom.punch_in_size"), ("slow push of the whole picture, % a second", "zoom.slow_push_pct_per_s"), ("face on screen, %", "face.on_screen_pct"), ("caption words", "captions.words"), ("caption stays, s", "captions.stays_s"), ("caption centre y (0 to 1)", "captions.y"), ("words a minute", "speech.wpm"), ("longest pause, s", "speech.longest_pause_s"), ("loudness, LUFS", "sound.lufs")]
    L = [f"# {name}: what the {len(RS)} videos share", "", "| | low | middle | high | in all? |", "|---|---|---|---|---|"]
    for t, p in rows:
        v = [x for x in (G2(R, p) for R in RS) if x is not None]
        if v: spread = (max(v) - min(v)) / (abs(st.mean(v)) or 1); L.append(f"| {t} | {min(v)} | {r2(med(v), 3)} | {max(v)} | {'missing in ' + str(len(RS) - len(v)) if len(v) < len(RS) else 'steady: part of the style' if spread < .35 else 'varies: follows the content'} |")
    return "\n".join(L + ["", ("With only two videos, 'steady' can be chance: study three or more." if len(RS) < 3 else ""), "", "Accents: " + "; ".join(f"{R['file'][:30]}: " + ", ".join(x["hex"] for x in R["colours"]["accents"][:3]) for R in RS), ""])

if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("name"); A.add_argument("video", nargs="+"); A.add_argument("--lang"); A.add_argument("--no-words", action="store_true"); a = A.parse_args()
    if not re.fullmatch(r"[\w-]+", a.name): sys.exit("✗ the study name may only have letters, digits, - and _")
    for f in a.video:
        if not os.path.isfile(f): sys.exit(f"✗ no such video: {f}" + ("  (give a file: this tool downloads nothing)" if "://" in f else ""))
    base = os.path.join(G, "projects", "_studies", a.name); RS = []; seen = collections.Counter()
    for f in a.video: n = re.sub(r"[^\w-]+", "-", os.path.splitext(os.path.basename(f))[0]).strip("-")[:50] or "video"; seen[n] += 1; RS.append(study(os.path.abspath(f), os.path.join(base, n if seen[n] == 1 else f"{n}-{seen[n]}"), a.lang, not a.no_words))
    if len(RS) > 1: open(os.path.join(base, "RANGES.md"), "w").write(ranges(a.name, RS)); print(f"✓ {os.path.relpath(base, G)}/RANGES.md")
