# Measure a video's editing style

`studio/measure <study name> <video> [<video> ...] [--lang ar|en|fr...]` writes to `projects/_studies/<study name>/` in your private folder. Keep the videos themselves in its `references/`. Nothing is uploaded. It takes video files only and downloads nothing: ask the person for the file, or for their yes before downloading a public video. Studies stay on your computer: they contain other people's pictures, so never commit one.

## From a video to a style
1. Take **three or more** videos by the same person. One video shows an edit, three show a style. `RANGES.md` tells what is steady (the style) and what varies (the content).
2. Read `REPORT.md`, then look at `hook.jpg` (first 3 s) and `sheet.jpg` (a frame at every change). Write down what no number shows: which graphics there are and on which kind of line, fonts, how things come in, where the face returns, what the first and last frame do.
3. Write `styles/<name>/STYLE.md` like Red Stage's (in your private folder): mark every rule [M] measured, [S] seen on the sheet or [K] our choice. Keep the shared rules: footage as filmed, titles and captions between y 220 and 1440.
4. Show stills first, then a preview. It is a style only when its owner says so. Copy the way of editing, never the person's name, face, logo or footage.

It also works on your own finished reels, to compare them with a reference.

## How far to trust it
Tested on two finished reels whose edit is known and on made-up edits:

| measure | result |
|---|---|
| hard cuts | all found, none false (cuts, jump cuts and zooms) |
| zoom at a cut | 1.20 and 1.40 for made-up 1.2x and 1.4x |
| slow push of the whole picture | 2.49 % a second for a made-up 2.5 %. A push of only the graphic is not seen |
| cross-fade | one of 0.5 s found. Wipes and slides are not tested |
| how long a caption stays | within 0.03 s |
| something new on screen | a low count: about 9 of 10 it counts are real, but it finds about 65 to 75 %. Compare it only with other measured videos |
| words a minute, Darija | within 6 % |

Not measured: sound effects, music style, font names, kinds of graphics. Arabic uses the Arabic speech model when it is installed (`setup.sh --arabic`), otherwise whisper, which is poor in Darija: then don't use the words a minute. Text examples can have reading mistakes.
