# Red Stage

Say **"edit it as Red Stage"**, and add "dark" or "light" for the background.

A calm, clean explainer: the idea is drawn on a stage at the top while the speaker talks from a window at the bottom. One picture stands for two or three spoken lines.
It suits videos that explain, teach or list something. It does not suit a personal story told to the camera, or a script with nothing to draw.

- **Builder:** `redstage.py` (`RedStage`, on top of `kit/ar_kit.py`), with `drawings.py` (drawing kit, icons), `pictures.py` (36 ready pictures), `moving.py` (54 moving graphics) and `pics/` (3D objects as pictures).
- **Start from** the worked example: `examples/red-stage/reel.py`.
- **See it all:** `scenes-dark.jpg`, `scenes-light.jpg`, `pictures.jpg` and `moving.jpg` in this folder.
- **Languages:** Arabic (Darija) by default, `lang="en"` for languages in Latin letters. Everything turns with the reading direction.

**The look is locked:** the three floors, red as the main colour, fonts and sizes, the drawings, the calm rules, the five beats, the map, the sound levels. `studio/looks` tells when a change alters it (`../../CONTRIBUTING.md`).
**Chosen for each video:** dark or light, which scenes, the words on screen, the music, where the face comes back, where the quiet windows are. A wish for one video stays in that video's `reel.py`.

Where a rule comes from: **[M]** measured on reels of this kind, **[J]** taught in public tutorials, **[K]** our choice, **[C]** the calm rules, which win where two disagree. Sources: `../../CREDITS.md`.

## The calm rules [C]
The builder follows them by itself; the plan (rule 1) is up to you.
1. **One picture = one idea = two or three spoken lines**, 3 to 6 s, never under 2.5 s. The build prints `TOO SHORT`, and `TOO LATE` when a part is still arriving as its page goes: the last part needs about a second on the page after it lands.
2. **One new thing a second, then rest.** The story takes about three quarters of the picture's time; for the rest nothing moves. The build prints `TOO BUSY` and, after 3 s without anything new, `TOO STILL`.
3. **Room around the graphic.** It is about 740 to 800 px wide, with about 140 px free on both sides (in the light theme about 10 % smaller, so that it stands free inside its dark screen). Only a floor, a road or a line may run on, and it fades out at the edge.
4. **Smaller words that wait.** The whole phrase stands there in a pale tone (34 %) and every word turns on when it is said.
5. **Full movement.** A new picture comes in from the side, from close, from far or from below, and the old one leaves the same way: `via=` on most scenes, `K.fx.via(id="dive")` on all of them. A part arrives fast and slows down; one strong moment a video (`K.fx`). All calls and rules: `../../kit/MOTION.md`.
   Nothing springs back or flickers, only one thing at a time travels far, the captions and the speaker stand still. `motion="calm"` gives a quiet version: a picture fades in where it stands. The view may move, but only as in "One page that stays".
6. **A loop ends with the story** (flames, sparks, a radar): it slows down and stands still.

## One page that stays
Graphics that move like a camera. The plan, the rules and every call are in `../../kit/STORYBOARD.md`: read it before you plan one. Here:
```
B = K.story("p1", 13.86, 27.67, {"a": (svg, 312, 460), "b": (svg, 312, 460), "style": (svg, 800, 420)}, "texts, then your style")
B.put("a", 540, 372, 1.24); B.row(14.36, "a", "b"); B.room(17.1, "a", "b", new="style"); B.look(18.6, "style"); B.reveal("n0", 19.5); B.everything(26.3)
K.push("s0", "p1")                                        # from the map to the storyboard, in one throw to the side
K.camera("b1").look(34.5, (540, 370), 1.24)               # a closer look at a scene that is already there
K.spine("s0", 8.76, 13.86, STEPS, focus=1, whole=11.15)   # the whole map with hidden names first; the view goes to step 1 at 11.15
```
- The board is 1080 x 720, the middle of the view (540, 345). In Arabic a row runs from right to left and the next storyboard comes in from the left.
- `camera` works on the scenes drawn in one piece. It stops with a message for those with a layer of their own (`orbit prompt audience hub proof solid`).
- The page counts as one picture for the calm rules, so it may stay longer than 6 s; the build leaves it out of that average.
- On the light theme the page moves inside its dark screen; a push takes the screen along.

