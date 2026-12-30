#!/usr/bin/env python3
"""Extra motion-graphics sounds, downloaded to your private folder:  studio/run 'python3 $STUDIO/sounds/get.py [--force]'

mk:<id>  Mixkit, Sound Effects Free License (social posts, ads, commercial videos: yes; sharing the sound files themselves: no)
fs:<id>  Freesound, only sounds whose own page says Creative Commons 0 (public domain); the page is checked on every download
lib:<id> a sound already in the skill's library that joins the family
Each file is trimmed, brought to 48 kHz stereo and -1 dBFS, and measured:  hit = seconds from its start to its loudest moment (so the
sound can land ON the movement), trim_db = small correction that makes all versions in a family equally loud.
"""
import concurrent.futures as cf, html, json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
import where
D = os.path.join(where.HOME, "sounds"); F = os.path.join(D, "files"); SR = 48000; os.makedirs(F, exist_ok=True)
LIB = os.path.join(where.SKILL, "library", "sfx"); UA = "Mozilla/5.0"
# family: (role, what it is for, longest seconds, sources).  src@a-b keeps seconds a..b;  src*n cuts n separate strokes out of one recording
KIT = {
 "whoosh-soft": ("whoosh", "small text or card slides in", .9, "mk:175 mk:1461 mk:1464 mk:168 lib:whoosh-2"),
 "whoosh-fast": ("whoosh", "a quick move, a cut to a card", .9, "mk:1469 mk:3115 mk:1471 mk:174 mk:164 mk:2637 lib:whoosh-1 lib:whoosh-3"),
 "whoosh-big": ("whoosh", "a full-screen change, a title", 1.5, "mk:1468 mk:1481 mk:2608 mk:1465 mk:1473 lib:whoosh-cine"),
 "zoom": ("whoosh", "punch-in, the window grows or shrinks", 1.0, "mk:2618 mk:2619 mk:2622 mk:2627 mk:772"),
 "swipe": ("ui", "a phone screen or a list row slides", .8, "mk:3120 fs:786514 fs:877976 fs:878248"),
 "pop": ("ui", "a word, chip or icon appears", .5, "mk:2358 mk:2356 mk:2359 mk:3005 mk:2357 lib:pop-1 lib:pop-2 lib:pop-3"),
 "click": ("ui", "a button, a selection, a row", .5, "mk:1109 mk:2568 mk:2577 mk:2573 mk:2580 mk:3124 lib:click-1"),
 "mouse": ("ui", "a cursor clicks", .25, "fs:640020 fs:671105 fs:773604 fs:506839"),
 "tick": ("ui", "a step, a counter, a progress bar", .3, "fs:683048 fs:490276 fs:138096 fs:138097 lib:tick-1"),
 "key": ("ui", "one key press", .4, "mk:2533 mk:2541 mk:2542 mk:2534 fs:380137"),
 "typing": ("ui", "text types itself", 1.6, "mk:1393 mk:2535 mk:2537 mk:1376 lib:typing-1 lib:tech-keyboard-burst"),
 "notify": ("ui", "a notification or message arrives", 1.4, "mk:951 mk:2867 mk:911 mk:2866 lib:tech-notification-2 lib:ding-1"),
 "panel": ("ui", "a panel or menu opens or closes", 1.2, "mk:2574 mk:2578 mk:2575 mk:2576 fs:878249"),
 "success": ("ui", "done, correct, saved", 1.4, "mk:2039 mk:952 mk:3116 lib:tech-ui-confirm"),
 "error": ("ui", "wrong, rejected", 1.0, "mk:946 mk:955 lib:tech-ui-error"),
 "paper": ("foley", "a sheet slides, a page turns", 1.0, "mk:1530 mk:1104 mk:2380 mk:1105 mk:2384 mk:2386 fs:147285 fs:147286 fs:147283 lib:paper-flip"),
 "crumple": ("foley", "paper crumpled", 1.0, "mk:2996 mk:2389 mk:2382"),
 "tear": ("foley", "paper torn", .9, "fs:676626 fs:343098 fs:568966"),
 "marker": ("foley", "marker or pencil draws", 1.0, "mk:2376 mk:2367 mk:3196 mk:3011 fs:153143*4 fs:335956*3 lib:marker-scribble lib:pencil-write"),
 "stamp": ("impact", "a stamp or label lands", .8, "fs:470710 fs:814249*3 fs:683031 lib:wood-hit"),
 "camera": ("ui", "a photo, a freeze", .8, "mk:1133 mk:1432 mk:1434 mk:1438 lib:shutter-1"),
 "focus": ("ui", "the lens searches, a detail is framed", 1.0, "mk:1436 mk:1439"),
 "impact": ("impact", "a big word or card lands", 1.6, "mk:2180 mk:563 mk:2655 mk:3057 lib:impact-1 lib:impact-2"),
 "bass": ("impact", "weight under an impact", 1.8, "mk:2299 mk:2303 fs:802130 fs:554331 fs:449696"),
 "riser": ("whoosh", "tension that ends on the reveal", 3.0, "fs:859482 fs:877966 fs:774635 fs:760190 fs:867126 lib:riser-1 lib:riser-short lib:swell-short"),
 "shimmer": ("ui", "the good idea, a highlight", 1.8, "mk:871 mk:867 mk:3083 mk:3060 mk:2633 fs:879797 fs:878247"),
 "glitch": ("ui", "digital error, AI goes wrong", .9, "mk:1030 mk:2946 mk:1022 mk:1457 lib:tech-glitch-1 lib:tech-glitch-2"),
 "rewind": ("ui", "stop, go back", 1.2, "fs:881747 fs:842582 mk:1093"),
 "data": ("ui", "AI is thinking, numbers run", 1.8, "mk:3122 fs:883498 fs:511418 fs:416777"),
 "money": ("ui", "price, sale", 1.4, "fs:728224 fs:878619 lib:kaching-1"),
}
def curl(u, out=None):
    r = subprocess.run(["curl", "-sfL", "-m", "40", "--retry", "2", "-A", UA, u] + (["-o", out] if out else []), capture_output=True)
    if r.returncode: raise RuntimeError(f"download failed ({r.returncode}) {u}")
    return r.stdout.decode("utf8", "replace")
