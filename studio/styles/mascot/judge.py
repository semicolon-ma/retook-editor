"""The sheets and the numbers to judge a preview by. About 10 seconds.
    studio/run 'python3 $STUDIO/styles/mascot/judge.py <project>'                    the preview in finals/; or: judge.py <project> <video.mp4> <folder for the sheets>
-> projects/<project>/build/judge/: changes-*.jpg (each change of picture, 12 moments), words-*.jpg (each marked word: before, on it, after), all-*.jpg (the whole video, 4 moments a second), script.txt
Then give JUDGE.md to somebody who has not seen the reel being made. The limits come from a reel that was liked, and from what was wrong in its first version."""
import glob, json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
FPS, W, H = 30, 270, 480
STEP = (-3, -1, 0, 1, 2, 4, 6, 8, 11, 14, 18, 24)                                             # frames around a change
LIMIT = {"drawn": 5.0, "jump": 32.0, "word": 2.0, "still": (18, 45), "busy": 18, "mean": 3.4}   # least drawn after a change (%), most that jumps in one frame (%), least that changes on a marked word (%), time at rest (%), frames where over 6 % moves (%), average change (%)


def main(name, video=None, out=None):
    if not os.path.isabs(name): sys.path.insert(0, os.path.join(os.environ.get("STUDIO") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", ".."), "kit")); import where; name = where.project(name)
    P = name; q = json.load(open(f"{P}/build/pictures.json"))
    video = video or max(glob.glob(f"{P}/finals/*(preview).mp4"), key=os.path.getmtime); out = out or f"{P}/build/judge"; os.makedirs(out, exist_ok=True); [os.remove(x) for x in glob.glob(f"{out}/*.jpg")]
    if not glob.glob(f"{P}/finals/*") and not video: raise SystemExit("no preview yet")
    a = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3); n = len(a)
    g = a[:, 158:352, 30:240].astype(np.int16); diff = lambda i, j, k: float((np.abs(g[i] - g[j]).max(-1) > k).mean() * 100)
    with ThreadPoolExecutor(4) as ex: d24, d12 = (np.array([0] + list(ex.map(lambda i: diff(i, i - 1, k), range(1, n)))) for k in (24, 12))
    ink = (g.min(-1) < 215).mean((1, 2)) * 100; bad = []; fr = lambda t: min(n - 1, max(0, round(t * FPS)))
    print(f"{os.path.basename(video)}: {n / FPS:.1f} s\n\nchange          biggest jump in one frame   least drawn in the .5 s after")
    ch = [(f"{x[0]}-{y[0]}", y[1]) for x, y in zip(q["pictures"], q["pictures"][1:])]
    for k, t in ch:
        i = fr(t); j, e = d24[max(0, i - 3):i + 18].max(), ink[max(0, i - 2):i + 15].min(); note = ("  EMPTY" if e < LIMIT["drawn"] else "") + ("  A CUT" if j > LIMIT["jump"] else ""); print(f"{k:5} {t:6.2f} s   {j:12.1f} %   {e:22.1f} %{note}")
        if note: bad.append(f"{k} at {t:.2f} s:{note}")
    inside = []                                                                               # one thing takes the place of another inside a picture: the same questions
    for t in q.get("phrases", []):
        if any(abs(t - u) < .5 for _, u in ch) or t < .5: continue
        i = fr(t); s_ = slice(max(0, i - 3), min(n, i + 27)); j, e = d24[s_].max(), ink[s_].min()
        if e < LIMIT["drawn"] or j > 10: m = max(0, (s_.start + int(ink[s_].argmin())) - 8) if e < LIMIT["drawn"] else i; inside.append(("in " + [x for x, a_, _ in q["pictures"] if a_ <= t][-1], m / FPS)); print(f"{inside[-1][0]:5} {t:6.2f} s   {j:12.1f} %   {e:22.1f} %" + ("  EMPTY" if e < LIMIT["drawn"] else ""))
        if e < LIMIT["drawn"]: bad.append(f"inside {inside[-1][0][3:]} after {t:.2f} s:  EMPTY, one thing goes before the other is there")
    print("\nmarked word                    what changes in the picture from just before to just after")
    for t0, t1, w, end in q["marks"]:
        i, j = fr(t0 - .3), min(fr(t1 + .3), fr(end) - 1); c = max(diff(m, i, 24) for m in range(i, j + 1)); note = "  TOO SMALL TO SEE" if c < LIMIT["word"] else ""; print(f"{t0:6.2f} s  {w[:22]:22} {c:6.1f} %{note}")
        if note: bad.append(f"[{w}] at {t0:.2f} s:{note}")
    runs, s = [], None
    for i, r in enumerate(list(d24 < .15) + [False]):
        if r and s is None: s = i
        if not r and s is not None: runs.append(i - s); s = None
    still, busy, mean = sum(r for r in runs if r >= 5) / n * 100, (d12 > 6).mean() * 100, d12.mean()
    for what, v, ok, tip in (("time at rest", still, LIMIT["still"][0] <= still <= LIMIT["still"][1], "about a third is right"), ("frames where a lot moves", busy, busy <= LIMIT["busy"], "take a movement out"), ("average change", mean, mean <= LIMIT["mean"], "smaller or fewer movements")):
        print(f"{what:26} {v:5.1f} %" + ("" if ok else f"  LOOK: {tip}")); bad += [] if ok else [f"{what} {v:.0f} %: {tip}"]

    def sheet(rows, cols, w, crop, path):
        """rows of (frame, text)"""
        h = round((crop[1] - crop[0]) * w / W); o = Image.new("RGB", (cols * (w + 4), len(rows) * (h + 4)), "#333")
        for r, row in enumerate(rows):
            for c, (i, t) in enumerate(row): im = Image.fromarray(a[i][crop[0]:crop[1]]).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 3), t, fill="#c00"); o.paste(im, (c * (w + 4), r * (h + 4)))
        o.save(path, quality=88)
    R = [[(min(n - 1, max(0, fr(t) + s)), f"{k} {(fr(t) + s) / FPS:.2f}") for s in STEP] for k, t in sorted(ch + inside, key=lambda x: x[1])]
    for i in range(0, len(R), 5): sheet(R[i:i + 5], 12, 212, (70, 380), f"{out}/changes-{i // 5 + 1}.jpg")
    R = [[(fr(t), f"[{w[:14]}] {t:.2f}") for t in (t0 - .3, t0 + .1, (t0 + t1) / 2 + .1, min(t1 + .3, end - .04))] for t0, t1, w, end in q["marks"]]; R = [R[i] + (R[i + 1] if i + 1 < len(R) else []) for i in range(0, len(R), 2)]
    for i in range(0, len(R), 4): sheet(R[i:i + 4], 8, W, (70, 380), f"{out}/words-{i // 4 + 1}.jpg")
    F = [(i, f"{i / FPS:.2f}") for i in (round(k * FPS / 4) for k in range(int(n / FPS * 4))) if i < n]
    for i in range(0, len(F), 48): sheet([F[k:k + 12] for k in range(i, min(i + 48, len(F)), 12)], 12, 212, (56, 424), f"{out}/all-{i // 48 + 1}.jpg")
    open(f"{out}/script.txt", "w").write("What the voice says, with its times in seconds:\n" + "\n".join(f"{x:6.2f}-{y:.2f}  {t}" for x, y, t in q["said"]) + "\n\nWords with the yellow marker: " + ", ".join(f"{w} ({x:.2f})" for x, _, w, _ in q["marks"]) + "\nThe picture changes at: " + ", ".join(f"{t:.2f}" for _, t in ch) + "\n")
    print(f"\n{'TO LOOK AT: ' + str(len(bad)) if bad else 'the numbers are fine; they do not say that it is good'}" + "".join("\n  " + x for x in bad) + f"\nsheets: {out}/changes-*.jpg, words-*.jpg, all-*.jpg")


if __name__ == "__main__": main(*sys.argv[1:4])