## Rules that make it this style
1. **Three floors.** Title at the top, one graphic in the middle, speaker window at the bottom with the head and hands coming out over its top edge. [M]
2. **One idea, one picture**, for two or three spoken lines. Never leave a scene up after its idea is over. [C]
3. **One new thing a second, then rest.** [C]
4. **One theme per video.** Dark for ideas and concepts, light for tool tutorials. [M]
5. **Red is the main colour, and only for the one thing to look at.** Everything else is black, white and grey. Green = only what is fixed, right, growing, or in the speaker's own voice. A mark that is neither good nor bad is white (black in the light theme).
   No other accent, except a tool's own logo. Never blue. [M, K]
6. **Short titles, two typefaces.** 3 to 7 words on two lines, heavy sans, the key words in a serif italic, on the last line, with a red underline or a red box. One thing moves at a time. [M, J, K]
7. **Tiny captions.** Up to four words at a time, right above the speaker's head: they wait in a pale tone and each one turns on when it is said. [C]
8. **The face comes back.** Full-screen face for 2 to 7 s when the topic turns; 11 to 31 % of the video, about 21 % on average. Hard cuts, no transitions. [M]
9. **A map that returns.** One big graphic of the whole idea (loop, numbered line, funnel). It is in the hook, comes back for every chapter with the camera on the next number, and is whole at the end. [M]
   It is teased in the first 10 s (numbers sharp, names hidden), the part that is done lights up red, and the whole map stays about 3 s near the end so that people can save it. [K]
   A visit to the map needs its 2.5 s too: when the line about a step is short, let one visit cover two lines, or go straight to that step's own picture. [C]
10. **Last page = "Comment «word»"** with a picture of what they get. [M]

## The five beats of the video [K]
Fit them to the script, never change what the speaker says.
1. **Open on the mistake (0 to 5 s).** The first frame is complete: big title, the object, the wrong line marked red. Show something that happens to the viewer, not the topic. Then a close look, a short silence and a verdict (`email` with `stamp`).
2. **Say the problem eye to eye**, full-screen face.
3. **Tease the map before 10 s** (`spine(..., teaser=True)`): how many steps, names hidden. Then one step at a time; bring the hook's wrong line back in one of them.
4. **Show the proof at 70 to 80 %** (`compare`): the same object before and after. This is the peak, so the second before it is quiet.
5. **End on what to save and what to answer.** The whole map for 3 s, then one easy question. The last picture is the first one again with a gap in it (`first="? ? ?"`), so the video loops.

The builder prints `EMPTY FIRST FRAME?` and `THE MAP COMES LATE` when beats 1 and 3 are missed. A video without steps skips the map, not the other beats.
Example sentences, emails and messages on screen: use the person's real ones when there are any, otherwise write some and say so.

## Numbers (1080 x 1920)
| part | value |
|---|---|
| title | from y 232, 56 px and 78 px (first and last title 60 and 88), serif x 1.16; low enough that TikTok and Instagram buttons don't cover it |
| graphic | centre y 832, between 537 and 1130, x 140 to 940; the board is 82 % of its drawn size (`BOARD`) |
| caption on the stage | top y 1216, 50 px |
| caption on a full-screen face | top y 1304, 60 px |
| speaker window | x 70 to 1010, top y 1400, radius 42, runs off the bottom |
| head over the window's edge | about 64 px (`CARD["hair"]`) |
| last frame | held 0.6 s after the voice: look at the last second of every preview |
| dark ground | rgb(11,10,11), dots 18 px apart, soft light behind the graphic |
| light ground | rgb(228,228,228), faint grid that fades in the middle; the graphic is on a dark rounded screen, x 96 to 984, y 536 to 1106, because the drawings are made of light on black |

The speaker's lower face sits under TikTok's text at the bottom. That is part of the style. Titles, graphics and captions stay inside y 220 to 1440.

