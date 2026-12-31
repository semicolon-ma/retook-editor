# Mascot

Say **"make a Mascot video from this script"**.

A small figure explains one thing on a pale wall. Voice only: nobody is filmed. A script becomes a voice, drawings and a finished reel.
It suits one function, one tip or one small story. It does not suit a video that lives from a real face.

- **Builder:** `mascot.py` (`Mascot`, on top of `kit/ar_kit.py`), with `figure.py` (the figure, yours or the stand-in), `shapes.py` (the words to draw with), `handover.py` (one picture becomes the next), `colours.py` (your colours), `voice.py` and `pauses.py` (script to voice), `judge.py` with [JUDGE.md](JUDGE.md) (the rounds before a preview is shown).
- **Start from** the worked example: `examples/mascot/reel.py`.
- **See it all:** `poses.jpg` and `example.jpg` in this folder.
- **Languages:** any in Latin letters (`"lang"` in the script). Not Arabic yet.

**The robot is a stand-in.** This style ships no mascot of any brand. Bring your own (next section) and keep it in your private folder.

**The look is locked:** the pale wall and floor, one accent colour, the fonts and sizes, 5 px outlines, the calm rules, the fixed places. `studio/looks` tells when a change alters it (`../../CONTRIBUTING.md`).
**Chosen for each video:** the mascot, the colours, the drawings, the words, the music. Draw new things for each script.

All rules here are our own choice, made by judging previews and fixing what a viewer missed. How things move: `../../kit/MOTION.md`.

## Your own mascot
Keep its files in your private folder, in the folder of your brand: `private/assets/<brand>/mascot/` (`$RETOOK_HOME/assets/<brand>/mascot/`), never in the public part. Three ways, in `reel.py`:
```
me = Picture("~/retook-editor/private/assets/acme/mascot/fox.png")               # one picture: it breathes, nods, walks and jumps
me = Picture({"stand": ".../fox.png", "wave": ".../fox-wave.png"})                # a picture for each pose; a pose without one uses the first
me = Figure(head=..., torso=..., arm=..., leg=..., face=my_eyes, poses={...})     # five shapes: arms, eyes and head move too
```
- **Picture:** PNG with a transparent ground, at least 840 px high, looking to the right (the graphics stand there). `D.arm` and `D.look` do nothing with it.
- **Figure:** SVG paths around their own joints. `ROBOT` at the end of `figure.py` is a complete example; `python3 -c` a page with `me("a", pose, x)` for every pose and look at it before you make a video. Every name in `LOOKS` needs eyes.
- Write it once as `me.py` next to those files and import it in every reel.
- Use only a figure you own or may use.

The poses of the stand-in: `stand wave point press think cheer oops shrug push hold sit sleep carry pull walk`. Its eyes: `open up content closed wink wide sad determined joy`. `me.hand("point", 246)` = where the hand is, for a thing that is held.

## Your own colours
`Mascot(P, color=brand("#E4572E"))` makes everything from one colour; `brand("#E4572E", mark="#FFD35C")` sets the marker too. Ready ones: `warm` (sky blue with a yellow marker, the normal look), `sky`, `blue`, `soft`. `MASCOT_COLOR=soft studio/look <name>` tries one.
The drawings are written in working colours, and the finished page is moved to yours. So always use the names, never a hex value:

| what | name in the drawings | in `warm` |
|---|---|---|
| wall, floor | `BG`, `FLOOR` | `#E8EFF4`, `#D4E2ED` |
| ink, second text | `INK`, `SOFT` | `#121437`, `#4E5F7C` |
| the accent: what matters now, its shaded side | `LIME`, `LIME2` | `#38C9F6`, `#31ACDB` |
| writing on the accent | `ON` | `#121437` |
| cards, their shade, greys | `WHITE`, `SHADE`, `G1`, `G2` | |

Font: Rubik 700, small text 500.

## Rules that make it this style
1. **One accent colour, for the thing that matters now.** The marker colour is only behind the key words and in the light of a window. No red, no green.
2. **The words on top are the captions:** 68 px, two lines, three short ones at most. The phrase waits in grey and each word turns dark when it is said. `D.say` stops when the words on screen are not what the voice says.
3. **The mascot does the work, with the whole body:** it carries, pushes, walks under a thing and bumps it. What it touches is what changes, in that moment, and nothing else. A short arm that points up reads as thinking.
4. **One picture for two or three lines**, 4 to 6 s, never under 2.5 s. One new thing about every second, then rest: for a quarter to a third of the time nothing moves.
5. **Every marked word changes something in the picture, on that word**, large enough for a phone. So does the word that turns the sentence (nobody, but, only). What is named stands large and free in that moment.
6. **Fixed places.** Words from y 356, graphics in x 140 to 940 and about 700 high, the mascot at x 246, 280 px tall, feet at y 1400; larger only on the last picture. A new place needs a reason, and it never crosses what the viewer looks at. Nothing important below y 1440, nor right of x 930 in the lower half (the buttons of the apps).
7. **The first frame is already moving**, and the first 2.5 seconds say the first sentence without sound.
8. **Ink outline** = a figure or a thing one can touch. **No outline, soft shadow** = a screen or a paper. Dark is for lines and writing, never for a whole area.
9. **One light, from the top right:** a pale edge there, a soft shade at the lower left, a shadow where a thing touches the floor.
10. **One to three words inside a graphic**, 32 px or more. A label touches what it names, covers nothing, and appears with it.
11. **Only true things.** Never show a feature, a number or a result that is not real.