def pcm(path):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def env(x, w):
    p = (x ** 2).mean(1); c = np.concatenate([[0], np.cumsum(p)]); n = int(w * SR)
    return np.sqrt(np.maximum(c[n:] - c[:-n], 0) / n) if len(p) > n else np.array([np.sqrt(p.mean())])
def trim(x, longest):
    a = np.abs(x).max(1); pk = a.max(); on = np.where(a > pk * .012)[0]; x = x[max(0, on[0] - 48): on[-1] + 480]
    n = int(longest * SR); cut = len(x) > n; x = x[:n]; f = int(min(.35 if cut else .02, len(x) / SR / 3) * SR)
    x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; x[:48] *= np.linspace(0, 1, 48)[:, None][:len(x[:48])]
    return x * (10 ** (-1 / 20) / np.abs(x).max())
def strokes(x, n, longest):
    e = env(x, .02); thr = max(np.percentile(e, 25) * 2.5, e.max() * .08); on = e > thr; seg, s, last = [], None, 0
    for i in range(0, len(on), 240):
        if on[i]: s = i if s is None else s; last = i
        elif s is not None and i - last > .07 * SR: seg.append((s, last)); s = None
    if s is not None: seg.append((s, last))
    seg = [(a, min(b + 960, a + int(longest * SR))) for a, b in seg if b - a > .12 * SR] or [(int(k * longest * SR), int((k + 1) * longest * SR)) for k in range(n)]
    seg = sorted(sorted(seg, key=lambda q: -float((x[q[0]:q[1]] ** 2).sum()))[:n]); return [x[a:b].copy() for a, b in seg if b - a > 2400 and len(x[a:b])]
