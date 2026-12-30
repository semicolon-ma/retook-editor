# One page that stays

Graphics that move like a camera: things are added to one page, make room for each other, hide, come back and turn to colour, while the view comes closer, slides on and goes back out.
For all studio styles. Tools: `storyboard.py` in this folder (every call is explained in the code). What is special to a style is in its own `STYLE.md`, "One page that stays".

## When
- **A chapter where one thing grows**: texts become a style, a price becomes an income, two calendars become one. 7 to 14 s, three to six spoken lines. One or two such pages in a video; the rest stays as each style does it: one picture for one idea.
- **A closer look at a ready picture** (`camera`): the view goes to the part the voice names, and back. One move in, one move out at most.
- Not for a list of things that have nothing to do with each other, and not to make a weak picture more lively.

## Plan it first
Write one line per spoken line: what is **added**, what **makes room**, what **hides or turns sharp**, where the **view** is. Then check:
1. **One object for the whole chapter.** The page must make sense as one drawing at the end, seen from far.
2. **Make room before you add.** What is there shrinks or moves aside in the same movement that brings the new thing.
3. **Come closer on the part that is being said, then go back out.** Two or three moves of the view in ten seconds.
4. **Hide with a reason:** the answer stands there out of focus and turns sharp on its word. What is not talked about steps back (`dim`), what is done goes (`gone`).
5. **Grey first, colour on the word** (`show`).
6. **It stands still half of the time.** The build prints how much; under 45 % it says `MOVES TOO MUCH`.
7. **Never moves:** the title, the captions, the speaker and the ground.
8. A name must stay readable after it became small: about 28 px on the page. Write it larger from the start.

## The calls
A part is its drawing around 0,0 with its width and height. A piece inside a drawing that moves by itself is a `bit("name", svg)`; a line that draws itself is a `trace_("name", path, colour, width)`.

| call | what it does |
|---|---|
| `put(n, x, y, z)` | where a part stands when the page opens |
| `row(t, a, b, c)` | side by side in reading order; the new one comes in when the others have made room |
| `room(t, a, b, new=c)` | a and b become a small row at the top, c comes up from below in the same movement |
| `to(n, t, x, y, z)` | one part moves or changes its size |
| `rise(n, t)` | a new part comes up from just below |
| `hide(n)`, `reveal(n, t)` | there but out of focus; sharp on its word |
| `show(n, t)`, `off(n, t)` | a bit appears where it stands, or goes: the coloured version of something grey |
| `dim(t, n)`, `light(t, n)` | steps back; full light again |
| `gone(t, n)`, `back(t, n)` | away, out of focus; shown again |
| `trace(n, t)` | the line draws itself |
| `look(t, n)`, `look(t)` | the view goes to a part, a list of parts or a point; without one, back to the whole page. The slide and the zoom are one movement of 1 to 1.9 s |
| `everything(t)` | back out until every part that is lit is in the picture |
| `open(n)` | the view the page starts with |

Two storyboards one after the other: `K.push(old, new)`. The old page is thrown out sideways, the new one brakes in, in the reading direction. Only between storyboards; every other change of picture stays as the style does it.

## What the build says
| it prints | do this |
|---|---|
| `MOVES TOO MUCH` | leave a move out, or let two happen together |
| `ONE ON THE OTHER` | two parts overlap when the view has stopped: move one, or `over=("name",)` if it is meant so |
| `TOO LATE` | a part still moves when the page goes: earlier, or a longer page |
| stops: `the move before it ends at ...` | one part gets one move at a time |
| stops: `the view is still moving when the page goes` | start the last look earlier |

Then look at it in stills, in the middle of the moves too and not only at the end: `studio/run 'cd $RETOOK_HOME/projects/<name> && $S/scripts/hf.sh snapshot --at 14.0,14.7,15.2 --no-end --describe false -o build/look'`.
