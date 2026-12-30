# Sharpen a small picture

`studio/sharpen <picture> [<picture> ...]` makes a small or soft **still** picture larger (up to 4 times, 2160 px on the long side) and sharp, with Real-ESRGAN, on your computer. It writes `<name>.sharp.png` and `<name>.sharp.check.jpg`
(before | after) next to the original, which stays as it is.

## Rules
1. **Look at the `.check.jpg`** before using the picture. The model draws detail that was not there.
2. **Not for faces.** It redraws them, and a face should stay as filmed. The tool stops when it finds one; `--faces` only after the person's yes for that picture. It can miss a small, turned or drawn face: look yourself.
3. **Not for text, screenshots or `proof` pages.** It changes page colours and can change letters. Take the page again with `studio/proof`, or ask for a better screenshot. It refuses a result whose colours moved too far, which catches many of these, not all.
4. **Not for proof of anything:** a sharpened picture is partly invented. Fine for an object, a place, a texture.
5. A larger original is always better: look for one first. For a logo, use the `.svg`.
6. Not for video. The podcast clipper's `SOFT PICTURE` warning is about faces: the answer is a 4K recording.

Options: `--long 1600` for a smaller result. Missing tool: run `setup.sh` again (49 MB).