## The 28 scenes and when to use them [1 to 17: J, 18 to 28: K]
All take `(id, t0, t1, ...)`; what each argument means is in the text under its name in `redstage.py`.
| # | scene | use it when the line is about | call |
|---|---|---|---|
| 1 | a framed print on a string: one real object or document | proof, credibility, a thing you name | `obj` |
| 2 | a phone in the air, with likes or a tag | a video, a reel, an app | `phone` |
| 3 | balls circling one thing, passing before and behind it | creators, many examples, many sources | `orbit` (`pick=` one turns red) |
| 4 | numbered bars, or a 3D funnel | "three things", stages, progress | `rows`, `funnel` |
| 5 | a sheet of text, the bad line runs off the page | a script, an email, good against bad wording | `script` |
| 6 | a line that breaks out of its frame | growth, a drop | `graph` |
| 7 | a badge on a red ribbon | a personal brand, an account | `profile` |
| 8 | prompt box; the arrow to the answer breaks when it does not work | what to type to Claude or another AI | `prompt` (`cross=`, `reply=` the stiff answer) |
| 9 | a tube that fills from ball to ball, 2 to 7 steps | a workflow, an automation | `pipeline` |
| 10 | a hand of cards, one jumps up in red, 2 to 4 | a choice | `chips` |
| 11 | a full crowd turning red, or a magnet that pulls the right people | the audience, who reacts, who is right for you | `audience` (`t_red=`, `t_pick=`) |
| 12 | a brain that opens, one half lights up | what the viewer (or the AI) thinks or remembers | `brain` |
| 13 | thick pieces closing a ring, 1 to 4 | how things relate to one centre | `hub` |
| 14 | the map: a road in the shape of an 8 with numbered pins, or a road to the horizon with signs | the whole method and where we are in it | `spine` (up to 4 steps: `teaser=True`, `focus=n`, or neither for the recap), `road` (any number) |
| 15 | a wall calendar, a red ribbon runs over the days | days, months, a habit | `calendar` |
| 16 | your own drawing | an abstract idea no scene covers | `free`, or `art` + `into` in the look of this style |
| 17 | a comment bubble with a gap, the word types itself in | call to action | `cta` |
| 18 | a letter out of its envelope, one line marked, a rubber stamp | the mistake, the hook, the last page | `email` (`zoom=`, `stamp=`, `tone="green"` when it is right) |
| 19 | the red layer is pulled off, the green one is under it | the same message before and after: the proof | `compare` |
| 20 | torn strips, a red pen marks and names each | what is typical of a style | `marks` |
| 21 | a slab that cracks in two, others crossed out | what to stop saying or doing | `strike` |
| 22 | a flat red voice goes in, a green wave comes out | reading aloud, saying it another way | `aloud` |
| 23 | pages landing one by one, a red clip holds them | collect examples, texts, sources | `pages` |
| 24 | papers falling into a red folder | save it all in one file, tool or skill | `collect` (`name=` the word on the folder) |
| 25 | a real web page; the quoted line lifts off it and gets marked | a fact, a number, a news item, a tool's own page: anything a viewer could doubt | `studio/proof`, then `proof` (`t_mark=`, `tone="green"` when it is good news) |
| 26 | one glossy 3D object on a lit stage, turning slowly | the one thing the line is about: time, a target, a star, a tool's logo | `solid` (an icon name or an `.svg`; `t_spin=` a full turn on the word, `tag=`, `tone="green"` / `"ink"` / `"own"` / `"two"` = white with its red part) |
| 27 | a ready picture for one idea: 36 of them, below | an idea that has its own picture | `pic` (`times=` the spoken words of its moments, `words=` your words in place of its own) |
| 28 | a moving graphic: 54 of them, below | startup wins and losses, PostHog, Expo, OneSignal, Sentry, AI and tech news, CTO stories | `move` (`times=` and `words=` as in `pic`) |

`broll` shows a full-screen shot for up to 2.5 s. Real footage and screenshots beat drawn ones: capture a public page yourself (scene 25, rules in `../../tools/proof/README.md`), ask the person for anything behind a sign-in.

**An icon of your own:** `ICON["name"] = '<path d="..." fill="W"/>'` on a 24 x 24 grid, filled shapes only: `"W"` is the white part, `"A"` the red one. A line icon (stroke, no fill) comes out as a black blob.

### The ready pictures (`pic`)
`K.pic("p1", t0, t1, "terminal", times=["first word", "second word"], words={"php -v": "node -v", "PHP 8.?.?": "v22"})`.
Use one at most once in a video. The words in it must be said or true: change them with `words=`. In an English video the Arabic words come out in English by themselves (`EN` in `pictures.py`).

