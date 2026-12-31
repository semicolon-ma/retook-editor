<div align="center">

<h1>Retook Editor</h1>

<p><b>Film yourself, or only write a script. Claude edits the reel on your Mac.</b></p>

<p>A fork of <a href="https://github.com/kurbaitaev/ghost-editor"><b>kurbaitaev/ghost-editor</b></a>, the open-source AI video editor for Claude Code.<br>
We add four styles, videos in Arabic and Darija, and a private folder for everything that is only yours.</p>

[The four styles](#the-four-styles) · [Install](#install) · [Set it up for you](#set-it-up-for-you) · [Make a video](#make-a-video) · [Your private folder](#your-private-folder) · [The original](#the-original) · [Help us](#help-us)

</div>

## The four styles

<table>
<tr>
<td align="center" valign="top" width="25%"><b>Red Stage</b><br><br><img src="studio/media/red-stage.gif" width="100%" alt="Red Stage: a black stage with an email that gets a stamp, a line cut in two, a card that turns from red to green and a glowing red map, each above a speaker in a window."></td>
<td align="center" valign="top" width="25%"><b>Red Stage Podcast</b><br><br><img src="studio/media/red-stage-podcast.gif" width="100%" alt="Red Stage Podcast: a speaker with big captions, then full pages with a red mountain, stairs and a tree with red roots while the words appear."></td>
<td align="center" valign="top" width="25%"><b>Daylight</b><br><br><img src="studio/media/daylight.gif" width="100%" alt="Daylight: a pale wall in sunlight with a sum about three homes, a phone ringing at night, a person with four hats and a house full of tools, above a speaker in an arched door."></td>
<td align="center" valign="top" width="25%"><b>Mascot</b><br><br><img src="studio/media/mascot.gif" width="100%" alt="Mascot: a small robot points at a stack of ten books, one opens into a page, the page becomes twelve and they close into a thick book, under words that turn dark when they are said."></td>
</tr>
</table>

<sub>The person is a drawing, so that nobody real is in this repository. In your video, it is you. The robot is a stand-in too: bring your own figure.</sub>

| | take it when | you give | language |
|---|---|---|---|
| **Red Stage** | you explain, teach or list something | a video of you | Arabic and Darija first; English and other languages in Latin letters |
| **Red Stage Podcast** | you want short clips from a long episode | the whole episode | English; Arabic is still new |
| **Daylight** | you speak to hosts, owners or small companies | a video of you | French |
| **Mascot** | you want to explain one thing and nobody is filmed | a script | languages in Latin letters, not Arabic yet |

**Red Stage.** The idea is drawn on a stage at the top while you talk from a window at the bottom. Black, white and one red, on a dark or a light background. It brings 36 ready pictures, 54 moving graphics and 3D objects, and it can show a real web page with the words you quote marked. Not for a personal story told to the camera.
[Guide](studio/styles/red-stage/STYLE.md) · scenes [dark](studio/styles/red-stage/scenes-dark.jpg) and [light](studio/styles/red-stage/scenes-light.jpg) · [pictures](studio/styles/red-stage/pictures.jpg) · [moving graphics](studio/styles/red-stage/moving.jpg)

**Red Stage Podcast.** One episode goes in, several finished clips come out. The face carries the clip and every word is on screen. When a line describes something, a drawn page shows it. You choose from a list of the best moments first.
[Guide](studio/styles/red-stage-podcast/STYLE.md) · [drawings](studio/styles/red-stage-podcast/drawings.jpg)

**Daylight.** A bright wall in the sun, one drawn scene for each idea, and you in an arched door that opens to the full screen when you make a point. Its 54 pictures are about short stays and running a small company: keys, guests, cleaning, calendars, a founder's days.
[Guide](studio/styles/daylight/STYLE.md) · [pictures](studio/styles/daylight/pictures.jpg)

**Mascot.** A small figure explains one function, one tip or one small story on a pale wall. The voice is made on your Mac, or you record it yourself. Your own figure and your own colour go in; a robot stands in until then.
[Guide](studio/styles/mascot/STYLE.md) · [poses](studio/styles/mascot/poses.jpg) · [a whole example](studio/styles/mascot/example.jpg)

All four are calm: one picture stands for two or three spoken lines, things arrive when their word is said, then the picture rests. A [check](studio/CONTRIBUTING.md) makes sure that an update never changes the look of a style by accident.

## Install

You need a Mac with Apple Silicon (M1 or newer), [Homebrew](https://brew.sh), [Claude Code](https://claude.com/claude-code) on a paid Claude plan and about 8 GB free. Run these three lines one after the other in the Terminal:

```bash
brew install ffmpeg node@22 uv git
```
```bash
git clone https://github.com/semicolon-ma/retook-editor ~/retook-editor
```
```bash
bash ~/retook-editor/studio/setup.sh --cutout
```

- For better captions in Arabic and Darija, add `--arabic` to the last line.
- Already have the original? Move `~/.claude/skills/ghost-editor` somewhere else first, so that Claude uses this copy.
- **Update** later with the line below. Your private folder is not touched.

```bash
git -C ~/retook-editor pull --ff-only && bash ~/retook-editor/studio/setup.sh
```

## Set it up for you

The tool doesn't know your business yet. Open a new session in Claude Code and paste this. Claude asks about your business, your goal and what you like, then makes your [private folder](#your-private-folder) and puts everything in the right place:

```text
Set up my private folder, so that Claude has everything for my videos.
The tool is in ~/retook-editor. Read studio/tools/private/SETUP.md there first and follow it.

1. Ask me about these six things. One at a time, in my language, in simple words:
   - my business: what it is, for whom, the web address
   - my goal: what people should do after a video, where I post, in which language
   - who is on screen: me, a colleague, a podcast, or nobody
   - my files: logo, colours, fonts, product pictures, mascot
   - my references: reels or brands I like, and what I like about them
   - my rules: what must never be in a video, which names stay secret
   "I don't have that" and "you choose" are good answers. Never invent a logo,
   a mascot, a customer or a number for me.
2. Show me the folders and files you want to make. Wait for my yes.
3. Make them in my private folder. Copy my files, don't move or delete them.
4. Write down what you learned, so that I never have to say it again.
5. Then show me what is there, what is missing, which style fits my goal,
   and one idea for my first video.

Everything stays on my computer: don't commit, push or upload any of it.
My language: English
```

- **Another language?** Change the last line, for example to `My language: français`. The questions come in that language.
- **Have these ready, if they exist:** your logo (best as `.svg`), your colours, pictures of your product, your mascot (`.png` without a background), and one to three reels you like. You can drag the files into the chat. Nothing of this is a must.
- **Something new later?** Say `Add my mascot ~/Downloads/fox.png to my brand` or `Set up a second brand in my private folder`.

## Make a video

**1. Film yourself.**
- **Red Stage:** hold the phone sideways, or stand further back, with a little space above your head.
- **Daylight:** hold the phone upright.
- **Podcast:** the whole episode as one file, best in 4K. One microphone per person helps.
- **Mascot:** nothing to film. Write what should be said, or let Claude write it.

You can repeat a sentence as often as you like: the best take is kept.

**2. Open a new session in Claude Code and say what you want.**

| you want | say |
|---|---|
| an explainer | `Edit ~/Downloads/my-video.mov as Red Stage, dark` (or `light`) |
| clips from a podcast | `Clip this podcast in Red Stage: ~/Downloads/episode.mp4` |
| a video for hosts, in French | `Edit ~/Downloads/my-video.mov as Daylight` |
| a video without filming | `Make a Mascot video from this script: ...` |
| the same with your own figure and colour | `Use my mascot ~/Downloads/fox.png and the colour #E4572E` |
| a real web page as proof | `Show the page https://... when I say the number` |
| a change | `Make the first title shorter` |

**3. Look, then say yes.** Claude shows you a small preview first (for a podcast, first a list of the best moments to choose from). Say what to change, or say `Render it`. The finished video is in `~/retook-editor/private/projects/<name>/finals`. Nothing is posted without your yes.

**No video yet?** [Try a style with a drawn speaker](studio/examples/README.md).

## Your private folder

The tool is public. What you make with it is not. Everything that is only yours goes into one folder, `~/retook-editor/private`, and the setup makes it for you.

```text
retook-editor/                 the tool: public, the same for everybody
├── studio/                    our four styles and their tools
├── recipes/ ...               the styles of the original
└── private/                   yours: only on your computer
    ├── NOTES.md               what Claude reads first: who you are, your rules
    ├── never-public.txt       your names, one a line: a check stops them
    ├── assets/
    │   ├── acme/              one folder for each brand or app
    │   │   ├── BRAND.md       its language, colours, fonts and rules
    │   │   ├── logo/
    │   │   ├── mascot/        its figure, if it has one
    │   │   └── screens/       pictures of the product
    │   └── my-podcast/
    ├── mascot/                your own voice settings for the Mascot style
    ├── references/
    │   └── calm-explainers/   one folder for each subject, with a line on what you like
    ├── styles/
    │   └── acme/              one folder for each style of your own
    └── projects/
        └── first-video/       one folder for each video
            ├── assets/        copies of what this video uses
            └── finals/        the finished video
```

### A folder inside a folder: how it works
`private/` lies inside the tool, but it does not belong to it. Think of a drawer with its own lock.

- **Git skips it.** When you update the tool, push it or send us an improvement, nothing from `private/` goes along. Only a copy or a zip of the whole `retook-editor` folder takes it with it: send people the link to this page instead.
- **It is a git repository of its own.** So there are two, one inside the other. A git command in `~/retook-editor` is about the tool, one in `~/retook-editor/private` is about your things. They never mix.
- **A second check.** Before every commit and push of the tool, your computer looks for files of that folder and for the words in `never-public.txt`, and stops when it finds one. The list starts empty: add your names. It cannot look into pictures.

### Where does a thing belong?
Ask one question: what does it count for?

| it counts for | put it in | say |
|---|---|---|
| **one video** | `projects/<video>/` | `Only in this video: make the title yellow` |
| **one brand** | `assets/<brand>/` | `Add Acme to my assets: the logo is ~/Downloads/logo.svg, the colour is #0F9D58` |
| **one way of editing** | `styles/<style>/` | `Make my own style from Mascot, with my figure and the colour #0F9D58` |
| **something you like** | `references/<subject>/` | `Save these three reels as references and make a style like them: ...` |
| **every video** | `NOTES.md` | `Remember for all my videos: never use blue` |
| **names to keep secret** | `never-public.txt` | `Add "Acme" to the words that must never go public` |

### The best way to use it
1. **Tell Claude, don't sort.** Start with [the prompt above](#set-it-up-for-you), later say what a file is for. Claude puts it in the right folder and writes a line about it in `NOTES.md`.
2. **One folder for each brand, from the first day.** Then two brands never get mixed, and a video takes logo, colours and screens from one place only. Say which one it is about: `Edit this as Red Stage, for Acme`.
3. **Fill in `NOTES.md` once.** Who speaks, for whom, in which language, and what you never want to see. It saves you from saying it again for every video.
4. **Don't change the four styles, stand on them.** Your own style holds only what is different, so it still gets our improvements. [How to do it](studio/README.md#your-own-style)
5. **Let each video keep copies** of the logo and the pictures it uses. A new logo then doesn't change an old video.
6. **Keep a second copy.** The folder is only on your computer: when you delete the tool, you delete it too. Say `Back up my private folder to a private repository`. Videos and voices are too big for that; copy those yourself.

**Want it somewhere else?** Add `--home ~/my-videos` to the setup line. **Installed before 30 December 2026?** Your things stay in `~/retook-videos`, and everything works as before. Run `~/retook-editor/studio/private` once to add the new parts. More: [what stays private](studio/README.md#what-stays-private).

## The original

This editor was made by [@kurbaitaev](https://x.com/kurbaitaev). The **21 styles** of the original, its effects and its tools are all in this copy too, and you ask for them the same way, for example `edit this in Clean OS`.

**[See them in the main repository: kurbaitaev/ghost-editor →](https://github.com/kurbaitaev/ghost-editor)**

There you find the demos, the list of styles, how it works and how to post a reel. Install with the lines on **this** page: the install of the original does not have the four styles. If this tool helps you, give the original a star as well.

## Help us

Everybody can improve this copy. Report a problem in [Issues](https://github.com/semicolon-ma/retook-editor/issues), or read [how we work together](studio/CONTRIBUTING.md). For the tools behind the styles: [studio/README.md](studio/README.md).

## Licence

The code is MIT, like the original ([LICENSE](LICENSE)). Fonts, 3D, sounds and sources: [our credits](studio/CREDITS.md) and [those of the original](docs/THIRD_PARTY/README.md). The clips in `docs/media` belong to the author of the original: watch, don't reuse. Reels you make are yours.
