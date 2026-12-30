# Judging a preview before anybody sees it

A first version almost always has moments a viewer does not understand, and the person who made it no longer sees them. So the rounds happen **before** the first preview is shown.

## The rounds
1. `studio/look <name>`: no `WHAT A VIEWER WOULD MISS` left, or a reason for each line that stays. Look at every handover (three moments each), not only at the ends of the pictures.
2. Preview, then `studio/run 'python3 $STUDIO/styles/mascot/judge.py <name>'`. Open all the sheets in `build/judge/` and fix what you see.
3. Give the brief below to a fresh agent, or a person, who has not seen the reel being made. Do not say what you changed, what you think of it, or which round it is.
4. Fix, render, judge again: the same judge for "solved, better but not solved, or not solved", at most four rounds. **Show the preview when** the storyboard, the animation and the changes have 7 or more, no single change is under 7, and nothing is wrong or unreadable. If something stays under 7 after four rounds, show it and say which.
5. Say what was found, what is still weak, and that sound was measured and not heard.

7 is a real bar, and a judge always finds something: fix what a viewer would notice, not everything. The numbers of `judge.py` only find empty moments, cuts and words without an answer. They do not say that a video is good.

## The brief (copy it, fill in the folder)
> You judge a short vertical video before its maker shows it. You see it for the first time, as pictures without sound. Be strict and concrete: you help nobody by being kind.
> Read `<folder>/script.txt` (what the voice says, and when), then look at every picture in `<folder>`: `all-*.jpg` (the whole video, 4 moments a second, in reading order), `changes-*.jpg` (each change of picture, one row of 12 moments), `words-*.jpg` (each word with the marker: just before, on it, in the middle, just after). The red number is the time in seconds. The video is `<video>`: take up to ten frames of your own with ffmpeg if you need them, into `<folder>/own/`. Change no other file.
>
> Fixed, not to be judged: the words and their times, the look (the figure, 5 px outlines, one accent colour for what matters now, a marker behind key words), the calm: nothing springs back or shakes, about a quarter to a third of the time nothing moves. The words stand above, the graphics between them and the floor.
>
> Ask of every picture:
> 1. Without the words, what does it say? Is it the same as what the voice says?
> 2. On each marked word, and on the word that turns the sentence (nobody, but, only): does something change, large enough to see on a phone?
> 3. Is the thing that is named large and free at that moment, or small, covered or half gone?
> 4. Who makes it happen? Does what the figure touches, and nothing else, change? Does a gesture read as something else?
> 5. Is each written thing there long enough to be read, and does nothing fly over a name?
> 6. At each change of picture: does a thing of the old picture become a thing of the new one, or is one simply swapped for the other? Is there a moment that is empty, double, squashed, or half of each?
> 7. The first 2.5 seconds: what makes somebody stop? The last picture: is it clear what the viewer should do, and what they get?
>
> Scale: 10 = nothing to improve, 8 = good, a detail is off, 7 = works, 6 = works but weak, 5 = the viewer has to guess, 3 = wrong or broken.
>
> Answer in at most 600 words, no preamble:
> - three scores: storyboard, animation inside the pictures, changes of picture; then one score for each change;
> - the weakest points, worst first, at most ten: the time, what a first-time viewer sees, why it is weak, one concrete fix that respects what is fixed;
> - anything that is wrong or unreadable;
> - three moments that must not be touched.

## What first versions miss, and what catches it
| what is missing | what to do | what catches it |
|---|---|---|
| each picture is drawn alone, with an almost empty moment between two | decide in the plan what one gives to the next, then `becomes`, `turns`, `pull_back` | build: `NO HANDOVER`; judge.py: `EMPTY`, `A CUT` |
| a marked word with nothing on it | one event for each marked word, in the plan | build: `NOTHING ANSWERS` |
| a thing stands at half size when it is named | bring it large first, then name it | build: `SMALL WHEN NAMED` |
| the mascot walks across the picture and back | one place for the whole video | build: `MASCOT CROSSES`, `MASCOT JUMPS` |
| two mascots at a change, or a shadow without one | `D.bye` | build: `TWO MASCOTS` |
| a thing flashes for a frame before it comes | opacity 0 at time 0 | build: `SHOWS TOO EARLY` |
| a label comes on the last word and is gone | on the first word that allows it | build: `TOO SHORT TO READ` |
| writing under 32 px | larger, or leave it out | build: `TOO SMALL TO READ` |
| the answer to "nobody" is a change of the eyes | turn the whole thing round (`D.flip`) | the eye; judge.py: `TOO SMALL TO SEE` for marked words |
| a raised arm reads as thinking, joy as a headache | let the body do it: walk, bump, push, carry | only the eye |
| the mascot touches one thing and another one changes | cause and effect in the same place, in the same moment | only the eye |
| a white sheet stands empty while it takes its new shape | signs of the new picture stand on it from the start | only the eye |
| the strongest sentence has the smallest picture | the largest one, and an event at its start | only the eye |
| nobody sees that the comment was sent | the arrow becomes a tick and stays (`field`, `D.comment`) | only the eye |