def write(x, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", dst], input=x.astype(np.float32).tobytes(), check=True)
def get(job):
    fam, src, longest = job; m = re.match(r"(mk|fs):(\d+)(?:@([\d.]+)-([\d.]+))?(?:\*(\d+))?$", src); kind, i = m[1], m[2]; raw = os.path.join(D, "raw", f"{kind}{i}.mp3")
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    if kind == "mk":
        if not os.path.exists(raw): curl(f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3", raw)
        info = {"source": f"https://mixkit.co/free-sound-effects/ #{i}", "licence": "Mixkit Sound Effects Free License (commercial OK, no redistribution of the file itself)"}
    else:
        meta = raw + ".json"
        if not (os.path.exists(raw) and os.path.exists(meta)):
            r = curl(f"https://freesound.org/s/{i}/")
            if not re.search(r"creativecommons\.org/publicdomain/zero/1\.0", r): raise RuntimeError("its page does not say CC0")
            mp3 = re.search(r'data-mp3="([^"]+)"', r)[1].replace("-lq.mp3", "-hq.mp3")
            t = html.unescape(re.search(r'<meta property="og:title" content="([^"]*)"', r)[1]); d = re.search(r'<meta (?:property="og:|name=")description" content="([^"]*)"', r)
            u = re.search(r'freesound\.org/people/([^/"]+)/sounds/' + i, r); curl(mp3, raw)
            json.dump({"title": t, "by": u[1] if u else "?", "about": html.unescape(d[1])[:300] if d else ""}, open(meta, "w"), ensure_ascii=False)
        info = {"source": f"https://freesound.org/s/{i}/", "licence": "CC0 1.0 (public domain)", **json.load(open(meta))}
    x = pcm(raw)
    if m[3]: x = x[int(float(m[3]) * SR): int(float(m[4]) * SR)]
    parts = strokes(x, int(m[5]), longest) if m[5] else [x]
    return fam, src, [trim(p, longest) for p in parts], info
def measure(x):
    e = env(x, .02); X = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    return {"duration": round(len(x) / SR, 3), "hit": round((int(np.argmax(e)) + .01 * SR) / SR, 3), "loud": round(float(20 * np.log10(env(x, .05).max() + 1e-9)), 1), "phone": round(float(X[f > 200].sum() / X.sum()), 2)}
def main():
    libman = json.load(open(os.path.join(LIB, "manifest.json"))); jobs = [(f, s, l) for f, (_, _, l, ss) in KIT.items() for s in ss.split() if not s.startswith("lib:")]
    man, bad = {}, []
    for f in os.listdir(F): os.remove(os.path.join(F, f))                 # our own cut files; the downloads stay in raw/
    for f in os.listdir(LIB):
        if f.startswith('x-') and os.path.islink(os.path.join(LIB, f)): os.remove(os.path.join(LIB, f))
    with cf.ThreadPoolExecutor(6) as ex:
        fut = [(j, ex.submit(get, j)) for j in jobs]; res = []
        for j, q in fut:
            try: res.append(q.result())
            except Exception as e: bad.append(f"{j[0]} {j[1]}: {e}")
    fams = {}
    for fam, src, parts, info in res:
        for x in parts:
            if KIT[fam][0] in ("ui", "foley") and measure(x)["phone"] < .2: continue   # a phone speaker would not play it
            sid = f"x-{fam}-{len(fams.setdefault(fam, [])) + 1}"; write(x, os.path.join(F, sid + ".wav")); fams[fam].append(sid)
            man[sid] = {"file": sid + ".wav", "role": KIT[fam][0], "family": fam, "tags": [KIT[fam][1]], "peak_db": -1.0, "licensed": True, **measure(x), **info}
            ln = os.path.join(LIB, sid + ".wav")                      # a link, so the skill's builders find the file (git ignores *.wav there)
            if os.path.lexists(ln): os.remove(ln)
            os.symlink(os.path.join(F, sid + ".wav"), ln)
    for fam, (role, use, l, ss) in KIT.items():
        for s in ss.split():
            if s.startswith("lib:"):
                k = s[4:]
                if k not in libman: bad.append(f"{fam} {s}: not in the library"); continue
                man[k] = {**libman[k], "role": role, "family": fam, **measure(pcm(os.path.join(LIB, libman[k]["file"]))), "from": "library"}; fams.setdefault(fam, []).append(k)
    for fam, ids in fams.items():
        mid = float(np.median([man[i]["loud"] for i in ids]))
        for i in ids: man[i]["trim_db"] = round(max(-6.0, min(4.0, mid - man[i]["loud"])), 1)
    json.dump({"families": {f: {"role": KIT[f][0], "use": KIT[f][1], "ids": ids} for f, ids in fams.items()}, "sounds": man}, open(os.path.join(D, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    new = [i for i in man if i.startswith("x-")]; print(f"{len(new)} new sounds, {len(man)} in {len(fams)} families"); print("\n".join("SKIPPED " + b for b in bad))
if __name__ == "__main__": main()
