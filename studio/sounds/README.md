# Sounds for motion graphics and talking-head videos

161 sounds in 30 families: 133 new ones here, the rest from the editor's own library. The files are not in this repository (the licence does not allow it): `setup.sh` downloads them to your private folder. `manifest.json` lists them with source, licence and level.

| Family | Use it when | Versions |
|---|---|---|
| `whoosh-soft` | small text or card slides in | 5 |
| `whoosh-fast` | a quick move, a cut to a card | 8 |
| `whoosh-big` | a full-screen change, a title | 6 |
| `zoom` | punch-in, the window grows or shrinks | 5 |
| `swipe` | a phone screen or a list row slides | 4 |
| `pop` | a word, chip or icon appears | 8 |
| `click` | a button, a selection, a row | 7 |
| `mouse` | a cursor clicks | 4 |
| `tick` | a step, a counter, a progress bar | 5 |
| `key` | one key press | 5 |
| `typing` | text types itself | 6 |
| `notify` | a notification or message arrives | 6 |
| `panel` | a panel or menu opens or closes | 5 |
| `success` | done, correct, saved | 4 |
| `error` | wrong, rejected | 3 |
| `paper` | a sheet slides, a page turns | 10 |
| `crumple` | paper crumpled | 3 |
| `tear` | paper torn | 3 |
| `marker` | marker or pencil draws | 9 |
| `stamp` | a stamp or label lands | 6 |
| `camera` | a photo, a freeze | 5 |
| `focus` | the lens searches, a detail is framed | 2 |
| `impact` | a big word or card lands | 6 |
| `bass` | weight under an impact | 5 |
| `riser` | tension that ends on the reveal | 8 |
| `shimmer` | the good idea, a highlight | 7 |
| `glitch` | digital error, AI goes wrong | 6 |
| `rewind` | stop, go back | 3 |
| `data` | AI is thinking, numbers run | 4 |
| `money` | price, sale | 3 |

## In a video (`kit/ar_kit.py`)
- `R.sfx("pop", 12.3, "list item")`: picks the next version; its loudest moment lands on the movement that starts at 12.3 s.
- `R.title(t)`: big whoosh into an impact, for a full-screen page. `R.reveal(t)`: riser that ends on t, impact, low weight. Once or twice a video.
- `db=-3` makes one quieter. `ArReel(P, sounds="classic")` keeps the editor's own single files.

## Rules
- A sound needs a movement on screen. No movement, no sound. Plain cuts stay silent.
- Aim for 5 to 9 sounds per 10 s in busy graphic styles, 2 to 4 in calm ones. The voice is always louder.
- `bass` is almost silent on a phone speaker: always put an `impact` with it.
- Match the style: clicks, swipes, typing and notifications for Clean OS; marker for Whiteboard; paper, stamp and tear for Halftone Dossier; impact and whoosh-big for Caption News; few, dry sounds for Swiss Grid.

## Add or remove
Edit `KIT` in `get.py` (`mk:<id>` Mixkit, `fs:<id>` Freesound CC0 only), then `studio/run 'python3 $STUDIO/sounds/get.py'`.
Listen: `studio/run 'python3 $STUDIO/sounds/audition.py ~/Desktop/sounds.html'`.

## Licences
- Mixkit Sound Effects Free License: free in social posts, ads and commercial videos. Don't share the sound files themselves, put them in a template, or register them as yours.
- Freesound: only CC0 (public domain); `get.py` checks each sound's page. The source and licence of every file are in `manifest.json`.
