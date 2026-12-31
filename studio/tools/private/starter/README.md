# Your private folder

Everything that is yours goes here. Git ignores this folder, so it stays on your computer when you update the tool, share it or send an improvement.

| put here | what |
|---|---|
| `assets/<brand>/` | one folder for each brand or app: logo, mascot, fonts, product screenshots, and `BRAND.md` with its language, colours and rules |
| `mascot/` | your own voice settings for the Mascot style (`studio/styles/mascot/STYLE.md`) |
| `references/` | what you like: reels, screenshots, your brand guide. One folder per subject, with a line in a text file about what you like in it |
| `styles/<name>/` | your own styles: a guide `STYLE.md` and a builder (`studio/README.md`, "Your own style") |
| `projects/<name>/` | your videos. The finished ones are in `finals/` |
| `NOTES.md` | what Claude has to know about you and your videos. It reads this first |
| `never-public.txt` | names and words that must never leave your computer |

**Where does a thing belong?** Only for one video: in its project. For one brand: in its assets. For one way of editing: in your style. For every video: in `NOTES.md`.

You don't have to sort anything yourself. **To start, say "Set up my private folder"**: Claude asks about your business, your goal and what you like, and makes the folders. Later tell Claude: "Save this logo in my private folder", or "Look at my references and make a style like them".

The folders `venv`, `venvs`, `models`, `sounds` and `cache` are downloads. `taste.json` holds the preferences you gave while editing.

**There is no copy of this folder anywhere else.** Deleting the tool's folder deletes it too. It is a git repository of its own, so you can keep a copy in a **private** repository on GitHub; footage, voices and downloads are left out (`.gitignore`). Ask Claude: "Back up my private folder to a private repository".
