"""Six full versions of one approved reel, for Instagram Trial Reels: every line is kept, the graphics have another design. Rules and why: TRIALS.md next to this file.

    studio/run 'python3 $STUDIO/tools/trials/trials.py prep   <project>'     picture, voice, words and cut-out for every version, in its own line order
    studio/run 'python3 $STUDIO/tools/trials/trials.py build  <project>'     run trials/<ID>/reel.py (the full versions you wrote) + lint
    studio/slot 'python3 $STUDIO/tools/trials/trials.py render <project>'    render each version, then the approved reel's music on top
    studio/run 'python3 $STUDIO/tools/trials/trials.py check  <project>'     streams, black, silence, loudness, a sheet with the same line under each other, the posting plan
    studio/slot 'python3 $STUDIO/tools/trials/trials.py listen <project>'    Arabic: transcribe every join and look for the words around it
  --only B,C limits a step to some versions.

<project>/trials.json:
  {"master": "finals/R1 - Red Stage (no music).mp4", "name": "R1 - Red Stage",
   "versions": [{"id": "A", "label": "approved", "ui": "as approved", "angle": "...", "control": true},
                {"id": "B", "label": "app windows", "ui": "every graphic is a screen: terminal, browser, settings", "angle": "what the first seconds promise", "caption": "...", "order": [6, 1, 2, 3, 4, 5, 7]}]}
"order" lists ALL line numbers of build/lines.json, the last line last; leave it out to keep the approved order.
Short versions (parts of the talk) only when the user asks for them: "short_ok": true, and per version "open" (a new opening) + "body" (pieces of the approved
render), each a line number or [from, to] in seconds."""
import argparse, itertools, json, os, re, subprocess, sys
FPS, SR = 30, 48000
A = argparse.ArgumentParser(); A.add_argument("step", choices=["prep", "build", "render", "check", "listen"]); A.add_argument("project"); A.add_argument("--only"); A.add_argument("--dry", action="store_true", help="only check the plan"); a = A.parse_args()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
import where
G, S = where.HOME, where.SKILL; P = a.project if os.path.isabs(a.project) else os.path.join(where.PROJECTS, os.path.basename(a.project.rstrip("/")))
J = json.load(open(os.path.join(P, "trials.json"))); LN = {l["line"]: (l["a"], l["b"]) for l in json.load(open(os.path.join(P, "build", "lines.json")))}
MASTER = os.path.join(P, J["master"]); OUT = os.path.join(P, "finals", "trials"); os.makedirs(OUT, exist_ok=True)
sh = lambda *c, **k: subprocess.run([str(x) for x in c], check=True, **k); fr = lambda t: round(t * FPS)
def probe(f, *e): return subprocess.run(["ffprobe", "-v", "error", *e, "-of", "json", f], capture_output=True, text=True, check=True).stdout
def frames(f): return int(json.loads(probe(f, "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets"))["streams"][0]["nb_read_packets"])
END = frames(MASTER); LAST = max(LN)                                                        # the last line runs into the held last frame
def rng(x):
    p, q = LN[x] if isinstance(x, int) else x; q = END if x == LAST else fr(q); return fr(p), q
SHORT = J.get("short_ok", False); V = J["versions"]
for v in V:
    if not SHORT and (v.get("open") or v.get("body")): sys.exit(f"{v['id']}: \"open\" and \"body\" make a short version. The normal way is full videos: use \"order\", or \"short_ok\": true if they asked for short ones")
    if not SHORT and not v.get("control"): v["open"], v["body"] = v.get("order") or sorted(LN), []
new = [v for v in V if not v.get("control")]; pick = set((a.only or "").split(",")) - {""}; todo = [v for v in new if not pick or v["id"] in pick]
D = lambda v: os.path.join(P, "trials", v["id"]); path = lambda v: os.path.join(OUT, f"{J['name']} - {v['id']} {v['label']}.mp4")

