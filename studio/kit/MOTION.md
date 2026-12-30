# How things move

The studio styles share one way of moving: how things **arrive, hit, and lead to the next picture**. Tools: `motion.py` in this folder, as `K.fx` in every style. How to think about it before you build: `PLAN.md`.
The curves are measured ones, from the skill `motionmaxxing` (`../CREDITS.md`).

**The quiet version:** `motion="calm"` when the reel is made, or `MOTION=calm studio/look <project>` to see it once. A reel that was approved with it says `motion="calm"` in its `reel.py`: leave that there.

## What it does by itself
- **Curves.** Everything arrives fast and slows down, and leaves slowly and speeds up. Nothing springs back. The curves are measured ones.
- **Changes of picture.** The old picture goes out the way the new one comes in, and the ground behind them goes a little of the way too. The build writes `FOUR TIMES THE SAME CHANGE` when it becomes a habit.
- **A picture that stands** comes 3 % closer until it goes. It is not a move for the eye, only against a dead page.
- **Titles** rise in one line after the other. Captions stay still.
- **A sound** sits on each landing, 5 dB under the words.

## What you say: how a picture comes in
`via=` on the scene, or `K.fx.via(s3="dive", s4="back")` for scenes that take none. Say what the picture *means*, not what looks nice:

| via | use it for |
|---|---|
| `push` | the next point of the same list (the normal one) |
| `dive` | closer: into a detail, into the thing just named |
| `back` | a step back: the whole, the result, "that is why" |
| `rise` | something new begins; also after the speaker's full picture |
| `fall` | it comes down on you: a problem, a bill, a rule |
| `fade` | a quiet moment |
| `none` | this change is made by the video itself: a thing goes over from one picture into the next |

## One strong moment
A video has one point. It gets the strongest tool, once. At most two in a video; at the third nobody feels it any more.

| call | what one sees |
|---|---|
| `fx.slam("#id", t, hit=["#other"])` | it comes down and hits at `t`; what is hit gives way |
| `fx.stamp("ماشي نتا", t, x, y, until=, hit=[...])` | a rubber stamp, made for you |
| `fx.cover(t, "words", (x, y, w, h))` | a line grows until it fills the screen, then lifts off the next picture. Change the picture at the time it returns |
| `fx.slice("words", t, cut, x, y)` | a line lands and is cut in two: what one never says |
| `fx.roll(t, [(t, 4), (t2, 1)], until=)` | a big number that rolls |

Small ones, any time: `land` (comes in from a side), `throw` (is thrown out), `press` (a button under a finger), `write` (handwriting), `turn` (turns round into the other one), `squash`, `jolt`, `drift`. Anything else: `init` once, then `mv(sel, t, seconds, "curve", x=…, y=…, scale=…)`; an element remembers where it is.

| curve | for |
|---|---|
| `softLand` | arriving |
| `snapSettle` | small things that pop in |
| `whip` | a fast ride, a change of picture |
| `softInOut` | from one place to another |
| `gentleIn`, `crashOut` | falling, hitting |
| `accelExit` | leaving |
| `cruise` | a slow drift, writing |

`popOver` springs back: one thing in a video, or none.

## Rules
1. **The time of a landing is the moment it hits.** The way there starts before it; the sound sits on it; the spoken word is there too.
2. **What is hit gives way.** `hit=[...]`: a stamp that moves nothing weighs nothing.
3. **Whole words.** Arabic is never split into letters, never spaced out, never slanted.
4. **Never over the words.** Nothing flies across a title, a caption or a name.
5. **A handover beats a `via`.** Best is a thing that goes on: the sheet that becomes the page, the card that goes into the phone. Then `via="none"`.
6. **Leave half a second of quiet** before the strong moment and time to read after it.
7. `studio/motion-check <project>` before a preview, next to `studio/check`, and look at its sheet.
