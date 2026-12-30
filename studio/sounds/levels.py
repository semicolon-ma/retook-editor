"""studio/run 'python3 $STUDIO/sounds/levels.py <project> ...': each sound's loudest 50 ms against the voice around it (rebuilt from the real files and volumes)"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
import where
R = where.PROJECTS; SR = 48000
def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
def pk(x, w=2400):
    c = np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)]); return 10 * np.log10(max((c[w:] - c[:-w]).max() / w, 1e-9)) if len(x) > w else 10 * np.log10(max((x ** 2).sum() / w, 1e-9))
for p in sys.argv[1:]:
    P = os.path.join(R, p); ev = json.load(open(P + "/build/sfx_events.json"))["events"]; v = pcm(P + "/assets/voice.wav"); vp = pk(v); D = {}
    n = int((ev[-1]["t"] + 60) * SR); mix = np.zeros(n)
    for e in ev:
        x = pcm(os.path.join(P, e["src"]))[: int(e["dur"] * SR)] * e["vol"]; a = int(e["t"] * SR); mix[a:a + len(x)] += x; D[e["id"], e["t"]] = pk(x) - vp
    L = sorted(D.items(), key=lambda q: -q[1]); print(f"{p}: {len(ev)} sounds, {len({e['id'] for e in ev})} different | against the voice's peak: loudest {L[0][1]:.1f} dB ({L[0][0][0]} at {L[0][0][1]:.1f} s), median {np.median([q for _, q in L]):.1f}, quietest {L[-1][1]:.1f} dB ({L[-1][0][0]}) | overlapping sounds together {pk(mix) - vp:.1f} dB")
