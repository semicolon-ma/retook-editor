# The studio

Four more editing styles for this editor, videos in Arabic, graphics that move like a camera, and the checks that keep a style looking the same. Everything here is an addition: the rest of the repository is the open-source editor [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor), where only `README.md` is our own and `SKILL.md` got a short pointer to this folder.

| say | you get | guide |
|---|---|---|
| "edit it as **Red Stage**" (dark or light) | a calm explainer in black, white and red: the idea drawn on a stage at the top, the speaker in a window at the bottom. Arabic by default, English and other Latin languages too | [styles/red-stage](styles/red-stage/STYLE.md) |
| "clip this podcast in **Red Stage**" | a full episode in, several upright clips out: every word on screen, a drawing when a line describes something | [styles/red-stage-podcast](styles/red-stage-podcast/STYLE.md) |
| "edit it as **Daylight**" | a bright explainer in French: a wall in daylight, one drawn scene per idea, the speaker in an arched door that opens. 54 pictures about short-stay rentals and running a small company | [styles/daylight](styles/daylight/STYLE.md) |
| "make a **Mascot** video from this script" | nobody is filmed: a small figure explains one thing, with a voice made on your Mac or your own recording. Bring your own mascot and your own colour; a robot stands in until then | [styles/mascot](styles/mascot/STYLE.md) |

![Red Stage](styles/red-stage/scenes-dark.jpg)

