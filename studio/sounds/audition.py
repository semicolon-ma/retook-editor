#!/usr/bin/env python3
"""One page to hear every sound:  studio/run 'python3 $STUDIO/sounds/audition.py OUT.html'   (for yourself only: the Mixkit files may not be shared on their own)"""
import base64, concurrent.futures as cf, html, json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
import where
D = os.path.join(where.HOME, "sounds"); LIB = os.path.join(where.SKILL, "library", "sfx"); d = json.load(open(where.sounds()))
def mp3(i):
    f = os.path.join(LIB, d["sounds"][i]["file"])
    return i, base64.b64encode(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-b:a", "96k", "-f", "mp3", "-"], capture_output=True, check=True).stdout).decode()
with cf.ThreadPoolExecutor(8) as ex: A = dict(ex.map(mp3, d["sounds"]))
rows = "".join(f'<section><h2>{f}</h2><p>{html.escape(v["use"])}</p><div>' + "".join(
    f'<button data-i="{i}" title="{i}">{k}{"" if i.startswith("x-") else " <small>old</small>"}</button>' for k, i in enumerate(v["ids"], 1)) + "</div></section>" for f, v in d["families"].items())
open(sys.argv[1], "w").write(f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sound library</title>
<style>:root{{color-scheme:light dark;--b:#f6f6f4;--c:#fff;--t:#1b1b1a;--m:#6a6a66;--l:#deded9;--a:#0a63d8}}@media(prefers-color-scheme:dark){{:root{{--b:#161615;--c:#20201f;--t:#efefec;--m:#a3a39d;--l:#353533;--a:#6aa8ff}}}}
body{{margin:0;padding:32px 20px 60px;background:var(--b);color:var(--t);font:16px/1.5 -apple-system,system-ui,sans-serif}}main{{max-width:980px;margin:auto}}h1{{font-size:28px;margin:0 0 6px}}header p{{color:var(--m);margin:0 0 28px;max-width:62ch}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}}section{{background:var(--c);border:1px solid var(--l);border-radius:12px;padding:14px 16px 16px}}h2{{font-size:17px;margin:0}}section p{{margin:2px 0 12px;color:var(--m);font-size:14px}}
section div{{display:flex;flex-wrap:wrap;gap:8px}}button{{min-width:44px;height:40px;padding:0 12px;border-radius:9px;border:1px solid var(--l);background:transparent;color:inherit;font:inherit;cursor:pointer}}button:hover{{border-color:var(--a)}}button:focus-visible{{outline:2px solid var(--a);outline-offset:2px}}
button.on{{background:var(--a);border-color:var(--a);color:#fff}}@media(prefers-color-scheme:dark){{button.on{{color:#0d1b2e}}}}small{{opacity:.7;font-size:12px}}#n{{position:sticky;top:0;background:var(--b);padding:10px 0;color:var(--m);font-size:14px;z-index:2}}</style>
<main><header><h1>Sound library</h1><p>{len(A)} sounds in {len(d["families"])} families. Click a number to hear it. If one is bad, tell Claude its name (it appears below when you click), and it will be removed.</p></header><div id="n" role="status">Nothing played yet</div><div class="g">{rows}</div></main>
<script>const A={json.dumps(A)};let p,b0;document.querySelectorAll("button").forEach(b=>b.onclick=()=>{{if(p)p.pause();if(b0)b0.classList.remove("on");p=new Audio("data:audio/mpeg;base64,"+A[b.dataset.i]);b.classList.add("on");b0=b;document.getElementById("n").textContent=b.dataset.i;p.onended=()=>b.classList.remove("on");p.play()}})</script></html>''')
print(len(A), "sounds ->", sys.argv[1], round(os.path.getsize(sys.argv[1]) / 1e6, 1), "MB")