# ---- the rules: every version is the full talk with its own graphics (rules() is for the short versions)
def full_rules():
    bad = []; ui = [v.get("ui", "").strip().lower() for v in V]
    for v in V:
        if not v.get("ui"): bad.append(f"{v['id']}: no \"ui\". Say in one sentence how its graphics differ from the others")
        if v.get("control"): continue
        o = v["open"]; gone = [n for n in LN if n not in o]
        if v.get("body") or any(not isinstance(n, int) for n in o): bad.append(f"{v['id']}: \"order\" takes whole line numbers only")
        elif gone or len(o) != len(LN): bad.append(f"{v['id']} is not the full video: " + (f"line {', '.join(map(str, gone))} missing" if gone else "a line is repeated"))
        elif o[-1] != LAST: bad.append(f"{v['id']}: line {LAST} (the ending) must stay last")
    if len(set(ui)) < len(ui): bad.append("two versions have the same graphics design")
    n = len({v["open"][0] if not v.get("control") else min(LN) for v in V})
    if not bad and n < len(V): print(f"note: {len(V)} versions open on only {n} different lines. Move another line to the front where the talk still makes sense")
    return bad
def rules():
    bad = []
    src = lambda v: set(range(END)) if v.get("control") else set(itertools.chain(*(range(*rng(x)) for x in v["open"] + v["body"])))
    first = {v["id"]: 0 if v.get("control") else rng(v["open"][0])[0] for v in V}
    for v in V:
        if not v.get("angle"): bad.append(f"{v['id']}: no angle. If you can't write in one sentence why it exists, drop it")
    if len({v.get("angle") for v in V}) < len(V): bad.append("two versions share an angle")
    for x, y in itertools.combinations(V, 2):
        i, j = x["id"], y["id"]; X, Y = src(x), src(y); o = len(X & Y) / len(X | Y)
        if abs(first[i] - first[j]) < 3 * FPS and set(range(first[i], first[i] + 90)) & set(range(first[j], first[j] + 90)): bad.append(f"{i} and {j} open on the same spoken line")
        if o > .85: bad.append(f"{i} and {j} share {100 * o:.0f} % of their content (limit 85 %)")
    return bad
bad = rules() if SHORT else full_rules()
if bad: sys.exit("THE PLAN BREAKS THE RULE (studio/tools/trials/TRIALS.md):\n  " + "\n  ".join(bad))

miss = [v["id"] for v in new if not os.path.exists(os.path.join(D(v), "reel.py"))]
if a.dry: sys.exit(f"not written yet (trials/<ID>/reel.py): {', '.join(miss)}" if miss else print(f"plan ok: {len(V)} versions" + ("" if len(V) >= 6 else " (the rule is 6; say why there are fewer)")))