## One picture becomes the next
Decide it in the plan, before anything is drawn: **what does this picture give to the next one?** Look for the thing the next sentence is about, or two things of the same shape. In the example the top book opens into the page, the view goes back and the page is one of twelve, the twelve close into a book, the book makes room for the list.

| the old and the new thing | call |
|---|---|
| alike in shape (card and phone, clock and lens) | `D.becomes("#old", "#new", t, OLD, NEW)`: both travel, one fades over the other |
| the same thing, in another size and place | `D.comes("#new", t, OLD, NEW, now=t)`, and hide the old one in that frame |
| other shapes (a phone and a sheet) | `blank("id")` + `D.turns("id", t, OLD, NEW, r0, r1, "#old")`: never an empty sheet, one to three signs of the new picture stand on it from the start |
| the whole picture becomes a small part of the next | `D.pull_back("#new", t, old point, new point, z)` |
| the mascot pushes the old thing out (at most once in a video) | pose `push`, `D.walk`; the thing leaves on the side it is pushed to |

- What travels is drawn with `hold("id", svg)`. A box is (middle x, middle y, width, height). `D.scene(..., under=OV)` keeps the old picture under the new one while its things travel; `D.bye("old-m", t)` takes the old mascot away in the frame where the new one starts.
- Clear first, then bring: what does not travel goes in the first .15 s. Two pictures at half strength on top of each other are a mistake; so is an empty wall. The same inside a picture, when one big thing takes the place of another.
- **The last picture is the viewer's turn:** `field("q", "page")` is their comment, `D.comment("q", typed, sent)` types and sends it on the words. Then what they get comes closer and stays.
- **The strongest sentence gets the largest picture**, with something new right at its start.
- **A number is the thing that moves:** on "a million" the number itself comes or grows, 46 px or more.
- **A name to remember** stands large for a second or more, and only then travels. Nothing flies over it.
- **A clock or a counter runs while the thing it measures happens**, from its first to its last moment.
- Joy is `content` eyes and open arms. Read each label against the script: it must not say the opposite.

**The build says what a viewer would miss** (`WHAT A VIEWER WOULD MISS: 3`): `NO HANDOVER`, `NOTHING ANSWERS [word]`, `SMALL WHEN NAMED`, `TOO SHORT TO READ`, `TOO SMALL TO READ`, `TWO MASCOTS`, `MASCOT JUMPS`, `MASCOT CROSSES THE PAGE`, `SHOWS TOO EARLY`. They are notes, not stops; a line may stay for a reason. It cannot see a gesture that reads as something else or a wrong cause: that is what [JUDGE.md](JUDGE.md) is for.

## Movement
| call | what happens |
|---|---|
| `D.at(5)`, `D.word(5, "seven")` | when the picture of line 5 starts, when that word is said. Hang every move on these |
| `D.live(id, t0, t1)` | the mascot breathes, blinks and nods on the words: in every picture |
| `D.swap(old, new, t)` | another pose, in the same place |
| `D.walk(id, t, x0, x1)`, `D.bump(id, t)`, `D.lift(sel, t)`, `D.travel(sel, t, from, to)` | walks, jumps so that the head reaches a thing on t, a small lift, a change of place and size |
| `D.arm(id, side, t, a, b)`, `D.look(id, t, x)` | an arm around its shoulder, the eyes to one side (only a `Figure`) |
| `D.fade(sel, t, ...)`, `D.off(sel, t)`, `D.wipe(id, t)`, `D.flip(sel, t, {...})` | a thing comes, goes, is written, shows its other side |
| `D.story(...)` | one page that stays, with a view that moves like a camera: `../../kit/STORYBOARD.md`. The words, the floor and the mascot (`front=`) stand still |
| `D.fx` | a stamp, a landing, a line that fills the screen: `../../kit/MOTION.md` |

Things arrive fast and slow down; nothing springs back, nothing shakes. `motion="calm"` gives a quieter version.

## Sound
One sound per event the eye sees, never two for one event: `D.sfx("pop", t, "why")`. The builder stops when there is no room for one. Families: `sounds/manifest.json`. Music about 22 dB under the voice.

## Making a reel, with the person's yes at each step
1. **Text.** `projects/<name>/script.json`: `{"lang": "en", "lines": [{"text": "...", "gap": 0.2}]}`; gap = silence after the line. Show it first.
2. **Voice.** `studio/run 'python3 $STUDIO/styles/mascot/voice.py <name>'`. It prints what a transcriber hears: read it. Your settings: copy `voice.json` to `$RETOOK_HOME/mascot/voice.json`.
   - `"engine": "mac"`: the voices of macOS, nothing to install. Good for a draft.
   - `"engine": "voicebox"`: the free app [Voicebox](https://voicebox.sh) with its Kokoro voices, on your Mac. Much better.
   - **Your own voice:** put your recording in `assets/voice.wav` and add `--mine`. `script.json` must say what you say.
   - A name that sounds wrong gets its own spelling under `"say"`. Longer pauses without speaking again: change `gap`, then `pauses.py <name>`.
   - Never copy the voice of a person who has not agreed.
3. **Plan, before drawing.** One row per picture, at the top of `reel.py`: lines | what the picture shows, without words | what the mascot does | the event on each marked word | what it gives to the next picture. No last column empty, no marked word without an event.
4. **Stills.** Write `reel.py` (`D.stills()` before `D.done()`), run `studio/look <name>`, clear what the build says is missing, open every still, the handovers too. Show the plan and the stills.
5. **The rounds, before the preview is shown:** [JUDGE.md](JUDGE.md).
6. **Preview, then the final** after their yes: `../../README.md`, "A new video", steps 8 and 9.
