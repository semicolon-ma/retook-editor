# Working on it together

Two things are true at the same time: everybody can improve the tool, and the look of a finished style does not change by accident. People have published videos in these styles, and the next one has to fit.

## What can change freely
Faster builds, clearer guides, fixes, new checks, more languages, new scenes and pictures **next to** the ones that are there. The test is simple: `studio/looks` stays quiet.

## The look of a style is locked
`studio/looks` builds every scene, ready picture and moving graphic of the four styles with a drawn speaker, and compares the pages with the saved ones (`tests/looks.json`). The first time takes about a minute, then a few seconds.

```bash
studio/looks
```
- **All ✓**: the styles look as before.
- **✗ and the names of scenes**: something looks different now. Not meant? Take the change back.
- **Meant?** Then it is a change of the style. Make the pictures again (`studio/looks --pictures`), put stills **before and after** in the pull request, and say why. The owner of the style decides. Only after their yes: `studio/looks --save`, in the same pull request.

What it cannot see: a change that keeps the page and changes the render (another version of the renderer, another font file), and the sound. Look at a preview when you touch those.

**A wish for one video** belongs in that video's `reel.py`, never in the style.

## A new style
Welcome, and better than changing an old one. A folder in `styles/` with
1. `STYLE.md`: what it is for, its rules, its numbers, how to make one, what not to do. Say where each rule comes from (measured, taught, own choice).
2. its builder, on top of `kit/ar_kit.py`;
3. a worked example in `examples/<style>/reel.py`, with the drawn speaker of `examples/standin.py`;
4. an overview picture, and its pages in `tests/`, so that its look is protected too.

You are then its owner. Give it a name that describes the look, not a person.

## A pull request
1. Make a branch. One subject per pull request.
2. Say what changes on screen or in the sound. Add a still when it is visible.
3. Run `studio/looks`, and build the example of every style you touched.
4. Tested on a real video? Say so. Not tested? Say that too.

## Never in the repository
- **Footage, voices, finished videos**, or pictures of real people: also not a frame of them in a test or an overview. Use the drawn speaker.
- **Names, numbers and stories of a person, a client or a company**, except the product logos the drawings already have. Examples are made up and say so.
- **Your mascot.** The Mascot style ships a robot that belongs to nobody. Yours, its voice settings and the drawings of your product stay in your private folder.
- **Keys and passwords.** Sound files: most come from Mixkit, whose licence allows using them in a video but not passing the files on.
- **Somebody else's brand or face** as a style. A way of editing can be learned from anybody; a person cannot be copied.

Your own videos, preferences, references and styles live in your private folder (`private/`), which git ignores. Put your names in its `never-public.txt`: a check then stops a commit or a push that has one of them ([how it works](README.md#what-stays-private)). Never go around it with `--no-verify`.
