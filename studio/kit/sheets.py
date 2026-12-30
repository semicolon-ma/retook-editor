"""shrink a project's look-*.jpg onto two sheets: python3 sheets.py <project> ..."""
import glob, os, sys
import where
from PIL import Image
for n in sys.argv[1:]:
    b = f"{where.PROJECTS}/{n}/build"; fs = sorted(glob.glob(f"{b}/look-*.jpg"))
    ims = [Image.open(f) for f in fs]; ims = [i.resize((int(i.width * .62), int(i.height * .62))) for i in ims]
    for p, s in enumerate((ims[:2], ims[2:]), 1):
        if not s: continue
        c = Image.new("RGB", (max(i.width for i in s), sum(i.height for i in s)), (24, 24, 24)); y = 0
        for i in s: c.paste(i, (0, y)); y += i.height
        c.save(f"{b}/sheet{p}.jpg", quality=85)
