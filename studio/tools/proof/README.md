# Real pages as proof

When a line states a fact, a number or a news item, or names a product, show the real page with the words marked. It is stronger than a drawn card, and it keeps us honest: the tool stops when the words aren't there.

## How
1. Find the page: the original source first (the maker's own site, the official notice, the study), then a well-known newspaper. Not a repost.
2. `studio/proof <project> <name> <url> --find "exact words on the page"`. Up to about 8 words read well in 3 seconds. A second `--find` marks a second place on the same card. `--top` shows the logo and headline with nothing marked.
3. **Look at `assets/proof/<name>.check.jpg`**: right place, readable, nothing private, no strange advert beside it.
4. In a Red Stage video: `K.proof("p1", t0, t1, "<name>", t_mark=<time the speaker says it>)`. `t_mark=[t, t]` for two places, `tone="green"` for good news, `zoom=False` to stay still. Give it 2.5 to 4 s.
   Another style: use the `.png`, and the `marks` in the `.json` (x, y, width, height of every line, 0 to 1 of the picture).
5. Tell the person which pages are in the video. `assets/proof/SOURCES.md` lists address, date and words.

## Rules
- The page must say what the speaker says **at that moment**. If it doesn't, tell the person; never bend the title or crop away a "not", "may" or "until".
- The page stays in its own language. The title above it carries the meaning in the video's language.
- Check the date: the tool prints it when the page gives one. Old news shown as new is not proof.
- A few words and the headline, not a whole article: it is someone else's text.
- No private people's posts, names or faces without the person's yes.
- It never signs in, accepts cookies or gets round a bot check. Cookie banners and floating bars are only hidden in our picture. When a site refuses, ask the person for a screenshot and use `K.obj`.
- One or two real pages a video. Every line as a web page is a slideshow.
