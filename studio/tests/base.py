"""What every test page stands on: a still of the drawn speaker, noise for a voice, and pictures made here. Made once in a folder of its own, then copied."""
import glob, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE) + "/examples"); import standin
from standin import HEAD  # noqa: F401
ROOT = os.environ.get("LOOKS_DIR") or os.path.join(standin.where.HOME, "cache", "looks"); BASE = ROOT + "/base"


def make():
    """the shared files (about 10 seconds, once)"""
    from PIL import Image, ImageDraw, ImageFont
    if os.path.exists(BASE + "/ready"): return
    [os.makedirs(f"{BASE}/{d}", exist_ok=True) for d in ("assets/proof", "build/standin")]; room, body, heads = standin.layers(BASE + "/build/standin", ("A stand-in drawing",)); im = room.copy(); im.alpha_composite(body); im.alpha_composite(heads[(0, 0)]); im = im.convert("RGB"); im.save(BASE + "/build/still.png")
    im.crop((90, 330, 990, 1530)).save(BASE + "/assets/shot.jpg", quality=90); f = lambda n: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", n)
    standin.run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", BASE + "/build/still.png", "-t", "48.2", "-r", "30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", BASE + "/assets/wide.mp4")
    standin.run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=r=48000:a=0.05:seed=7", "-t", "48.2", "-ac", "1", BASE + "/assets/voice.wav")
    p = Image.new("RGB", (960, 672), "#fff"); d = ImageDraw.Draw(p); q = "The words that are marked"; d.text((72, 60), "A made-up page", "#111", f(64)); w = d.textlength(q, f(48)); d.text((72, 236), q, "#222", f(48)); [d.rounded_rectangle((72, 340 + 60 * i, 72 + x, 362 + 60 * i), 8, "#d5d5da") for i, x in enumerate((800, 740, 790, 420))]; p.save(BASE + "/assets/proof/page.png")
    json.dump({"url": "https://example.org/", "domain": "example.org", "title": "A made-up page", "site": None, "published": None, "captured": "2026-01-01T00:00Z", "status": 200, "w": 320, "h": 224, "marks": [{"quote": q, "on_page": q, "font_px": 16, "dir": "ltr", "lines": [[72 / 960, 234 / 672, w / 960, 56 / 672]]}]}, open(BASE + "/assets/proof/page.json", "w"))
    open(BASE + "/ready", "w").write("ok")


def project(T=48.2):
    """a fresh project folder for this page, T seconds long"""
    P = f"{ROOT}/{os.environ['LOOK_PAGE']}"; [os.makedirs(f"{P}/{d}", exist_ok=True) for d in ("assets/proof", "build")]
    for f in ("assets/shot.jpg", "assets/proof/page.png", "assets/proof/page.json"): shutil.copy2(f"{BASE}/{f}", f"{P}/{f}")
    for f in glob.glob(f"{BASE}/{T:.1f}/*"): os.path.exists(f"{P}/assets/{os.path.basename(f)}") or shutil.copy2(f, f"{P}/assets/")      # the slow part, taken over from the first page of this length
    for f in ("wide.mp4", "voice.wav"): os.path.exists(f"{P}/assets/{f}") or standin.run("ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/assets/{f}", "-t", f"{T:.3f}", "-c", "copy", f"{P}/assets/{f}")
    lines = [{"line": 1, "a": 0, "b": T, "text": "The words of the voice."}]; standin.dump(P, "lines.json", lines); standin.dump(P, "words.cut.json", [{"w": w, "s": .1 + .3 * i, "e": .36 + .3 * i} for i, w in enumerate("The words of the voice.".split())]); standin.face(P, T); standin.clip(P, lines); return P


def keep(name):
    """the film a page has made is the same for every page of that length: keep it for the others"""
    a = f"{ROOT}/{name}/assets/"
    if not os.path.exists(a + "plate_hold.mp4.params"): return                               # a style where nobody is filmed
    d = f"{BASE}/{float(open(a + 'plate_hold.mp4.params').read().split('|')[2]):.1f}"
    if not os.path.exists(d): os.makedirs(d + ".new", exist_ok=True); [shutil.copy2(a + f, d + ".new/") for f in ("wide.mp4", "voice.wav", "plate_hold.mp4", "plate_hold.mp4.params")]; os.replace(d + ".new", d)