def prep(v):
    d = D(v); ol = [rng(x) for x in v["open"]]; ol = ol if SHORT else [*ol[:-1], (ol[-1][0], fr(LN[LAST][1]))]; o = []
    for p, q in ol:                                                                        # lines that follow each other stay one piece: no needless cut
        if o and o[-1][1] == p: o[-1] = (o[-1][0], q)
        else: o.append((p, q))
    [os.makedirs(os.path.join(d, x), exist_ok=True) for x in ("assets", "build")]; at = lambda f: os.path.join(P, "assets", f)
    n = len(o); base = max(0, min(p for p, _ in o) - 5); seek = ["-ss", f"{max(0, base / FPS - .004):.4f}", "-t", f"{(max(q for _, q in o) - base + 5) / FPS:.3f}"]; cut = lambda: ";".join(f"[s{k}]trim=start_frame={p - base}:end_frame={q - base},setpts=PTS-STARTPTS[v{k}]" for k, (p, q) in enumerate(o)); tail = "".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0"
    sp = "[0:v]split=%d%s;" % (n, "".join(f"[s{k}]" for k in range(n)))
    sh("ffmpeg", "-v", "error", "-y", *seek, "-i", at("wide.mp4"), "-filter_complex", sp + cut() + ";" + tail + "[o]", "-map", "[o]", "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", FPS, "-r", FPS,
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", os.path.join(d, "assets", "wide.mp4"))
    af = "[0:a]asplit=%d%s;" % (n, "".join(f"[s{k}]" for k in range(n))) + ";".join(f"[s{k}]atrim={p / FPS:.6f}:{q / FPS:.6f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={(q - p) / FPS - .015:.4f}:d=0.015[v{k}]" for k, (p, q) in enumerate(o))
    sh("ffmpeg", "-v", "error", "-y", "-i", at("voice.wav"), "-filter_complex", af + ";" + "".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[o]", "-map", "[o]", os.path.join(d, "assets", "voice.wav"))
    W = json.load(open(os.path.join(P, "build", "words.cut.json"))); F = json.load(open(os.path.join(P, "build", "face.json"))); T = json.load(open(os.path.join(P, "build", "lines.json"))); w2, l2, f2, t = [], [], [], 0.0
    for k, (p, q) in enumerate(o):
        p, q = p / FPS, q / FPS; ws = [w for w in W if p - .16 <= w["s"] and p < (w["s"] + w["e"]) / 2 < q]
        w2 += [{**w, "s": round(max(0, w["s"] - p) + t, 3), "e": round(min(w["e"], q) - p + t, 3)} for w in ws]
        f2 += [[round(s[0] - p + t, 2), *s[1:]] for s in F["samples"] if p <= s[0] < q]; t += q - p
    t = 0.0
    for n, (p, q) in zip(v["open"], ol):
        p, q = p / FPS, q / FPS; l2.append({"line": n if isinstance(n, int) else len(l2) + 1, "a": round(t, 3), "b": round(t + q - p, 3), "text": " ".join(w["w"] for w in W if p - .16 <= w["s"] and p < (w["s"] + w["e"]) / 2 < q)}); t += q - p
    for f, x in (("words.cut.json", w2), ("lines.json", l2), ("face.json", {**F, "samples": f2})): json.dump(x, open(os.path.join(d, "build", f), "w"), ensure_ascii=False)
    cv = os.path.join(P, "assets", "cut_out.webm"); sig = os.path.join(P, "assets", "cut.json"); mark = os.path.join(d, "assets", "cut.ready")
    if os.path.exists(mark): os.remove(mark)
    have = done(o, sig)                                                                    # seconds of this version where the approved reel already has the speaker without the wall
    if os.path.exists(cv) and have and (not SHORT or sum(b - a for a, b in have) > t - .01):                                               # the approved reel already has these seconds of the speaker without the wall
        sh("ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", *seek, "-i", cv, "-filter_complex", sp + cut() + ";" + tail + ",setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[o]", "-map", "[o]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "12", "-b:v", "0",
           "-deadline", "good", "-cpu-used", "5", "-row-mt", "1", "-threads", "6", "-auto-alt-ref", "0", "-g", "60", "-metadata:s:v:0", "alpha_mode=1", os.path.join(d, "assets", "cut_out.webm")); json.dump(have, open(mark, "w"))
    for f in os.listdir(os.path.join(P, "assets")):
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".svg")) and f != "cut-last.png" and not os.path.lexists(os.path.join(d, "assets", f)): os.symlink(os.path.join("..", "..", "..", "assets", f), os.path.join(d, "assets", f))
    print(f"{v['id']} {v['label']}: {t:.2f} s, cut-out {'ready for ' + ', '.join(f'{x:.2f}-{y:.2f}' for x, y in have) if os.path.exists(mark) else 'made by the build (slow, about 1.2 s a frame)'}"); print("   " + " ".join(f"{w['w']}@{w['s']:.2f}" for w in w2))

def done(o, sig):
    try: r = json.load(open(sig))["ranges"]
    except (OSError, ValueError, KeyError): return []
    out, t = [], 0.0
    for p, q in ((p / FPS, q / FPS) for p, q in o):
        for x, y in r:
            a, b = max(p, x), min(q, y)
            if b - a > .02:
                a, b = round(a - p + t, 3), round(b - p + t, 3)
                if out and a - out[-1][1] < .05: out[-1][1] = b
                else: out.append([a, b])
        t += q - p
    return out

