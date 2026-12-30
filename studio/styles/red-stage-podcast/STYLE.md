# Red Stage Podcast

A full podcast episode in, several finished upright clips out. The speaker's face carries the clip; as soon as a line *describes* something, a designed page shows it.

Say **"clip this podcast"** or **"podcast clips in Red Stage"**.

- **Files:** `podcast.py` (episode to clips), `premium.py` (the engine: face, captions, camera, sound), `vectors.py` (the normal look: the scenes of Red Stage on a podcast page, and the drawings for podcast lines). The drawings themselves live in `../red-stage/`, once for both styles: a change there changes both.
- **The normal look:** `Vector` from `vectors.py`, dark theme: near-black, white and red. **"In the shot's own colours"** is the second look: one accent taken from the footage, `Premium` from `premium.py`.
- **Start from** the worked example: `examples/red-stage-podcast/reel.py`. What the podcast drawings look like: `drawings.jpg` here; the rest: `../red-stage/*.jpg`.
- **Tested on:** solo takes, a made-up two-person episode and clips of real English episodes. Not yet on a real Arabic episode with two people, nor on a full hour.

**The look is locked** (`studio/looks`, `../../CONTRIBUTING.md`). Wishes for one video go in that video's `reel.py`.

Where a rule comes from: **[M]** measured on a finished clip of this kind, **[J]** taught in public tutorials, **[U]** our choice, **[C]** the calm rules, which win where two disagree. Sources: `../../CREDITS.md`.

## The calm rules [C]
The same six rules as in `../red-stage/STYLE.md`, fitted to a clip where the face does most of the work. The builder follows them by itself, except the first.
1. **One page = one idea = two or three spoken lines**, 3 to 6 s, never under 2.5 s (the build prints `TOO SHORT`, and `TOO LATE` when a part is still arriving as its page goes). Two short pages on one idea become one page, or the line stays on the face.
2. **One new thing a second, then rest.** The last third of a page stands still. A part takes about half a second to arrive; a shorter arrival looks like a jump.
3. **Room around the graphic**: about 700 to 800 px wide, 140 px free on both sides.
4. **Smaller words that wait.** The whole phrase is there in a pale tone (30 %) and every word turns on when it is said.
5. **Full movement.** A page comes in from the side, from close, from far or from below (`via=`, or `K.fx.via(...)`), its parts land with weight, one strong moment a clip (`K.fx`): `../../kit/MOTION.md`. `motion="calm"` gives a quiet version. The view moves only on a page made with `story` or `camera`.
   A new shot of the face settles from 3 %, pushes in by 2.5 % at most and comes to rest. No blur, no spring, no shaking, no flicker. The cuts from page to face are hard cuts.
6. **A loop ends with the story.**

## 1. From the episode to the clips
```
X='python3 $STUDIO/styles/red-stage-podcast/podcast.py'
studio/run "$X scan ~/Downloads/episode.mp4 --name ep12 --lang ar"      # one --cam <file> per extra camera (it needs its own sound)
studio/run "$X list ep12"                                                # questions followed by an answer -> projects/ep12/clips.md
```
1. **scan** writes `transcript.md` (who says what, when), `build/people.jpg` (three stills per person) and `people.json`. Look at people.jpg; fill in name, role and part (`host` / `guest`). **Ask for the names and roles. Never guess them.**
2. **Read the whole transcript.** `clips.md` is found by shape only and misses good moments. Choose 5 to 10, show the person a list (title, first line, last line, length, why) and wait for their choice.
3. Write `clips.json` (format at the top of `podcast.py`).
4. **Correct the words** of the chosen parts only: write `fix.json`, run `podcast.py fix ep12`. Tool names, foreign words and numbers are where the Arabic model goes wrong. "LOW: listen to it" means the text may not be what was said.
5. `studio/run "$X cut ep12"` makes `projects/ep12-<clip>/` with the upright shot, the voice, the words and `plan.md`. Look at `build/shots.jpg`: right person, face not cut, no odd frame.

**A good clip** [J]: 30 to 60 s. Starts on the interviewer's question, or on a line that raises one. One idea. The answer holds a story, a number or a surprise. Ends on the conclusion, on a full sentence, on the face. It makes sense to somebody who has not heard the episode: check every "he", "this" and "as I said".

**The shot**: nose on the middle line, face in the upper half, never past the picture's edge [J]. Chin at 60 % of the height so that the text goes under it [M]. At a jump cut on the same person the size changes [U]. `wide` shows both people, `react` shows the listener: 1 or 2 per clip, 1 to 2 s.