## Set it up
A Mac with Apple Silicon, [Homebrew](https://brew.sh), [Claude Code](https://claude.com/claude-code) and about 8 GB free.

```bash
brew install ffmpeg node@22 uv git
```
```bash
git clone https://github.com/semicolon-ma/retook-editor ~/retook-editor
```
```bash
bash ~/retook-editor/studio/setup.sh --cutout
```

- Without `--cutout` it downloads 2.4 GB less, but Red Stage needs it for its final look (the head comes out over the window's edge). `--arabic` adds the Arabic speech model (2.4 GB). It is safe to run again.
- **Your brand**: say "Set up my private folder". Claude asks six questions and sorts your logo, colours, mascot and references ([how](tools/private/SETUP.md)).
- **Your private folder**: your styles, assets, references, videos, preferences and the downloads go to `~/retook-editor/private`, which git ignores (or to another place: `--home <folder>`). So you can update or share the tool without sharing what is yours. An older setup keeps its `~/retook-videos`.
- Then open Claude Code and say: "edit ~/Downloads/my-video.mov as Red Stage".

Your computer does the work. No footage is uploaded by the studio tools. The editor's own B-roll checks can use Google Gemini when you give it a key: they then send frames to Google. The studio styles do not need them.

## Try it without filming
Each style has a worked example with a drawn speaker and a voice of your Mac: [examples/README.md](examples/README.md).

## A new video
For Claude, and for anybody who wants to do it by hand. Run every command through `studio/run '<command>'` (or `studio/run <<'CMD'` ... `CMD`): it sets the right Python and models, `$S` (the editor), `$STUDIO` (this folder), `$RETOOK_HOME` (the private folder). `$P` below is `$RETOOK_HOME/projects/<name>`.

1. **The person's wishes first:** `studio/run 'python3 $S/scripts/taste.py prompt'`. And `$RETOOK_HOME/NOTES.md`: their rules, own styles, assets and references. Then read the style's `STYLE.md` and `kit/PLAN.md`.
2. **Cut the take** with the editor's own steps (`../SKILL.md`, "Pipeline", steps 1 to 3): the best take of each line, pauses out. For a take in several pieces, `recipes/clean-os/assemble.py` makes `assets/wide.mp4` and `assets/voice.wav` from a cut list. The footage is never recoloured.
3. **The words, from the finished voice:** `studio/run 'python3 $S/scripts/transcribe.py $P/assets/voice.wav --out $P/build/words.cut.json --backend mlx --lang en'`. Correct names, foreign words and numbers by hand. Always `--backend mlx`: the other one downloads a second model.
4. **The lines:** `build/lines.json`, one entry per spoken line, times in seconds: `[{"line": 1, "a": 0.11, "b": 2.26, "text": "..."}, ...]`.
5. **The face:** `studio/run 'python3 $S/scripts/face_track.py $P/assets/wide.mp4 --out $P/build/face.json'`, and the head's place on a frame 1920 px high for `head=`.
6. **The plan**, before any code: `STORYBOARD.md` in the project (`kit/PLAN.md`). Show it.
7. **Build:** write `$P/reel.py`, starting from the example of the style, and look at every still: `AR_DRAFT=1 studio/look <name>`. Fix every remark the builder prints.
8. **Check and preview:** `studio/check <name>`, `studio/motion-check <name>`, then a small preview (the style's guide has the command). **Wait for the person's OK.**
9. **Final:** `studio/final <name>`. Nothing is ever posted without the person's yes.
   The quality check at the end was made for the editor's own styles. `bq_speaker`, `bq_graphics` and `bq_captions` often say FAIL here: the speaker stands in a window, the pictures come to rest, and it cannot read Arabic. Judge those three with your own eyes; every other FAIL is real.

The **Mascot** style has no take to cut: a script instead of steps 2 to 5, see its guide.

A project with a speaker needs `assets/wide.mp4`, `assets/voice.wav`, `build/words.cut.json`, `build/lines.json` and `build/face.json`. Titles, captions and cards stay between y 220 and 1440, clear of the buttons of Instagram, TikTok and YouTube.

## What is where
| here | what |
|---|---|
| `styles/` | the four styles: guide, builder, drawings, overview pictures |
| `kit/` | what they share: the kit for Arabic and Latin videos with its fonts, [how to plan](kit/PLAN.md), [how things move](kit/MOTION.md), [one page that stays](kit/STORYBOARD.md) |
| `sounds/` | the sound list and its downloader ([README](sounds/README.md)) |
| `examples/` | one worked example per style |
| `tests/` | the look check, see [CONTRIBUTING.md](CONTRIBUTING.md) |

| command | what it does |
|---|---|
| `studio/run '<command>'` | any command with the right tools |
| `studio/look <name>` | builds a project and makes stills of every scene |
| `studio/check <name>`, `studio/motion-check <name>` | checks of a preview: sound, black or frozen pictures; movement |
| `studio/final <name>` | the final video and its quality check. With a `trials.json` also five more full versions for Instagram trial reels ([rules](tools/trials/TRIALS.md)) |
| `studio/slot '<command>'` | the same as `run`, for heavy jobs: two at a time |
| `studio/proof <name> <page> <url> --find "exact words"` | photographs a public web page and marks the words you quote ([rules](tools/proof/README.md)) |
| `studio/measure <study> <video> ...` | measures the edit of finished reels: cuts, captions, pace, colours ([details](tools/measure/README.md)) |
| `studio/sharpen <picture>` | makes a small still picture larger and sharp. Not for faces or text ([rules](tools/sharpen/README.md)) |
| `studio/looks` | do the styles still look as approved? |
| `studio/private` | makes your private folder, or adds what is missing, and says where it is |

3D objects in Red Stage: [tools/three](tools/three/README.md).

## Your own style
Don't change these four: add one, in your private folder. There are two ways.

**Stand on one of the four** when you want other colours, another figure or other words. It holds only what is different, so it also gets every improvement of the original. `private/styles/acme/acme.py`:

```python
"""Acme: the Mascot style in our colour, with our figure."""
import os, sys; sys.path.insert(0, os.environ["STUDIO"] + "/styles/mascot"); from mascot import *

class Acme(Mascot):
    def __init__(self, project, **k): super().__init__(project, **{"color": brand("#0F9D58"), **k})
```
A video uses it with `sys.path.insert(0, os.environ["RETOOK_HOME"] + "/styles/acme"); from acme import *` and `D = Acme(P)`. In Red Stage you can set the theme and the fonts like this (`theme=`, `main=`, `accent_font=`).

**Make a copy** when you want to change the drawings: `cp -R studio/styles/red-stage private/styles/acme`, then change the copy. It works from there as it is, but it no longer gets the improvements of the original. Another main colour for Red Stage is real work: its red is drawn into the pictures in several shades, so look at every scene afterwards.

Next to the code, `STYLE.md` says what it is for and what is different. A line in `private/NOTES.md` makes Claude find it.

**From something you like:** put reels in `private/references/`; `studio/measure` turns them into numbers to start from ([how](tools/measure/README.md)). Copy a way of editing, never a person: not their name, face, logo or footage.
**Useful for everybody?** Offer it here ([CONTRIBUTING.md](CONTRIBUTING.md)), without your names and pictures.

## What stays private
- Git ignores `private/`. It is also a git repository of its own, so git here cannot take a file from it, not even with `git add -f`, and `git clean -fdx` leaves it alone. (`git clean -ffdx`, with two f, deletes it.)
- Before each commit and each push, a check on your computer looks for files of that folder and for the words in `private/never-public.txt`: in the changed lines, file names, messages, the author and the branch name. It stops when it finds one. The list starts empty: add your names. It cannot look into pictures.
- There is no copy of it anywhere else, so back it up yourself. A private repository works for styles, notes and pictures; footage, voices and videos are left out there.

## Update
```bash
git -C ~/retook-editor pull --ff-only && bash ~/retook-editor/studio/setup.sh
```
Your private folder is not touched. Look at the stills of one of your videos afterwards.

**To uninstall, first move `private/` somewhere else:** it holds your videos and styles. Then delete the repository folder and the links to it: `~/.claude/skills/ghost-editor`, `~/.claude/skills/zernio-publish`, `~/.agents/skills/zernio-publish`, `~/.codex/skills/ghost-editor` and `~/.cache/mlxw-turbo`. The renderer's Chrome is in `~/.cache/hyperframes`, the Arabic speech model in `~/.cache/huggingface`; other programs may use those two as well.

## Licences
The code: MIT, like the editor (`../LICENSE`). Fonts, 3D, sounds and what the styles were studied from: [CREDITS.md](CREDITS.md).
