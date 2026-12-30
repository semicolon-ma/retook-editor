# Plan first

A style decides the look: colours, titles, captions, the speaker's place. The plan decides what the pictures say and how one leads to the next. Many of these ideas come from the skill `motionmaxxing` (`../CREDITS.md`).

## Before building
Write `STORYBOARD.md` in the project folder:
1. **The idea in one sentence,** with one thing that lives through the whole video: an object that is shown, goes wrong, and comes back changed.
2. **One table row per scene:** time, what is said, the picture, and **how it hands over to the next one**. "Fades out, next one fades in" is not a handover. Good ones: the same object goes on, the camera steps back and shows more, something opens into the next picture, something thrown away makes room.
3. **Show what happens, not a label for it.** Not the words "it doesn't work", but the thing not working.
4. **One moment that is the point,** and at most a quarter of the scenes are loud. Leave half a second of quiet before it.
5. **Same direction, same meaning.** What is kept always goes the same way, what is thrown out goes the other way.

## While building
- An important thing lands on its spoken word: it starts 2 to 4 frames early and the sound is on the landing.
- Things arrive fast and slow down; they leave slowly and speed up. Whole words, never letter by letter.
- A hit has an effect: what is hit gives way, then settles. One springy thing per video, at most.
- Never an empty picture between two scenes, and never the same glow under all of them.

## Before anybody sees it
1. `studio/check <project>`: loudness, black or frozen pictures, the last frame.
2. `studio/motion-check <project>`: the checks of `motionmaxxing` that are fair for these styles, and a sheet of frames in `build/motion/sheet.jpg`. It needs that skill in `~/.claude/skills/motionmaxxing` (https://github.com/Tejashmakwana/motionmaxxing). Without it, follow this page anyway.
3. **Look at the sheet yourself.** Can you tell each scene with the words covered? Does each one come out of the one before? Look at the half-second around every change of scene too: that is where the mistakes hide.
4. Write `NOTE.md` in the project: the idea, what is real and what is made up, what is still weak. Say the weak points when you show the video.

## Where these styles differ from that skill
- The amount of movement is not a target. Captions stay: most people watch without sound. The last page may stand for 2.2 s, because the question has to be read.
- Its checks `C7`, `D1`, `V4`, `C5` and "the last scene under 25 %" take captions, titles and soft scene changes for mistakes: `motion-check` leaves them out.