def build(v):
    idx = os.path.join(D(v), "index.html"); own = [os.path.join(D(v), "reel.py"), os.path.join(P, "trials", "common.py"), os.path.join(D(v), "assets", "wide.mp4")]
    if os.path.exists(idx) and all(os.path.getmtime(idx) > os.path.getmtime(x) for x in own if os.path.exists(x)): return print(f"{v['id']}: opening is current")
    r = subprocess.run([sys.executable, "reel.py"], cwd=D(v), capture_output=True, text=True); print(f"== {v['id']}\n" + "\n".join(x[:230] for x in (r.stdout + r.stderr).splitlines()[:9 if not r.returncode else 40]))
    if r.returncode: sys.exit(1)
    l = subprocess.run([os.path.join(S, "scripts", "hf.sh"), "lint"], cwd=D(v), capture_output=True, text=True); print("\n".join(x[:200] for x in (l.stdout + l.stderr).splitlines() if "✗" in x or " error" in x))

def bed():
    """the approved reel's own music: file and the level it has under the voice"""
    m = re.search(r'<audio id="bed"[^>]*>', open(os.path.join(P, "index.html"), encoding="utf-8").read())
    if not m: return None
    pts = [p["v"] for l in json.loads(re.search(r"data-automation='([^']*)'", m.group(0)).group(1))["lanes"] for p in l["points"] if p["v"] > 0]
    return os.path.join(P, re.search(r'src="([^"]*)"', m.group(0)).group(1)), min(pts)

