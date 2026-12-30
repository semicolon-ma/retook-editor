"""Longer (or shorter) pauses between the lines, without recording again: the same takes, only the silence between them changes.

    studio/run 'python3 $STUDIO/styles/mascot/pauses.py <project>'

Write the new "gap" (seconds of silence after a line) in script.json first. Rewrites assets/voice.wav, assets/blank.mp4, build/lines.json, build/words.cut.json."""
import json, os, subprocess as sp, sys
import numpy as np
sys.path.insert(0, os.path.join(os.environ.get("STUDIO") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", ".."), "kit")); import where  # noqa: E402
P = os.path.abspath(where.project(sys.argv[1])); J = lambda n: os.path.join(P, "build", n); V = os.path.join(P, "assets", "voice.wav"); SR = 48000
S, L, W = json.load(open(os.path.join(P, "script.json"))), json.load(open(J("lines.json"))), json.load(open(J("words.cut.json")))
a = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", V, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); out, add, cut, by = [], 0.0, 0, []
for n, (s, l) in enumerate(zip(S["lines"], L)):
    by.append(add); last = n + 1 == len(L); now = (len(a) / SR if last else L[n + 1]["a"]) - l["b"]; d = 0 if last else s["gap"] - now; m = int((l["b"] + now / 2) * SR)
    if last: out.append(a[cut:]); break
    if d < 0: k = int(-d * SR / 2); out.append(a[cut:m - k]); cut = m + k
    else: out += [a[cut:m], np.zeros(int(d * SR), np.float32)]; cut = m
    q = a[max(0, m - 1200):m + 1200]; print(f"line {n+1}: pause {now:.2f} -> {now + d:.2f} s, loudest sample at the cut {np.abs(q).max():.4f}"); add += d
for w in W:
    n = max(i for i, l in enumerate(L) if w["s"] >= l["a"] - .02); w["s"], w["e"] = round(w["s"] + by[n], 3), round(w["e"] + by[n], 3)
for l, b in zip(L, by): l["a"], l["b"] = round(l["a"] + b, 3), round(l["b"] + b, 3)
v = np.concatenate(out); sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", V], input=v.tobytes(), check=True)
sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xECEFE6:s=108x192:r=30:d={len(v) / SR + .1:.3f}", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", os.path.join(P, "assets", "blank.mp4")], check=True)
json.dump(L, open(J("lines.json"), "w"), ensure_ascii=False, indent=1); json.dump(W, open(J("words.cut.json"), "w"), ensure_ascii=False); print(f"voice {len(v) / SR:.2f} s"); [print(f"  {l['a']:5.2f}-{l['b']:5.2f}  {l['text']}") for l in L]