| picture | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|
| `login-window` | somebody gets in: a hack, an open account | the door swings open | `Password`, `OPEN` |
| `cracked-block` | a tool or a plan that breaks | it cracks | `PHP` |
| `seven-sites-of-ten` | a share of the world, a percentage | the globe fills and the number lands | `70%` |
| `sites-switched-off` | sites or services that go down | the plug jumps out, the sign lands | `OFFLINE` |
| `shield-under-attack` | protection that holds | arrows hit it from every side | none |
| `ten-year-ring` | an old problem, inside for years | the bug is in the middle | `10`, `سنين` |
| `magnifier-on-code` | finding the one bad line | the glass stops on the red line | `use-after-free` |
| `wall` | breaking through, time that runs out | it breaks through | none |
| `terminal` | a command and its answer | the command is typed, the answer lands | `$`, `php -v`, `PHP 8.?.?` |
| `hacker-inside-the-server` | an attacker, a leak | the eyes light up | `الباب محلول` |
| `open-lock` | no protection left | first label, second label | `Login`, `Password` |
| `switches` | somebody else pulls the strings | first card, second card, third card | `الحسابات`, `البيانات`, `الملفات` |
| `site-with-a-question` | a yes or no question to the viewer | yes is pressed | `السيت ديالك بـ PHP؟`, `اه`, `لا` |
| `offline-stamp` | closed, stopped, shut down | the stamp hits | `government.gov`, `OFFLINE` |
| `cut-line` | a connection or a contract that is cut | the cable is cut | none |
| `hidden-bug` | buried deep, never seen | down through the years to the bug | `PHP`, `10 سنين` |
| `three-versions` | one fault goes through everything | the bug shoots through all of them | `8`, `7`, `5` |
| `torch` | looking for it, finding it | the light finds the bug | none |
| `patched-block` | fixed for now | the plasters go on, the tick | `PHP` |
| `app-being-built` | an app or a product under construction | the crane lowers the part | `كتصايبها بـ AI` |
| `app-with-a-stamp` | nobody uses it | the digits land, the spider drops | `0`, `clients` |
| `code-editor-on-hold` | stop, wait, not yet | the key is pressed | fixed code |
| `three-seats` | the first ones: clients, places, winners | first, second, third | `1`, `2`, `3` |
| `change-the-idea` | drop this one, take another | the paper flies into the bin, the new idea turns over | `هاد الفكرة`, `فكرة أخرى` |
| `under-the-line` | what we want against what is real | the mountain rises and stops under the line | `Perfection`, `Reality` |
| `stairs` | step by step to the top | somebody climbs to the top | none |
| `roots` | what is under the surface, the basis | the roots spread | none |
| `alarm-clock` | time is up | it shakes | none |
| `marked-test` | a result, a grade | the pen marks it | `The test`, `88` |
| `marked-test-accepted` | proud of it, accepted | it is pinned on the door | `The test`, `88` |
| `the-one` | one out of many | one window comes on | none |
| `two-heroes` | two people, two sides | first name, second name | `Brave`, `Strong` |
| `bright-bulb` | full power, a big idea | it lights up | `100`, `W` |
| `dimmed-bulb` | less, on purpose | the knob turns down | `30`, `W` |
| `too-heavy` | too much for them | the weight lands on them | `100 W` |
| `which-one-lasts` | fast against lasting | one is finished, the other wins | `100 W`, `30 W` |

### The moving graphics (`move`)
54 of them: startup wins and losses, four developer tools, AI and tech news, CTO stories. Unlike a ready picture, a moving graphic is a small story: things travel, fill or turn while the line is said, then it rests.
`K.move("m1", t0, t1, "startup-iceberg", times=["truth", "failure", "mistakes", "nights"], words={"النجاح": "1000 clients"})`.

- **Pick by the idea of the line**, one per idea, and at most once in a video. Look at the last two or three videos too and take others, so that a channel does not repeat itself.
- `times=` = the spoken words of its moments, in the order of the table. What gets no word follows at its own speed. After the last word the rest runs up to 1.7 times slower than drawn and then stands still.
- **Give it time**: 3.5 to 5 s suits most. Under 2.5 s it runs faster than drawn, and the build says so when it becomes too fast or does not finish.
- `words=` changes the words in it, as a dict or a list in the order of the table; a longer word is made to fit. **Words and numbers must be said or true** (`3` wins and `2` losses, `20%`): change them for every video. In an English video the Arabic words come out in English, and the drawings that run in the reading direction are mirrored.
- The logos keep their own colours; everything else is black, white, grey, red, and green for what is right.

**Startup wins and losses**

