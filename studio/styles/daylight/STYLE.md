# Daylight

Say **"edit it as Daylight"**.

A bright, calm explainer in French: a wall in daylight, one drawn scene per spoken idea, and the speaker in an arched door at the bottom. When they make a point, the door opens to the full screen.
Its 54 ready pictures are about short-stay rentals and running a small company: hosts, guests, keys, cleaning, owners, calendars, a founder's days.

- **Builder:** `daylight.py` (`Daylight`, on top of `kit/ar_kit.py`), with `light.py` (drawing kit) and `pictures.py` (the 54 pictures).
- **Start from** the worked example: `examples/daylight/reel.py`. **Every picture in its frame:** `pictures.jpg` in this folder.

**The look is locked:** the colours, the finish of the drawings and the layout. `studio/looks` tells when a change alters it (`../../CONTRIBUTING.md`). Wishes for one video stay in that video's `reel.py`.

## The calm rules
The builder follows them by itself; the plan (rule 1) is up to you.
1. **One picture = one idea = two or three spoken lines**, 4 to 6 s, never under 2.5 s. The build prints `TOO SHORT`, and `TOO LATE` when the last part only starts in the last half second.
2. **One new thing a second, then rest.** The story, the small loops and the slow push all end after about three quarters of the picture's time, so nothing moves for about a third of it. It is still because the story is over, never in the middle of it.
3. **Room around the picture.** The board is shown at 82 %: what is drawn is about 740 to 820 px wide, with 130 px free on both sides. Only a street, a floor or a corridor runs on, and it fades out at the edge.
4. **Smaller words that wait.** The caption line stands there in a pale tone (32 %) and every word turns on when it is said.
5. **Full movement.** A picture comes in from the side, from close, from far or from below (`via=` on `pic`, `free`, `sum`, `story`), the wall goes a little of the way behind it, a part lands with weight, one strong moment a video (`M.fx`): `../../kit/MOTION.md`. Only one thing at a time travels far, nothing springs back.
   `motion="calm"` gives a quiet version. The view may come closer or go back out, but only as in "One page that stays".
6. **The door opens and shuts** in 0.4 s: it is what makes this style.

## One page that stays
Graphics that move like a camera. The plan, the rules and every call are in `../../kit/STORYBOARD.md`: read it before you plan one. Here:
```
s = M.kit(3.1, 12.2)                                       # the drawing kit for the parts: s.fx("sh", rr(...)), house3(s, 1, "k"), phone3(s, ...)
tag, w, h = M.tag(s, "5 400 MAD", 124)                     # the sky-blue key tag as a part: one per page, landing last, on the answer
B = M.story("s1", 3.1, 12.2, s, {"home": (svg, 270, 230), "bar": (svg, 800, 150), "tag": (tag, w, h)}, "one home, one month")
B.put("home", 372, 384, 1.06); B.row(5.2, "home", "price", "month", y=250); B.rise("bar", 6.42); B.look(7.05, "bar", 1.24); B.look(9.2)
M.camera("p1").look(13.0, (760, 390), 1.25)                # a closer look at one of the 54 pictures
V = M.camera("p2"); V.open((500, 335), 1.25); V.look(17.7) # opens close, goes back out on the point
```
- Best for a calculation, a month, a home that becomes three: what `sum` writes by hand, a storyboard shows with things.
- The board is 1080 x 768, the middle of the view (540, 384). French runs from left to right, so the next storyboard comes in from the right.
- Things on the wall, no table and no ground: a page made with `story` has no floor. Dark objects (`"k"`) read best on the pale wall; a white house gets lost.
- `camera` takes the floor of a picture along; the wall, the window light and the sky stay. It stops with a message for pictures that run on to the edges (`the-road`, `the-corridor`, sums). A picture that is cut at the bottom by a table (`many-hats`): keep the face above the table when you come closer.
- The 54 pictures have their movement built in: `times=` for the story, `look` for the view, never both at the same moment.

## Rules that make it this style
1. **Three floors.** Title at the top left, one picture in the middle, the arched door at the bottom. One caption line between the picture and the door.
2. **One idea, one picture.** 4 to 6 seconds each. A new scene when the voice starts a new idea, not with every line. Use a picture at most once in a video.
3. **The moments follow the voice.** A thing lands when its word is said: `times=[...]`.
4. **One sky-blue key tag per scene**, landing last, on the answer. All 54 pictures bring their own, so their title has no `[ ]`. Only `sum` and `free` scenes take a title with a tag.
5. **Four colours, one job each.** Sky blue is the answer, navy is every other object and all the writing, **yellow is light and nothing else** (sun, moon, lamp, lit window), red is bad news (a lost client, a refusal, a hang-up button).
   **What is written or drawn on the sky blue is navy, never white:** white is too weak on it. White goes on navy, slate and red only.