## 2. Plan before building
Fill the last column of `plan.md`, one line per sentence. A planned edit beats an automatic one [J].

| the line | show |
|---|---|
| hook, question, "but", a new point, the conclusion | the face |
| a feeling, a person, a place, daily life | B-roll |
| a mechanism, a number, a comparison, a before and after | a page |

Short version: **announce it, stay on the face; describe it, show it.**

**Balance**: face 50 to 60 % without B-roll; with it about 42 % face, 33 % pages, 25 % B-roll [M]. First page or B-roll after 5 to 7 s. A change of picture every 3.5 to 5 s on average, and a page stays 2.5 to 7 s [C]. Starts and ends on the face.

## 3. The look
**Colours** [U]: near-black `#060606`, greys and white; red `#E3131B` for the one thing to look at, green `#22C55E` only for what is right, never blue. The footage is never recoloured.
**Only with "the shot's own colours"** [J][M]: one accent, taken from the shot itself (a lamp, a shirt, a wall; `build/palettes.jpg`). From it: bright, main, dark, an off-white and a near-black that both lean to it. About 60 % neutral, 30 % dark or light partner, 10 % accent.

**Pages** [J]: one object or idea per page, lit from the top left, with a shadow. One fine texture for the whole video.

**Type** [J]: one family in two weights: thin 300 as filler, bold 700 as the special word, about 2.2 to 2.5 times bigger. Arabic: Readex Pro. Latin: Inter Tight. Another font for the special word only: `special="Aref Ruqaa"` or `"Playfair Display"`.

| 1080 x 1920 | |
|---|---|
| thin words | 54 px Arabic, 48 px Latin |
| special word | 120 px Arabic, 122 px Latin, smaller if the line is wider than 780 px |
| captions | middle at y 1265, bottom above 1434, nothing right of x 930 |
| name card | y 1338 to 1434; host left, guest right |
| space between caption rows | 20 px, ink to ink |

## 4. Captions
Every spoken word is on screen, always [J]. The script in `reel.py` must hold every word in order; the build stops at the first difference.
- One phrase at a time, 3 to 8 words. **One** special word or phrase in it: the one you would underline.
- Thin rows sit tight above and below the big one, not always centred.
- `*special*` over the face: white to light accent, soft glow. `+big white+`: strong but not the point. `[pill]`: the follow-up or the verdict, 2 or 3 per clip. `/` new row. `~filler~` said, not written.
- The whole phrase is there from the start in a pale tone; a word turns on when it is said and does not move [C]. **Arabic is never split into letters**, never spaced out, never slanted.
- Dark words on a light page, light words on a dark one: automatic.
- Start a scene **between** two phrases, never inside one.

## 5. Scenes
**The pages of the normal look.** Use `from vectors import *` and `Vector(...)`. One theme per video: `theme="dark"`; `"light"` puts every drawing on a dark screen and was looked at in stills only. No title: the captions carry the words, so the drawing stands 96 px higher than in a Red Stage video.
| call | for |
|---|---|
| `red("chips", t0, t1, ...)` | any scene of `../red-stage/STYLE.md`, same arguments, without the id. Not here: `title layout caps broll` |
| `red("pic", t0, t1, "open-lock", times=[...])` | one of the 36 ready pictures of Red Stage |
| `red("move", t0, t1, "startup-iceberg", times=[...], words={...})` | one of its 54 moving graphics: startups, developer tools, AI and tech news, CTO stories. Give it 3.5 to 5 s |
| `under(t0, t1, goal, real, t_goal, t_real)` | what you aim for, and reality just below it: a dashed line, a mountain |
| `stairs(..., climb=(a, b), goal, n, stop)` | climbing, getting further: every step turns red when it is reached |
| `roots(..., deep, wide, more, south)` | depth, foundations |
| `clock(..., t_ring, t_out)` | time runs out: an hourglass; it nods once, then the glass turns red |
| `paper(..., goal, got, t_goal, t_got, t_ok, ok, head)` | a mark on a test: struck out, ringed by a red pen. With `t_ok` it hangs on the fridge and turns green |
| `theone(..., t_pick)` | one person out of a crowd: one window lights up |
| `heroes(..., (name, when), (name, when), off)` | two people put on a pedestal; the capes fall |
| `weight(..., text, drops=(a, b))` | something too heavy for two people |
| `bulb(..., "100 W", t_on, tired)`, `bulb(..., dim=("30 W", when))` | a light that is too strong; a dimmer turned down |
| `lasts(..., (text, a, b), (text, a, b))` | which one lasts: two candles |
| `vec(t0, t1, draw, label)`, `new(t0, t1)` | your own drawing, in HTML or in the look of the style |