| graphic | what it shows | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|---|
| `startup-rocket` | the rocket leaves the pad | launch day, a new version, a fast start | it lifts off | none |
| `startup-win` | the cup lands and the confetti bursts | a goal reached, a good month, a milestone | the cup lands, the confetti | `ربحنا` |
| `startup-first-sale` | a receipt prints, then "paid" in green | first client, first payment, first subscription | the receipt prints, paid | `أول كليان`, `تخلص` |
| `startup-score` | a flip board that counts both | a month in review, honest results, a recap | the wins, the losses | `ربح`, `خسارة`, `3`, `2` |
| `startup-iceberg` | the part nobody sees rises in red | what success hides, the real work behind a win | the red part rises, first word, second word, third word | `النجاح`, `الفشل`, `الأخطاء`, `السهر` |
| `startup-runway` | the plane must take off before the ground ends | months of cash left, a deadline, a last chance | it rolls, it takes off, the question | `3`, `2`, `1`, `شحال باقي؟` |
| `startup-burn` | the banknote gets shorter as it burns | spending too much, a bad ad, a wasted budget | it starts to burn | `$` |
| `startup-bucket` | clients come in at the top and leak out below | clients who leave, growth that does not stay | they come in, they leak out | none |
| `startup-domino` | one piece falls and takes the others, until green | a small bug with big effects, a chain of problems | the first one falls, the last one holds | none |
| `startup-pivot` | the cart backs out and takes the green track | changing the idea, the market or the plan | the cart backs out, the new track, the new idea | `الفكرة 1`, `الفكرة 2` |
| `startup-back-up` | it takes the punch and comes back up | a failure you came back from, not giving up | the punch, it comes back up | none |
| `startup-mended` | the pieces join and the cracks turn green | lessons from a failure, fixing the product | the pieces join, the cracks turn green, what it taught | `تعلمنا` |
| `startup-parachute` | it falls fast, then the parachute opens | a crisis avoided, a backup, a last-minute deal | the parachute opens | `المشروع` |

**PostHog, Expo, OneSignal and Sentry**

| graphic | what it shows | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|---|
| `tools-box` | the four tools jump out of the box | "the tools we use", the opening of a tools video | PostHog, Expo, OneSignal, Sentry | `PostHog`, `Expo`, `OneSignal`, `Sentry` |
| `tools-stack` | each tool lands as a layer | how it all fits together, what sits on what | Sentry, PostHog, OneSignal, Expo | `Sentry`, `PostHog`, `OneSignal`, `Expo` |
| `posthog-steps` | people drop out at the red gate | a sign-up that loses people, a page to fix | they sign up, they stop, who goes through, the place gets its name | `دخلو`, `تسجلو`, `خلصو`, `هنا كيمشيو` |
| `posthog-replay` | a recorded visit, with clicks that do nothing | finding a broken button, seeing what users do | the mouse moves, it clicks, nothing happens, it is broken | `خلص`, `ماكيخدمش!` |
| `posthog-flag` | the flag goes up and only two people light up | testing on a few users, a slow release | the flag goes up, how many get it | `غير لـ`, `20%` |
| `posthog-ab` | two jars fill and B wins | comparing two versions, prices or titles | they fill up, B wins | `A`, `B` |
| `expo-two-phones` | one code runs down to both phones | why Expo, one team for iPhone and Android | the code, it runs down, the iPhone, the Android phone | `iPhone`, `Android`, `كود واحد` |
| `expo-update` | the update flies over the store to the phone | a fast fix, an update without waiting for review | the update flies, it lands | `Store` |
| `expo-scan` | scan the code and the app opens | testing on a real phone, showing a demo | it scans, the app opens | `تحلات` |
| `onesignal-all` | one send lights up every phone | an announcement, a promotion, news for all users | one send, every phone | none |
| `onesignal-time` | the hand leaves the night for the evening | when to send, not waking people up | the hand moves, the message comes | `3:00`, `12:00`, `20:00`, `دابا` |
| `sentry-alarm` | the light turns and the word shakes | a crash, an urgent problem, a bad release | the word shakes | `مشكل!` |
| `sentry-radar` | the radar finds the bug before the client does | catching errors early, being warned in time | it finds the bug, the client saw nothing | `الكليان`, `ما شاف والو` |
| `sentry-line` | the frame locks on line 42 | finding the cause, fixing it in minutes | the line, the frame locks on it, Sentry | `39`, `40`, `41`, `42`, `user.name`, `43`, `44` |

**AI and tech news**