6. **Daylight.** Light from the upper left, soft grey-blue shadows, never black ones. One sun per picture. Things come from close by, land softly and rest.
7. **Night is a pale evening** (`3-12-am`, `two-batteries`...): the wall turns a deeper grey-blue, a yellow moon, lamps and windows say that it is night, and titles and captions stay navy. Never a dark blue frame. One or two per video.
8. **The door opens 15 to 30 % of the time**, on a question, a turn or a promise. No picture and no title while it is open.
9. **French on screen**, `tu`. Titles of 2 to 5 words. A title in Arabic letters works too (font Alexandria), but has not been tried in a reel.
10. **Only true things.** The pictures carry example words and figures: change them with `words=` so that they are said or true. Figures must add up.
    Look twice at `the-city-grows`, `rewind`, `the-road`, `the-date-page` and `the-exception`: they speak of a company's figures, a website's rule, a date or a law. Put in the real ones for the speaker, and check that they are still true.

## Colours and fonts
| what | value |
|---|---|
| wall, by day | `#F3F7FA` to `#E8EFF4` to `#D4E2ED`, faint zellige, sun `#FFF7DE` through an arched window |
| wall, in the evening | `#DCE8F2` to `#C6D7E6` to `#A9C1D7` |
| sky, outside | `#C5DAEB` to `#E8EFF4` to `#F9FBFC` |
| card, paper, door frame | `#FFFFFF` |
| text, dark objects, writing on the sky blue | `#121437` (`K`, and `ON` for what stands on the blue) |
| second text, slate, pale | `#4E5F7C` (`SO`), `#4F5F80` (`CS`), `#C2E7FF` (`SL`) |
| the answer | `#38C9F6` (`AC`), darker side `#28AADF` |
| light | `#FFE094` (`LIT`), deeper `#FFD35C` (`LIT2`) |
| bad news | `#CF2F1B` (`AL`) |
| titles, key tags | Bricolage Grotesque 800 |
| captions, screens, labels | Plus Jakarta Sans 700 and 800 |
| sums by hand | Caveat 700 |
| Arabic titles | Alexandria 800 |

Bricolage Grotesque comes from Google Fonts each time a page is built, because it is not saved in this repository. No internet: the build stops and says so. The three others are local.

## Numbers (1080 x 1920)
| part | where |
|---|---|
| small line (the series) | x 88, y 232, 34 px |
| title | under it, one line up to 84 px, two lines 68 px; never wider than 904 px |
| picture | drawn on a board of 1080 x 768, shown at 82 % (886 x 630), y 491 to 1121 |
| caption, door shut | top y 1186, 50 px, navy (white only over a dark road or the deep sea) |
| caption, door open | top y 1300, 54 px, navy on a white card under the chin. When the chin is lower than that (a selfie), the card moves above the hair by itself |
| door | opening x 128 to 952, top y 1308, round top; top of the head at y 1372. Narrower by itself (down to 620 px) when the head fills the take, so that the head is never taller than 447 px |
| door opens or shuts | 0.4 s, finished on the cut |
| slow push | 1.8 % on every scene, at rest after 78 % of it; 3 % on the open door; none on a page made with `story` |
| sounds | at most 8 per 10 s, music 27 dB under the voice |

Titles, pictures and captions stay between y 220 and 1440, clear of the buttons of Instagram, TikTok and YouTube Shorts.