def render(v):
    d = D(v); mp4, pcm = os.path.join(d, "open.mp4"), os.path.join(d, "open.wav"); idx = os.path.join(d, "index.html")
    if not (os.path.exists(mp4) and os.path.exists(pcm) and os.path.getmtime(mp4) > os.path.getmtime(idx)):
        [os.remove(x) for x in (mp4, pcm) if os.path.exists(x)]
        env = {**os.environ, "HYPERFRAMES_FFMPEG_PATH": os.path.join(S, "scripts", "hf_mix_pcm.sh"), "HF_MIX_PCM": pcm}
        with open(os.path.join(d, "render.log"), "w") as lf: r = subprocess.run([os.path.join(S, "scripts", "hf.sh"), "render", "--quality", "delivery", "--workers", "5", "--sdr", "--quiet", "-o", mp4, "."], cwd=d, env=env, stdout=lf, stderr=subprocess.STDOUT)
        if r.returncode or not os.path.exists(pcm): sys.exit(f"{v['id']}: it did not render, see {d}/render.log")
    sig = json.dumps([v["open"], v["body"], [os.path.getmtime(x) for x in (mp4, pcm, MASTER)], bed()]); sf = os.path.join(d, "joined.json")
    if os.path.exists(path(v)) and os.path.exists(sf) and open(sf).read() == sig: return print(f"{v['id']} {v['label']}: is current", flush=True)
    n0 = sum(q - p for p, q in (rng(x) for x in v["open"])) if SHORT else frames(mp4); B = [rng(x) for x in v["body"]]; k = len(B); total = n0 + sum(q - p for p, q in B); f = []
    f.append(f"[0:v]trim=end_frame={n0},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v0];[1:a]aresample={SR},aformat=channel_layouts=stereo,atrim=end={n0 / FPS:.6f},afade=t=out:st={n0 / FPS - .015:.4f}:d=0.015[a0]")
    if k: f.append(f"[2:v]split={k}" + "".join(f"[s{i}]" for i in range(k)) + f";[2:a]aresample={SR},aformat=channel_layouts=stereo,asplit={k}" + "".join(f"[t{i}]" for i in range(k)))
    for i, (p, q) in enumerate(B):
        f.append(f"[s{i}]trim=start_frame={p}:end_frame={q},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{i + 1}];[t{i}]atrim={p / FPS:.6f}:{q / FPS:.6f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={(q - p) / FPS - .015:.4f}:d=0.015[a{i + 1}]")
    f.append("".join(f"[v{i}][a{i}]" for i in range(k + 1)) + f"concat=n={k + 1}:v=1:a=1[v][m]"); T = total / FPS; m = bed(); inp = ["-i", mp4, "-i", pcm, "-i", MASTER]
    if m: inp += ["-stream_loop", "-1", "-i", m[0]]; f.append(f"[3:a]aresample={SR},aformat=channel_layouts=stereo,atrim=end={T:.6f},volume={m[1]},afade=t=in:d=0.6,afade=t=out:st={T - .86:.3f}:d=0.86[b];[m][b]amix=inputs=2:normalize=0:duration=first[x]")
    else: f.append("[m]anull[x]")
    out = path(v); sh("ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[x]", "-r", FPS, "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "20M", "-bufsize", "40M", "-profile:v", "high", "-level", "4.2", "-g", "60", "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-ar", SR, "-t", f"{T:.6f}", "-movflags", "+faststart", out + ".part.mp4"); os.replace(out + ".part.mp4", out); open(sf, "w").write(sig)
    print(f"{v['id']} {v['label']}: {T:.1f} s -> {out}", flush=True)

def check():
    import shutil
    ctl = next(v for v in V if v.get("control")); src = MASTER.replace(" (no music)", "")
    if not os.path.exists(path(ctl)) or os.path.getmtime(path(ctl)) < os.path.getmtime(src): shutil.copy2(src, path(ctl))
    ok = True; strips = []
    for v in V:
        f = path(v)
        if not os.path.exists(f): print(f"✗ {v['id']}: missing"); ok = False; continue
        want = END if v.get("control") or not SHORT else sum(q - p for p, q in (rng(x) for x in v["open"] + v["body"])); got = frames(f)
        j = json.loads(probe(f, "-show_entries", "stream=codec_type,width,height,duration")); s = {x["codec_type"]: x for x in j["streams"]}; dv = abs(float(s["video"]["duration"]) - float(s["audio"]["duration"]))
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vf", "blackdetect=d=0.05:pix_th=0.02", "-af", "ebur128=peak=true:framelog=quiet,silencedetect=n=-45dB:d=0.7", "-f", "null", "-"], capture_output=True, text=True).stderr
        I, pk = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1], re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1]
        w = ([f"{got} frames, expected {want}"] if abs(got - want) > (0 if SHORT or v.get("control") else 3) else []) + (["sound and picture differ by %.3f s" % dv] if dv > .05 else []) + (["black picture"] if "black_start" in e else []) + (["a silence"] if "silence_start" in e else []) + ([f"peak {pk}"] if float(pk) > -.5 else [])
        ok &= not w; print(f"{'✗' if w else '✓'} {v['id']} {v['label']}: {got / FPS:.1f} s, {I} LUFS, peak {pk} dB, {os.path.getsize(f) / 2**20:.0f} MB {'; '.join(w)}"); st = os.path.join(P, "build", f"trial-{v['id']}.jpg"); strips.append(st)
        if not SHORT:                                                                     # one column per line, so every version shows the same words
            at, x = [], 0
            for n in v.get("open") or sorted(LN): at.append((n, x + round((LN[n][1] - LN[n][0]) * FPS * .6))); x += rng(n)[1] - rng(n)[0]
            sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "select='" + "+".join(f"eq(n\\,{y})" for _, y in at) + f"',scale=170:-2,tile={len(at)}x1", "-frames:v", "1", "-update", "1", st + ".t.jpg"); w0 = 170; ix = sorted(range(len(at)), key=lambda i: at[i][0])
            sh("ffmpeg", "-v", "error", "-y", "-i", st + ".t.jpg", "-filter_complex", f"split={len(ix)}" + "".join(f"[s{i}]" for i in range(len(ix))) + ";" + ";".join(f"[s{i}]crop={w0}:ih:{i * w0}:0[c{i}]" for i in range(len(ix))) + ";" + "".join(f"[c{i}]" for i in ix) + f"hstack=inputs={len(ix)}", "-update", "1", st); os.remove(st + ".t.jpg"); continue
        N = 12; sel = "+".join(f"eq(n\\,{x})" for x in [0, 20, 45, 75] + [round(75 + (got - 80) * i / (N - 4)) for i in range(1, N - 3)]); sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"select='{sel}',scale=200:-2,tile={N}x1", "-frames:v", "1", "-update", "1", st)
    sh("ffmpeg", "-v", "error", "-y", *itertools.chain(*(("-i", x) for x in strips)), "-filter_complex", f"vstack=inputs={len(strips)}", "-update", "1", os.path.join(P, "build", "trials.jpg")); plan(); print("sheet: build/trials.jpg | plan: finals/trials/POSTING.md"); sys.exit(0 if ok else 1)