| graphic | what it shows | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|---|
| `news-breaking` | the red bar slides in over the news desk | the opening of any news video | the word lands | `عاجل`, `LIVE` |
| `news-front-page` | the paper spins in and the headline is underlined | the story of the day, a weekly recap | the paper spins in, the headline is underlined | `أخبار التقنية`, `خبر اليوم` |
| `news-chip` | the current runs out of the chip | new chips, computing power, AI in general | the current runs out | `AI` |
| `news-model` | the question lights a path to the answer | explaining a model, how AI chooses an answer | the question, the answer | `الجواب`, `سؤال` |
| `news-race` | B overtakes A before the line | a new model on top, a comparison, rankings | B gets ahead, the first one | `A`, `B`, `C`, `الأول` |
| `news-machine` | an idea goes in; code, video and image come out | a new AI tool, automation, faster content | the idea goes in, first result, second result, third result | `فكرة`, `AI`, `3 حوايج`, `فكرة وحدة` |
| `news-robot-code` | the robot arm puts the missing line in place | coding with AI, agents, jobs and AI | the arm moves, the line is in its place | `AI` |
| `news-price` | the hammer knocks a coin out and the pile drops | cheaper tools, a price war, lower costs | the hammer hits | `الثمن` |
| `news-hype` | the car climbs to the top and waits | a trend at its peak, "what comes next?" | the car climbs, the top, what comes next | `الهيب`, `ومن بعد؟` |
| `news-reveal` | the cloth lifts and the product is there | a product launch, a leak, a teaser | the cloth lifts, the word | `؟`, `جديد` |
| `news-chess` | one king knocks the other down | competition, a company that loses its place | the other one falls | none |
| `news-bought` | the big fish comes for the small one | a company bought, a market leader | it is right behind | `الصغير`, `الكبير` |
| `news-down` | green bars, then a red patch spreads | an outage, a big service that stops | the red spreads, the word | `حالة الخدمة`, `طاحت!` |

**CTO journeys and stories**

| graphic | what it shows | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|---|
| `cto-chapter` | the clapper hits and the number shakes | starting a story or a series; the number changes | the clapper hits | `القصة`, `1` |
| `cto-climb` | somebody walks the red path up to the flag | the whole journey, year one to today | the start, the top | `القمة`, `البداية` |
| `cto-bridge` | the planks land, then somebody crosses | building the first version, step by step | the planks land, somebody crosses, the product is there | `الفكرة`, `المنتج` |
| `cto-team` | the seats fill and the number grows | hiring, the first employee, a team that grows | 1, 3, 5, 8, a team | `1`, `3`, `5`, `8`, `من واحد`, `لفريق` |
| `cto-hats` | four jobs land on one head | doing everything alone, the real job of a CTO | first hat, second hat, third hat, fourth hat | `كود`, `سيرفر`, `توظيف`, `سوبور`, `كلشي`, `أنا` |
| `cto-juggling` | five jobs in the air, the bug in red | a busy week, priorities, stress | none: it moves all the time | none |
| `cto-night` | 02:59 turns to 03:00 while you code | late nights, a launch, an urgent fix | the clock turns to 03:00 | `03`, `02`, `:`, `00`, `59` |
| `cto-friday` | the cover lifts and the button is pressed | risky releases, funny stories, a bad habit | the cover lifts, the button is pressed | `DEPLOY`, `الجمعة` |
| `cto-fire` | the foam arrives and the flames get smaller | a night outage, handling a crisis | the foam arrives | `CTO` |
| `cto-git` | a red detour, then back and into green | a wrong choice, going back, what you learned | the red detour, the mistake, the way back, today | `النهار 1`, `الخطأ`, `رجعنا`, `دابا` |
| `cto-debt` | one piece comes out and the tower moves | shortcuts, "later", old code that costs you | the piece comes out, its name | `من بعد`, `الدين`, `التقني` |
| `cto-build-or-buy` | two signs and one person who must choose | choosing a tool, your own code or a service | build it, buy it, the question | `نصايبوه`, `نشريوه`, `؟` |
| `cto-fast-or-clean` | speed and quality pull the same rope | quick work against good work, team debates | none: it moves all the time | `السرعة`, `النقاوة`, `؟` |
| `cto-compass` | the needle swings, then settles on green | a decision, a strategy, saying no | the needle swings, it settles | `منا` |