## Making a video
1. **Files:** `projects/<name>/assets/wide.mp4` (the cut take, vertical), `assets/voice.wav`, `build/words.cut.json`, `build/lines.json`, `build/face.json` (`../../README.md`, "A new video"). Transcribe with `--backend mlx --lang fr` and correct the words.
2. **The head.** Take a frame scaled to 1920 px high, measure the middle, the top of the hair and the chin: `head={"cx": 540, "t": 427, "b": 1012}`.
3. **Plan** (`../../kit/PLAN.md`). One line per idea: time, what is said, which picture. Look at `pictures.jpg` first; `sum` for a calculation; `free` when nothing fits.
4. **The first frame** is complete: `title(..., now=True)` and a scene that already shows something (`sum` with homes at 0, or `pic(..., start=12)`).
5. **The end:** `ring-the-doorbell`, title and picture with `stay=True`.
6. **Build and look:** `AR_DRAFT=1 studio/look <name>`, open every still. Fix what the builder prints: `TOO STILL`, `TOO SHORT`, `TOO LATE`, `EMPTY FIRST FRAME?`, `TWO KEY TAGS`, `runs under the open door`.
7. **Preview** (`build/preview.json` as the example writes it), watch it, send it. The final render only after a yes: `studio/final <name>`.

## A selfie video
- A hand-held phone lets the head move up to 600 px. Hold the top of the hair at one height while the door is shut and let the picture free while it is open.
- When the room behind the speaker is the proof (a mess, a cleaned flat), open the door on it, even above 30 % of the time.
- The transcriber is weak in Darija: it invents and repeats. Cut the voice at the pauses, read each piece several times (`ar` and `fr`, with a hint of the words the person uses), keep what the versions agree on, and ask the person to check the lines.
- French captions under an Arabic voice say what the person says, a little shorter: one caption line per entry, with `M.caps(max_words=1, max_chars=1)`.

## The calls
| call | for |
|---|---|
| `M.layout([(0, "stage"), (8.7, "face"), ...])` | when the door is shut (`stage`) or open (`face`) |
| `M.title(t0, t1, "line", "[tag]", now=, stay=, small=)` | the title; `small=` another small line than the series |
| `M.pic("p1", t0, t1, "3-12-am", times=[...], words={...}, start=, stay=)` | a ready picture. `None` in `times` leaves that moment where it falls |
| `M.sum("s1", t0, t1, rows, ring=, t_ring=, homes=)` | a calculation by hand; a row can be cut in parts, each on its word: `[("500 MAD", 4.1), ("× 18 nuits", 5.2)]` |
| `M.free("f1", t0, t1, draw, moments=, times=, tag=)` | your own drawing with the kit; see how the ones in `pictures.py` are made |
| `M.caps(off=[(t0, t1)])` | the captions |
| `M.finish_style()` | the checks and the page |

A new picture: draw it in `pictures.py` with the kit, add its line to `INFO`, and look at it (`studio/looks daylight --pictures`). Its colours: `F('a')` for the answer with `ON` for the writing on it, `F('k')` for objects, `F('y')`, `LIT` and the glow `gy` for light; no colour codes of your own.
Leave the wall and the sky to the frame (`s.day`, `s.sky`, `s.night`): a wall of its own shows as a pale box in the reel. Animations are written `paused` in `light.py` (`Z.an`): keep it so, or a slow page load puts part of the render seconds ahead.
If the drawing touches the bottom of the board, set `s.front=True` (a table in front of it) or `s.open=True` (it runs on behind the door).

