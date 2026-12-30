# Trial versions: one approved reel, six full videos

Optional. After a preview is approved, make the final video **and** five more versions of it for Instagram Trial Reels (the approved reel is version A). **Every version is the full video; what changes is the design of the graphics.**
`studio/final <project>` does it when `projects/<project>/trials.json` exists; without that file it renders the one final video. What this page says about Instagram was checked in December 2026 and can change.

## The rule
**Full in all six:** every line of the approved cut, the ending last, the same length. Nothing is dropped, sped up or cut shorter. Short versions only when they are asked for.

**Different in each version**
1. **The component design, on every graphic of the reel.** The same line gets another component or a clearly other layout: other objects, other arrangement, other movement. Another colour, size or corner on the same
   component is not enough. Give each version one design family and keep to it, so it reads as one reel:

   | | family | what the graphics are |
   |---|---|---|
   | A | as approved | |
   | B | app windows | terminal, browser, settings, switches |
   | C | phone | lock screen, chat, notifications, search |
   | D | documents | page, letter, marked text, stamp, calendar |
   | E | map | one drawing that grows through the reel: nodes, road, timeline |
   | F | big type | the key word or number as the picture, with one symbol |

   A 3D object (`K.solid`, scene 26) can stand in for a drawn icon in any family.
   These are starting points. Choose families that fit the talk, and take components the approved reel didn't use.
2. **The first picture and its title,** complete on frame 0. This is what decides if people stay.
3. **The first spoken line, where the talk allows it:** move one strong line to the front with `order` and keep all the others. It must make sense alone, and what follows must still make sense: listen for "this",
   "that's why", "and now". If no line can move, keep the order.
4. **The post caption,** written for that opening.

**The same in all six:** the style itself (colours, fonts, title on top, speaker window, captions), voice and face as filmed, music. New components follow its `STYLE.md`.
Titles only say what the speaker says or what was checked.

**Never a difference:** crop, zoom, mirror, speed, grain, border, caption font, file data, a re-export.

## The risk to know
- Instagram's Help page: "Your trial reel may get limited reach if Instagram detects that you've previously shared the same content." https://help.instagram.com/1013292530224018
- Six full videos share the same voice and words, so they are closer to each other than versions with other content. Another opening line and other graphics lower the risk; nobody outside Meta knows by how much.
  So post them days apart, best opening first, and stop at the first warning (below).
- What would help most: extra opening lines recorded by the speaker, 3 to 5 seconds each.
- Skip rate tells which opening works. Design can only show in average watch time, and small gaps there are noise.

## How to make them
1. After the OK on the preview, write `projects/<name>/trials.json` (format: top of `trials.py`): `ui` says in one sentence how the graphics differ, `order` lists all lines. The tool refuses a version that
   misses a line, moves the ending, or has the same `ui` as another.
2. `studio/run 'python3 $STUDIO/tools/trials/trials.py prep <name>'` prepares picture, voice, words and cut-out in each version's order and prints the word times from 0.
3. Write `trials/<ID>/reel.py`: a complete reel in the same style, `music=None` (the approved music goes on top at the end). Use the words' new times. Show the full-screen face on the same words as the approved reel:
   the speaker's cut-out is reused, and a new one takes about 1.2 s per frame. `trials/common.py` can hold drawings that several versions share.
4. `studio/look <name>/trials/<ID>` for stills; look at all of them, two versions at a time.
5. `studio/final <name>`: final video, quality check, then the versions, their checks, `build/trials.jpg` and `finals/trials/POSTING.md`. What is current is kept. Every version is a full render, so run it in the background.
6. In `build/trials.jpg` every column is one line and every row one version. Go down each column: if two graphics look alike, redesign one.
7. The last step (`listen`) transcribes every join and looks for the words around it (Arabic). A `?` needs a look at the text it prints; numbers and names are often spelled another way.
8. Show the sheet and the videos, with each version's design and every new title.

## Posting (the person does it, or says yes to each post)
- Account: public, 200 followers for a professional account or 1,000 for a personal one.
- **Edits on Mac** (since November 2026): open the video, Export, Share to Instagram, switch on **Trial reel**. On the iPhone: export from Edits to Instagram, then switch on Trial there. Exact button names may differ.
- **Automatic sharing off** in Trial settings. It stays on for every later trial until it is switched off.
- One a day at the same hour, the approved reel last. Post the trials before the reel goes on the profile.
- If "looks like something you've shared before" appears, or Instagram refuses a trial: stop the series, don't retry.

## Reading the result
- Read each trial after 72 hours and compare trials only with trials.
- Winner: the lowest skip rate, if its average watch time is not worse. Sends per reach decides a tie. Views alone are noise: the same video posted twice can get quite different numbers.
- Under about 500 views per version: no decision. 500 to 1,500: trust only gaps of about 10 points in skip rate. Above that: 5 points.
- Publish the winner from the trial itself (View insights, Share to everyone), not as a new upload.
- Keep an opening type as a habit only after it beat version A on about three reels.