## How to make one
1. Follow the normal steps first: best takes, pauses out, transcript with word times, and the person's saved preferences: `studio/run 'python3 $S/scripts/taste.py prompt --style "Red Stage"'`.
2. **Plan before any code**: a table with time, spoken lines, what is on screen, scene type, red element (`../../kit/PLAN.md`). Two or three lines with one idea are one picture: about 10 pictures in 48 s, with the face in between. Two neighbouring pictures never use the same scene type.
3. Choose the theme (rule 4) and the map (rule 9): 3 or 4 steps → `spine`, more → `road`, stages that narrow → `funnel`. A video with no steps needs no map. Put the five beats on the lines of the script, and choose the two or three quiet windows.
4. Hook, first 5 s: everything on frame 0 (`now=True`, `enter=False`); one picture that changes on the words. Start on the stage, not on the face.
5. Put face segments where the topic turns or the speaker says something personal; end the scene exactly at the cut.
6. Write `reel.py`. Every element enters on its spoken word (a word, or a time from `words.cut.json`).
7. `AR_DRAFT=1 studio/look <project>` and look at every still. Fix what the build prints: `EMPTY FIRST FRAME?`, `THE MAP COMES LATE`, `TOO STILL`, `TOO SHORT`, `TOO LATE`, `TOO BUSY`, `CHECK the balance`, `NO HEAD GIVEN`, `runs under a face shot`.
   Hide the caption where the graphic already shows the same words: `K.caps(off=[(t0, t1), ...])`.
8. Start the cut-out of the speaker early, in the background, because it is the slow part (about 27 minutes for 47 s of video on an M-series Mac): `studio/slot 'cd $RETOOK_HOME/projects/<name> && $MATTE_VENV/bin/python $S/scripts/matte.py <real path of assets/wide.mp4> -o assets/cut.webm --model birefnet-general-lite'`.
   The build without `AR_DRAFT` uses it again. Look once more, then render the preview with a `build/preview.json` like the one the example writes: `studio/slot 'cd $RETOOK_HOME/projects/<name> && python3 $S/scripts/finals.py preview --batch build/preview.json'`. Send the preview and wait for an OK before the final render.
9. After the OK: `studio/final <name>`. If the page was built again after the preview, it stops: make a new preview first.
   The quality check cannot read Arabic, so its caption check judges only the Latin words. Look at the captions in frames instead.

## Sound
One quiet music bed, a lot lower than the voice. Title = UI tick, red underline = thin swish, funnel level = dull click, person or tile = UI pop, crowd = soft whoosh, money = cash register, joining line = swish, button = dull pop, email or comment = notification. [J]
The builder places them by itself and thins them out: at most 5 in any 5 s, big moments first, small ones only where there is 0.42 s of air, all 2.5 dB lower than the kit's usual level. [K]
- **Quiet windows**: `RedStage(..., quiet=[(t0, t1), ...])`. Nothing starts in there. Leave the second before the stamp, the proof and the end of the proof quiet: the silence makes the next sound big.
- **Few error buzzes**: one or two a video. A marker stroke is enough for a crossed-out line.
- Where the files come from: `../../sounds/README.md`.

## Don't
- Move the title, the captions or the speaker with the view, or use a storyboard for things that do not belong together.
- Invent numbers. `graph(value=...)` and `profile(stats=...)` only show figures the speaker says or gives.
- Use blue, or any second accent colour. Mix the two themes, add transitions between stage and face, or make the captions jump, grow or bounce.
- Put two graphics on the stage at once, or repeat the caption word for word in the title.
- Use the name, face, logo or footage of a creator whose editing you like. A style is a way of editing, not a person.
- Change the colour of the footage.
- In Arabic: no letter-spacing, no fake italics, never split a word into letters. Aref Ruqaa stands in for the serif italic; everything runs right to left (steps, loop, calendar, lists).

## Filming, and footage in the builder
- The speaker window is wide. Film horizontally, or stand further back with room on both sides, and leave a little space above the head so that it can come out over the edge.
- **Head position:** measure it on a frame scaled to 1920 px high and pass `head={"cx": .., "t": .., "b": ..}` (middle, top of the hair, chin). Without it the builder uses an example and prints `NO HEAD GIVEN`.
- **Vertical take:** the sides of the window are filled with a blurred still of the same shot. It works, but it is less clean than a horizontal take.
- **Horizontal take:** found by itself, fills the window, and is cropped around the head for the full-screen face. `head=` is required.