## The 54 pictures
| picture | for a line about | its moments (`times=`) | its words (`words=`) |
|---|---|---|---|
| `desk-bell` | a sale, a signature, good news | first contract, the bell rings; second; third; the key tag | `contrats` |
| `many-hats` | founder life, doing everything alone | Commercial; Support; Comptable; Concierge; the key tag | `Commercial`, `Support`, `Comptable`, `Concierge`, `Le CEO` |
| `runway` | months of cash left, launching | the first month falls away; it takes off; the key tag | `mois`, `de trésorerie`, `On décolle` |
| `3-12-am` | a guest message in the night, urgent calls | 3 h 12, first message; second message; he opens his eyes; the key tag | `On est en bas.`, `C’est fermé.`, `Debout !` |
| `the-tenth` | the number of homes from which one can live of it | the first window; the ninth; the tenth; the key tag | `logement`, `logements`, `On en vit` |
| `tea-first` | calm, a break, morning habits | the phone buzzes, he pours; third buzz, the glass is full; the key tag | `Le thé d’abord` |
| `one-app` | what an app does, all tools in one | calendar; messages; cleaning; money; the key tag | `Calendrier`, `Ménage`, `Messages`, `Relevés`, `Une seule\|appli`, `Une seule`, `appli` |
| `sketch-to-app` | building, launching, a new feature | the pencil starts; the real phone lands; the key tag | `La V1` |
| `wrong-keys` | testing every tool, why you built your own | Excel jams; WhatsApp jams; Logiciels jams; the blue key turns, the door opens; the key tag | `J’ai tout`, `testé.`, `Excel`, `WhatsApp`, `Logiciels`, `La nôtre` |
| `iceberg` | behind the scenes, what nobody sees | Les appels; Les tests; Les refus; Le terrain; the key tag | `Les appels`, `Les tests`, `Les refus`, `Le terrain`, `L’appli`, `Le vrai travail` |
| `while-you-sleep` | automation, peace of mind | Contrat signé; Code envoyé; Ménage planifié; the key tag | `Ménage planifié`, `Code envoyé`, `Contrat signé`, `Sans vous` |
| `all-over-morocco` | where we work, new cities | Tanger; Casablanca; Marrakech; Agadir; the key tag | `Tanger`, `Casablanca`, `Marrakech`, `Agadir`, `Partout au Maroc` |
| `ring-the-doorbell` | book a demo, the end of a video | first ring; second ring; the door opens, he waves; the key tag | `Réservez`, `votre démo.`, `Lien en bio` |
| `the-road` | a founder's story, the introduction | Concierge; 10 apparts sur WhatsApp; On construit; the key tag | `Concierge`, `10 apparts sur WhatsApp`, `On construit`, `L’appli` |
| `on-stage` | pitching, events | the curtain opens; the ten seconds are over; the key tag | `Convaincus !` |
| `two-doors` | a hard choice, going all in | he looks at one; he looks at the other; it opens, he walks in; the key tag | `Concierge`, `Fondateur`, `On y va` |
| `one-thank-you` | motivation, feedback, hard weeks | une nuit blanche; un refus; un bug; the key tag | `une nuit blanche`, `un refus`, `un bug`, `Merci !` |
| `rollercoaster` | the ups and downs of a week | 1er client; Un bug; 2e client; the key tag | `1er client`, `Un bug`, `2e client`, `On continue` |
| `a-client-leaves` | losing a client, honesty, follow-up | a key falls; Un client nous quitte; the phone rings; the key tag | `Un client nous quitte.`, `On l’appelle` |
| `the-corridor` | opening an episode of a series | doors go by; door 4 opens; the key tag | `Épisode 4` |
| `the-discount` | guests who bargain, prices | a small gesture?; Combien ?; −60 % ?; the lamp goes out; the key tag | `Un petit geste sur le prix ?`, `Combien ?`, `−60 % ?`, `Bonne nuit` |
| `rewind` | a founder's story, how it was before | it rewinds; 10 logements; the key tag | `logements`, `Mon histoire`, `Avant l’appli` |
| `all-in-your-head` | overload, delegating, hiring | the first job flies in; the sixth, the head shakes; Ménage leaves; Clés leave; the key tag | `Ménage`, `Linge`, `Clés`, `Déléguez` |
| `welcome-kit` | guest welcome, small touches | towels; water; soap; keys; the key tag | `savon`, `Serviettes`, `Eau`, `Savon`, `Clés`, `Bienvenue` |
| `price-by-night` | pricing, weekends, earning more | week nights go down; friday goes up; saturday, the highest; the key tag | `Même appart`, `prix par nuit, en MAD`, `…` |
| `office-on-wheels` | a founder's day, working from anywhere | Résa confirmée; Ménage lancé; Check-in fait; the key tag | `Résa confirmée`, `Ménage lancé`, `Check-in fait`, `Mon bureau` |
| `day-off` | rest, balance, delegating | the messages go down; zero; the key tag | `Jour off` |
| `two-batteries` | late nights, screen time | 20 h, it starts to drain; minuit, 4 %; the key tag | `minuit`, `…` |
| `one-message` | guest questions, automatic messages | the first question; 47 messages; 1 message; the key tag | `Le code wifi ?`, `C’est quel étage ?`, `On arrive à 23 h`, `Et le parking ?`, `Vous êtes là ?`, `1 message`, `9 messages`, `18 messages`, `33 messages`, `…` |
| `guest-review` | reviews, unfair notes | the stars land; the comment; one star falls; the key tag | `Parfait, propre, bien placé.`, `Mais pas de capsules de café.`, `4 sur 5` |
| `air-con` | costs, electricity, waste | the meter starts to run; 20 h; the key tag | `18°`, `kWh`, `Check-out à 11 h`, `…` |
| `welcome-book` | the welcome book, fewer questions | it opens; Wifi; Règles; Parking; the key tag | `Wifi`, `code maison`, `Règles`, `calme dès 22 h`, `Parking`, `rue 4, à gauche`, `Bienvenue`, `1 seul lien` |
| `three-homes` | why three homes are not enough | the first home; 500 × 18 = 9 000; 20 % = 1 800; three homes; the key tag | `500 MAD × 18 nuits = 9 000`, `× 20 % pour toi = 1 800`, `× 3 biens =`, `5 400 MAD` |
| `70-30` | how to spend one's time | it starts to turn; 30 % opérationnel; the key tag | `Ta`, `journée`, `chercher des`, `propriétaires`, `opérationnel` |
| `four-doors` | finding owners, ways to clients | Entourage; Réseaux; Gardien; Flyers; the key tag | `Ton propriétaire ?`, `Entourage`, `Réseaux`, `Gardien`, `Flyers`, `4 portes` |
| `nine-posts` | Instagram, posting regularly | the first post; the ninth; the owner calls; the key tag | `Propriétaire`, `appel entrant`, `publication`, `publications`, `Il t’appelle` |
| `double-booking` | double bookings, synchronised calendars | Airbnb; Booking lands on it; it slides away; the key tag | `Ton appartement`, `Airbnb`, `…` |
| `one-calendar` | the channel manager, all bookings together | Airbnb; Booking; Abritel; the key tag | `Airbnb`, `Booking`, `…` |
| `who-is-free` | availability, answering fast | 4 people, 12 to 15?; windows go off; three stay; the key tag | `4 personnes, du 12 au 15 ?`, `logements`, `libres` |
| `cold-call` | calling owners, the first contact | it rings; 45 seconds; the key tag | `Conciergerie`, `appel en cours`, `…` |
| `twenty-no` | refusals, not giving up | the first no; the twentieth; the key tag | `non`, `fois non`, `1 oui` |
| `three-contracts` | signing, a good day | first signature; second; third; the key tag | `Contrat`, `3 signés, 1 jour` |
| `the-city-grows` | growth, the numbers of a company | the city lights up; 400; the key tag | `apparts, gérés sur WhatsApp`, `+400 biens` |
| `the-excel-file` | why the app exists, old tools | it grows; it cracks; the key tag | `#REF!`, `On l’a construit` |
| `two-guests-one-door` | double bookings, the night it goes wrong | the suitcases bump; the key tag | `Airbnb`, `Booking`, `La même nuit` |
| `month-end` | the owner’s statement, what is left | Revenus; Frais; Net pour lui; the key tag | `Novembre`, `Appart 3, 18 nuits`, `Revenus`, `Frais`, `− 3 100`, `Net pour lui`, `9 300 MAD` |
| `keys-handed-over` | an owner who trusts us | the key leaves the house; it hangs on the hook; the key tag | `Le propriétaire`, `Ta conciergerie`, `Confié` |
| `looks-in` | owners abroad, transparency | the months grow; the best month; the key tag | `Il vit`, `à Paris.`, `Son appart`, `est à Agadir.`, `Mon appart`, `Revenus du mois`, `Il voit tout` |
| `the-date-page` | a new rule, a date | the page tears off; Demander la CIN, crossed out; Imposer un contrat, crossed out; the key tag | `Novembre`, `Le site ne permet plus :`, `Demander la CIN`, `Imposer un contrat`, `20 novembre` |
| `three-papers` | check-in papers, who is the guest | the selfie; Contrat; CIN; the key tag | `Contrat`, `CIN`, `C’est bien lui` |
| `the-exception` | a law, a rule that opens again | it stops the contract; again; the key tag | `CIN et contrat`, `interdits par le site`, `Contrat`, `CIN`, `C’est la loi` |
| `before-and-after` | cleaning, photo proof, quality | the light passes; the photo; the key tag | `Avant`, `Après`, `Photo à 14 h 32` |
| `the-round` | cleaning day, planning | Check-out; Ménage envoyé; Photo reçue; the key tag | `Check-out`, `Ménage envoyé`, `Photo reçue`, `Prêt pour 15 h` |
| `nine-groups` | WhatsApp groups, disorder | nine groups sway; they become one list; the key tag | `Ménages du jour`, `Appart 3`, `Appart 7`, `Appart 1`, `Appart 9`, `…` |

`…` = there are more; `pictures.py` has them all.
