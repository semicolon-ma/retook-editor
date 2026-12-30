# 3D objects in a video

`K.solid(...)` in a Red Stage video turns a drawing into a glossy 3D object: lines become round bars, filled shapes become thick plates. It turns in, moves slowly while it stands, and can spin once on a spoken word.

```python
K.solid("o1", 8.2, 11.0, "clock")                                   # a name from `ICON3D` in `styles/red-stage/drawings.py`, in the main red
K.solid("o2", 8.2, 11.0, "target", t_spin=9.4, tag="24 ساعة", t_tag=9.6)
K.solid("o3", 0, 2.4, "star", enter=False)                          # complete on frame 0, for the hook
K.solid("o4", 8.2, 11.0, "assets/logo.svg", tone="own")             # a logo in its own flat colours
```
`tone`: `"red"` (default), `"green"` (only what is right or fixed), `"ink"` (white on dark, black on light), `"own"`.

## Rules
- Once or twice a video, for the one thing the line is about. Give it 2 to 3 s. A 3D icon on every line is decoration.
- A logo needs outlines and flat colours. Pictures, live text and gradients inside the file stop the build, with the reason.
- Half way through a spin the back shows, so a logo or a number is mirrored for a moment. Don't put the spin where people have to read it.
- Look at the stills: `studio/look <project>`.

## The files
- `solid.src.js`: our code. `solid.min.js`: the same with Three.js 0.188.0 in one file; the builder copies it into the project. `LICENSE-three.txt`: MIT.
- After a change in `solid.src.js`: `bash studio/tools/three/build.sh`, then commit both files.
- Every frame is drawn from the video's own time, never from a clock, so parallel renders match.
- All objects of a page share one 3D renderer. With one each, Chrome dropped the oldest in a test page with 19 objects and their scenes turned white.
