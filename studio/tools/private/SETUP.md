# Set up a private folder: the interview

For Claude. Follow this when someone says "set up my private folder", "set up my brand" or "add a second brand", or pastes the prompt from the README.
The aim: after ten minutes the person's folder holds their logo, colours, mascot, references and rules, sorted, and the next video can start without asking for them again.

## Before you ask
1. Run `studio/private` in the tool's folder. It makes the empty private folder, or adds what is missing, and prints where it is. This needs no yes. Use that path (`$P` below), also when it is not `private/`.
2. Read `$P/NOTES.md`, and look into `$P/assets/`, `$P/references/` and `$P/styles/`. Something there already? Say what you found, ask only for the rest, and never overwrite a file without showing the old and the new text.
3. No `$P/venv`? Then the big part of the install (`studio/setup.sh`) was not run yet. This setup works without it, a video does not: say so at the end.

## Ask
In the person's language, in simple words. (The prompt from the README is in English and ends with "My language": go by that line, or by how they write.) **One group in a message, then wait.** Leave out what they already told you. When they are unsure, offer two or three choices with your pick first. "I don't have that" and "you choose" are good answers.

1. **The business.** What is it, for whom, what is the web address? One brand or several? (Several: finish one, then the next.)
2. **The goal.** What should somebody do after a video: buy, book, follow, learn, apply? And how: a message, a link, a phone number? Where are the videos posted, in which language?
3. **On screen.** The person themself, a colleague, a podcast, or nobody (a drawn figure explains)?
4. **The files.** Ask for a path, or for the files dragged into the chat: the logo (for light and for dark backgrounds), colours, fonts, product pictures or screenshots, a mascot if there is one.
5. **What they like.** One to three reels, accounts or brands, and for each: *what* do they like about it (the speed, the colours, the captions, the drawings)? Also one thing they don't like.
6. **The rules.** What must never be in a video, what must always be there? Which names must never become public (clients, unreleased products)?

Has a web address? Offer to look at the public page for the description, the colours and the fonts, and show what you found as a question. Don't take a logo or a picture from it without a yes.

## Show the plan, then wait
Show the folders as a tree, with every file that goes in, every file that stays out and why, and the facts you will write down. What you chose for them stands apart, so that they can change it. Ask for one yes. Copy and write nothing before it.

## Make it
**Copy** the files; the originals stay where they are. Names in small letters with hyphens, that say what is in the picture: `logo-dark-background.svg`, not `final_v3.svg`. Only make folders that get something.

| what | where | check |
|---|---|---|
| logo | `assets/<brand>/logo/` | `.svg` is best; a `.png` needs a transparent ground and 1000 px or more. Look at it on light and on dark |
| mascot | `assets/<brand>/mascot/` | transparent ground, 840 px high or more, looking to the right (`studio/styles/mascot/STYLE.md`). May they use it? |
| product pictures, screenshots | `assets/<brand>/screens/` | no names, faces, addresses or numbers of real customers. Found some: say so before you copy it |
| fonts | `assets/<brand>/fonts/` | the file, and whether they may use it in videos |
| facts about the brand | `assets/<brand>/BRAND.md` | the pattern below |
| reels and pictures they like | `references/<subject>/` | the files they gave, and `NOTES.md` with each link and what they like about it. Download nothing without a yes |
| rules for every video | `NOTES.md` | under the headings that are there; take out the example lines in italics |
| names to keep secret | `never-public.txt` | one a line; a short word as `\bword\b` |

`BRAND.md`:
```markdown
# Acme
One sentence: what it is, for whom. Web address.

| | |
|---|---|
| goal of the videos | |
| platforms, language | |
| on screen | |
| style | which of the four, and why |
| colours | main `#......`, second, text. Where each comes from: said by the owner, or measured in the logo |
| fonts | |

## Files
| file | use it for |
|---|---|

## Always, never

## Facts that may be said
Only what the owner said, with the date. A video never uses another number, customer or result.

## Still missing
```

## Never
- Invent a logo, a mascot, a colour, a customer or a number. What is missing goes under "Still missing"; the video works without it (the Mascot style has a robot until then).
- Ask for or save passwords, keys, bank details or lists of customers.
- Copy a person or a brand they like: a way of editing, yes; a name, a face, a logo or footage, no.
- Put anything outside the private folder, commit it, push it or upload it.

## At the end
Look at the folder again, then say in a few lines:
1. what is there now, as a tree, and what is still missing;
2. **the style that fits the goal, and why.** Be honest about colours: Mascot takes the brand's colour. Red Stage is always black, white and red, and Daylight sky blue and French; there the brand shows in its logo and its screens. Other colours need a style of their own (`studio/README.md`, "Your own style"). Daylight's ready pictures are about short stays and small companies, so another business gets its own words in them or new drawings;
3. one idea for a first video, from their goal and only from true facts, with the sentence to say to start it;
4. that this folder has no copy anywhere else, and that "Back up my private folder to a private repository" makes one.
