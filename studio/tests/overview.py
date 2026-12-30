"""The overview pictures of the styles, made again from the code: the end of every scene. Called by  studio/looks --pictures"""
import glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
font = lambda n: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n, index=1)
FRAMES = (("dark", "-dark"), ("light", "-light"))


def stills(name, root, studio):
    """[(label, file), ...]: one still per scene, a third of a second before it goes"""
    P = f"{root}/{name}"; d = P + "/build/sheet"; beats = json.load(open(P + "/build/beats.json"))["beats"]; b = [x for x in beats if x["type"] == "scene"] or [x for x in beats if x["label"].startswith("end of ")]; ts = [round(x["t1"] - .32, 3) for x in b]; shutil.rmtree(d, ignore_errors=True)
    r = subprocess.run([studio + "/slot", f"cd '{P}' && $S/scripts/hf.sh snapshot --at {','.join(map(str, ts))} --no-end --describe false -o build/sheet"], capture_output=True, text=True)
    if r.returncode: raise SystemExit(name + r.stdout[-800:] + r.stderr[-400:])
    f = {round(float(x.split("-at-")[1][:-5]), 2): x for x in glob.glob(d + "/frame-*.png")}; print(name, len(f), "stills", flush=True); return [(x["label"], f.get(round(t, 2))) for x, t in zip(b, ts)]


def sheet(groups, out, cols, w, crop, names=True, ground="#3A3A42"):
    x0, y0, x1, y1 = crop; h = round(w * (y1 - y0) / (x1 - x0)); bar = 26 if names else 0; g = 8; H = sum((44 if t else 0) + -(-len(c) // cols) * (h + bar + g) for t, c in groups) + g; im = Image.new("RGB", (cols * (w + g) + g, H), ground); d = ImageDraw.Draw(im); y = g
    for t, c in groups:
        if t: d.text((g + 4, y + 8), t, "#fff", font(24)); y += 44
        for i, (n, f) in enumerate(c):
            x, yy = g + i % cols * (w + g), y + i // cols * (h + bar + g)
            if names: d.rectangle((x, yy, x + w, yy + bar), "#1b1b1f"); d.text((x + 8, yy + 4), n, "#fff", font(16))
            if not f: raise SystemExit(f"no still of {n}")
            im.paste(Image.open(f).convert("RGB").resize((1080, 1920)).crop(crop).resize((w, h), Image.LANCZOS), (x, yy + bar))
        y += -(-len(c) // cols) * (h + bar + g)
    im.save(out, quality=86); print(out, im.size)


def make(jobs, root, studio):
    names = [j[0] for j in jobs if not j[0].endswith(("-calm", "-english", "-counts", "moving-6"))]
    with ThreadPoolExecutor(3) as ex: got = dict(zip(names, ex.map(lambda n: stills(n, root, studio), names)))
    red, day, pod = (f"{studio}/styles/{x}/" for x in ("red-stage", "daylight", "red-stage-podcast")); many = lambda s, n: [x for k in range(n) for x in got[f"{s}-{k}"]]; board = (0, 500, 1080, 1170)
    for a, b in FRAMES:
        if f"red-stage-scenes{b}" not in got or f"red-stage-more{b}" not in got: continue
        seen, c = set(), []
        for n, f in got["red-stage-scenes" + b] + got["red-stage-more" + b]:
            if n not in seen and n not in ("map 1", "map 3", "map 4", "3D: chat"): seen.add(n); c.append((n, f))
        sheet([("", c)], f"{red}scenes-{a}.jpg", 6, 420, (0, 200, 1080, 1170))
    if "red-stage-pictures-1" in got and "red-stage-pictures-0" in got: sheet([("", many("red-stage-pictures", 2))], red + "pictures.jpg", 6, 420, board)
    if all(f"red-stage-moving-{k}" in got for k in range(6)):
        sys.path.insert(0, red); import moving as MV
        mv = dict(zip(MV.S, [f for _, f in many("red-stage-moving", 6)])); th = [("Startup wins and losses", ("startup",)), ("PostHog, Expo, OneSignal and Sentry", ("tools", "posthog", "expo", "onesignal", "sentry")), ("AI and tech news", ("news",)), ("CTO journeys and stories", ("cto",))]
        sheet([(t, [(n, f) for n, f in mv.items() if n.split("-")[0] in k]) for t, k in th], red + "moving.jpg", 7, 360, board)
    if "red-stage-podcast" in got: sheet([("", got["red-stage-podcast"][:10])], pod + "drawings.jpg", 5, 420, (0, 300, 1080, 1400), False)
    if "mascot" in got: sheet([("", got["mascot"][:2])], f"{studio}/styles/mascot/poses.jpg", 2, 840, (50, 680, 1030, 1480), False)
    if all(f"daylight-{k}" in got for k in range(6)): sheet([("", many("daylight", 6))], day + "pictures.jpg", 6, 300, (0, 200, 1080, 1200), False, "#121437")