**The pages in the shot's own colours**, all in `premium.py`, all `(t0, t1, ...)`, with `tone="light" | "dark" | "accent"`:

| scene | for |
|---|---|
| `obj` | one thing: an icon tile, `"ball:icon"`, `"cal:22"` a date, or a cut-out picture |
| `pair` | two things; `strike` crosses one or both out |
| `merge` | two become one |
| `bars` | a comparison; `drop` lets a column fall |
| `number` | one number that counts up |
| `timeline` | from then to now |
| `levels` | rising, crossing or breaking a limit |
| `orbs` | a list of 2 to 5 |
| `graph` | a trend. Its line has no figures, so never call it data |
| `person` | the speaker cut out on a page: said about themself |
| `photo` | a picture as a print with a white edge |
| `broll` | full screen, with `select` brackets, an `arrow`, a `ring`, or `side` words |
| `quick` | a spoken list as fast cuts, 0.7 to 1 s each. Against the calm rules: only when it is asked for |
| `statement` | only the words, large |
| `strap` | a name card by hand; without it each person gets one the first time |

Only what was said goes on a page: no invented numbers, sources or names. B-roll follows the editor's rules (the person's own footage first, people rules, they see the picks before the render).

### One page that stays
Parts are added to one page, make room, hide and turn sharp while the view comes closer and goes back out. The plan, the rules and every call are in `../../kit/STORYBOARD.md`: read it before you plan one.
```
B = K.story(13.867, 21.84, {"a": (svg, 312, 460), "b": (svg, 312, 460), "style": (svg, 800, 420)}, "texts, then your style")
B.put("a", 540, 372, 1.24); B.row(14.36, "a", "b"); B.room(17.1, "a", "b", new="style"); B.look(18.6, "style"); B.reveal("n0", 19.47)
K.camera(K.red("compare", ...)).look(34.5, (540, 370), 1.2)      # a closer look at a page that red() makes
K.push(B1, B2)                                                    # two storyboards in a row: the pages that story() gave back
```
- 7 to 9 s here, not longer: the face carries the clip. One storyboard in a clip of 45 s, and the face right after it.
- The captions stand still and go on as always; nothing on the page repeats them.
- Not for the drawings that are made for the podcast only (`under stairs roots clock ...`): they keep a still view.

## 6. Sound
About 10 quiet cues per 10 s, all well under the voice [U].
| moment | family |
|---|---|
| back to the face, a page opens | soft whoosh |
| whip pan | fast whoosh |
| name card, a result lands | notify |
| special word, an object | pop |
| new caption | click, barely audible |
| pill | success |
| a limit breaks, one hit per clip | impact |

Music is quiet (`db=-25`): `digital-clouds`, `lo-fi-02`, `infinity`. `quiet=[(a, b)]` keeps a serious sentence free of effects.

## 7. Build and check
```
studio/look ep12-my-clip            # stills of every scene; read the "Premium check" lines and fix each one
studio/run 'cd $RETOOK_HOME/projects/ep12-my-clip && python3 $S/scripts/finals.py preview . --out finals --code EP12 --style "Red Stage Podcast" --title "..."'
```
Send the preview and wait for an OK before the final render. **Do one clip first**; make the others after its look is approved.

## 8. Don't
- No page for a line that only announces. No two pages with the same idea.
- No caption over the mouth, no card on the face, no colour look on the footage.
- No more than one accent colour. No emoji.
- No clip that needs the rest of the episode to be understood, and none that changes what the guest meant: a cut inside an answer must not turn it around.

## 9. For the recording
4K, one camera per person, or one wide shot with space between the two. Head and shoulders with air under the chin. One microphone each. In a 1080p wide shot the face is enlarged about twice and looks soft; `cut` says so.

## Known limits
- Who speaks is found from lips and voice. On a real episode several turns were still wrong after long pauses. Always read `transcript.md` and correct the speaker in `fix.json` (4th value).
- Two people talking at once: the captions follow one of them.
- Words after a pause: the transcript can place them 0.2 to 0.4 s late. A word starts and ends where its sound does, and `cut` prints any sound it leaves out: listen to each one. Transcribe the finished `voice.wav` again: every captioned word must still be heard.
- `scan` took 45 s for 1.5 minutes and 78 s for 5 minutes of 4K. A full hour has not been timed; run it in the background.
- An episode from the web: whoever posts the clips needs the right to use the episode.
