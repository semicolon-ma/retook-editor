#!/usr/bin/env python3
"""Build one project, lint it, snapshot every beat in two parallel halves and stack the strips on one sheet.
    studio/look <project name> [beat ids, comma separated]      -> projects/<name>/build/look-1.jpg, look-2.jpg ..."""
import json, os, re, shutil, subprocess, sys
g = os.environ["STUDIO"]; P = f"{os.environ['RETOOK_HOME']}/projects/{sys.argv[1]}"; run = f"{g}/run"
r = subprocess.run([run, f"cd '{P}' && python3 reel.py"], capture_output=True, text=True); out = (r.stdout + r.stderr).splitlines()
warn = [x for x in out[3:] if re.match(r"\s*[A-Z]{3,}(?: [A-Z]+)* ", x)]                 # what the builder of a style warns about, wherever it stands
print("\n".join(x[:260] for x in (out[:3] + warn if r.returncode == 0 else out[-14:])))
if r.returncode: sys.exit(1)
l = subprocess.run([run, f"cd '{P}' && $S/scripts/hf.sh lint"], capture_output=True, text=True); print("\n".join(x[:240] for x in (l.stdout + l.stderr).splitlines() if "✗" in x or "error(s)" in x))
beats = json.load(open(f"{P}/build/beats.json"))["beats"]
if len(sys.argv) > 2: beats = [b for b in beats if b["id"] in sys.argv[2].split(",")]
snaps = f"{P}/build/snaps"
for b in beats:                                            # an old still must never stand in for one that failed
    if os.path.exists(x := f"{snaps}/{b['id']}-{b['type']}.jpg"): os.remove(x)
# each half needs its own folder: a snapshot run first deletes every picture in its folder, so in a shared one the half that starts late wipes the other's
ps = []
for n, h in enumerate((beats[::2], beats[1::2]), 1):
    shutil.rmtree(f"{snaps}/raw-{n}", ignore_errors=True)
    at = ",".join(f"{t:.3f}" for t in sorted({round(t, 3) for b in h for t in b["keys"]}))
    if at: ps.append(subprocess.Popen([f"{g}/slot", f"cd '{P}' && $S/scripts/hf.sh snapshot --at {at} --no-end --describe false -o build/snaps/raw-{n}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
for p in ps:
    o = p.communicate()[0]
    if p.returncode: print(o[-1200:])
code = """
import contextlib, glob, io, json, os, sys
from PIL import Image
sys.path.insert(0, os.environ["S"] + "/recipes/seoul-list"); import snap
P, ids = sys.argv[1], sys.argv[2].split(",")
beats = [b for b in json.load(open(f"{P}/build/beats.json"))["beats"] if b["id"] in ids]
frames = {round(float(f.split("-at-")[1][:-5]), 3): f for f in glob.glob(f"{P}/build/snaps/raw-[12]/frame-*.png")}      # frame-00-at-2.1s.png
with contextlib.redirect_stdout(io.StringIO()): snap.sheets(beats, frames, f"{P}/build/snaps")
got = {b["id"]: sum(round(t, 3) in frames for t in b["keys"]) for b in beats}
ims = [Image.open(f"{P}/build/snaps/{b['id']}-{b['type']}.jpg") for b in beats if got[b["id"]]]
rows, cur = [], []
for im in ims:
    if cur and sum(c.width for c in cur) + im.width > 2540: rows.append(cur); cur = []
    cur.append(im)
if cur: rows.append(cur)
n = 0
for k in range(0, len(rows), 2):
    part = rows[k:k + 2]; W = max(sum(c.width for c in r) for r in part); H = sum(max(c.height for c in r) for r in part)
    sh = Image.new("RGB", (W, H), (24, 24, 24)); y = 0
    for r in part:
        x = 0
        for c in r: sh.paste(c, (x, y)); x += c.width
        y += max(c.height for c in r)
    n += 1; f = f"{P}/build/look-{n}.jpg"; sh.save(f, quality=86); print(f, sh.size)
miss = [b for b in beats if got[b["id"]] < len(b["keys"])]
if miss: print("✗ error: stills missing in", ", ".join(f"{b['id']} ({got[b['id']]} of {len(b['keys'])})" for b in miss), "- run  studio/look", os.path.basename(P), ",".join(b["id"] for b in miss)); sys.exit(1)
"""
open(f"{P}/build/_stack.py", "w").write(code); k = subprocess.run([run, f"python3 '{P}/build/_stack.py' '{P}' {','.join(b['id'] for b in beats)}"], capture_output=True, text=True); print(k.stdout)
if k.returncode: print(k.stderr[-1200:]); sys.exit(1)
