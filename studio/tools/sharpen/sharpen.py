"""Make a small or soft STILL picture sharp enough for the video, on your computer (Real-ESRGAN). Rules: README.md next to this file.
    studio/sharpen <picture> [<picture> ...] [--long 2160] [--faces]      -> <name>.sharp.png and <name>.sharp.check.jpg (before | after)
The model draws detail that was not in the picture. So it stops when it sees a face (--faces = the user said yes to it), and never replaces the original."""
import argparse, os, subprocess, sys, tempfile
import cv2, numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
import where
TOOL = f"{where.MODELS}/realesrgan"; FACES = f"{where.SKILL}/library/models/face_detection_yunet_2023mar.onnx"
a = argparse.ArgumentParser(); a.add_argument("pictures", nargs="+"); a.add_argument("--long", type=int, default=2160, help="longest side of the result, in px"); a.add_argument("--faces", action="store_true"); a = a.parse_args()
for need in (f"{TOOL}/realesrgan-ncnn-vulkan", f"{TOOL}/models/realesrgan-x4plus.bin", FACES):
    if not os.path.exists(need): sys.exit(f"missing: {need}\nGet it: bash studio/setup.sh")


def faces(im):
    """how many faces; small pictures are looked at enlarged, or little faces are missed"""
    k = 1280 / max(im.size); b = cv2.cvtColor(np.array(im.convert("RGB").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
    r = cv2.FaceDetectorYN.create(FACES, "", (b.shape[1], b.shape[0]), .7).detect(b)[1]; return 0 if r is None else len(r)


bad = 0
for f in a.pictures:
    try: im = ImageOps.exif_transpose(Image.open(f)); im.load()
    except Exception as e: print(f"✗ {f}: not a picture this can read ({e})"); bad = 1; continue
    w, h = im.size; n = faces(im)
    if max(w, h) >= a.long: print(f"= {f}: already {w}x{h}, nothing to do"); continue
    if n and not a.faces: print(f"✗ {f}: {n} face(s) in it. This tool redraws faces, and a face should stay as filmed. Only after the person's yes: --faces"); bad = 1; continue
    k = min(4, a.long / max(w, h)); size = (round(w * k), round(h * k)); out = os.path.splitext(f)[0] + ".sharp.png"
    with tempfile.TemporaryDirectory() as d:
        im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB").save(f"{d}/in.png")
        r = subprocess.run([f"{TOOL}/realesrgan-ncnn-vulkan", "-i", f"{d}/in.png", "-o", f"{d}/out.png", "-n", "realesrgan-x4plus", "-s", "4", "-m", f"{TOOL}/models"], capture_output=True, text=True)
        if r.returncode or not os.path.exists(f"{d}/out.png"): print(f"✗ {f}: the tool failed\n{r.stderr[-600:]}"); bad = 1; continue
        x = Image.open(f"{d}/out.png"); x.load()
    old = np.asarray(im.convert("RGB").resize((64, 64), Image.BOX), float); new = np.asarray(x.convert("RGB").resize((64, 64), Image.BOX), float); off = np.abs(old - new).mean()      # same picture, only sharper?
    if x.size != (w * 4, h * 4) or off > 5: print(f"✗ {f}: the colours moved too far from the picture ({off:.1f}, at most 5), as happens with text and screenshots. Not saved"); bad = 1; continue
    x = x.resize(size, Image.LANCZOS) if size != x.size else x; x.save(out)
    c = min(900, *size); bx = ((size[0] - c) // 2, (size[1] - c) // 2); sh = Image.new("RGB", (2 * c + 8, c), "white")
    for i, p in enumerate((im.convert("RGBA").resize(size, Image.BICUBIC), x.convert("RGBA"))): p = p.crop((*bx, bx[0] + c, bx[1] + c)); sh.paste(p, (i * (c + 8), 0), p)
    chk = out[:-4] + ".check.jpg"; sh.save(chk, quality=90); print(f"✓ {out}: {w}x{h} -> {size[0]}x{size[1]}. Look at {chk} (before | after)" + (f" | {n} FACE(S) REDRAWN: show the user" if n else ""))
sys.exit(bad)