def listen():
    """each piece is transcribed together with the next one; the two words before and after every join must be in there"""
    import glob, difflib, numpy as np, transcribe_cpp as t
    g = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--handy-computer--cohere-transcribe-arabic-*/snapshots/*/*.gguf"))
    if not g: sys.exit("no Arabic speech model here: transcribe the versions another way")
    N = lambda w: re.sub(r"[\u064b-\u0652\u0640]", "", re.sub("[إأآ]", "ا", w).replace("ة", "ه").replace("ى", "ي")).strip(".,،؟?!").lower(); W = json.load(open(os.path.join(P, "build", "words.cut.json"))); bad = 0
    with t.Model(g[0]) as m, m.session() as ss:
        for v in todo:
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path(v), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
            R = [rng(y) for y in v["open"] + v["body"]]; at = [0]; [at.append(at[-1] + q - p) for p, q in R]; T = [[w["w"] for w in W if p / FPS - .16 <= w["s"] and p / FPS < (w["s"] + w["e"]) / 2 < q / FPS] for p, q in R]; miss = []; txt = []
            for i in range(len(R) - 1):
                h = ss.run(x[round(at[i] / FPS * 16000):round(at[i + 2] / FPS * 16000)], language="ar").text; H = [N(y) for y in h.split()]; txt.append(h)
                for y in [w for w in T[i][-2:] + T[i + 1][:2] if not re.search(r"[0-9]", w)]:                # digits are written out in words
                    if not any(difflib.SequenceMatcher(None, N(y), z).ratio() >= .6 for z in H): miss.append(f"{y} at {at[i + 1] / FPS:.1f} s")
            bad += bool(miss); print(f"{'?' if miss else '✓'} {v['id']} {v['label']}: {len(R) - 1} joins" + (", not heard: " + ", ".join(miss) if miss else ", every word around them heard"))
            if miss: print("   " + "\n   ".join(txt))
    print("a '?' can be the transcriber: compare with the same line in the approved reel" if bad else "")

def plan():
    o = J.get("order") or [v["id"] for v in new] + [v["id"] for v in V if v.get("control")]; by = {v["id"]: v for v in V}; L = [f"# Trial plan: {J['name']}", "", "One a day, at the same hour. Auto-share stays off. Read each one after 72 hours.", "", "| day | file | graphics | opening | post caption |", "|---|---|---|---|---|"]
    L += [f"| {n} | {by[i]['id']} {by[i]['label']} | {by[i].get('ui', '')} | {by[i].get('angle', '')} | {by[i].get('caption', '')} |" for n, i in enumerate(o, 1)]
    L += ["", "**Stop the series** if Instagram says a trial looks like something you've shared before, or refuses a trial. Don't retry.", "", "**Pick the winner:** the lowest skip rate, if its average watch time is not worse; sends per reach decides a tie. Under about 500 views per version, don't decide. Compare trials only with trials.",
          "", "**Publish the winner** from the trial itself: View insights > Share to everyone. Don't upload it again.", ""]
    open(os.path.join(OUT, "POSTING.md"), "w").write("\n".join(L))

if a.step == "check": check()
if a.step == "listen": listen(); sys.exit()
if a.step == "prep":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: list(ex.map(prep, todo))
for v in todo if a.step != "prep" else []: {"build": build, "render": render}[a.step](v)
