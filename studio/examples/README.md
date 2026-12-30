# The worked examples

One short video per style, with a drawn speaker (in Mascot: a drawn figure) and a voice of your Mac, so you can try a style without filming. The messages, numbers and people in them are made up.

```bash
name=red-stage; P=~/retook-editor/private/projects/example-$name; mkdir -p $P && cp ~/retook-editor/studio/examples/$name/reel.py $P/ && ~/retook-editor/studio/look example-$name
```
`name` is `red-stage`, `red-stage-podcast`, `daylight` or `mascot`; if your private folder is somewhere else (`studio/private` says where), use that instead of `~/retook-editor/private`. It makes stills of every scene. The video, small and with sound:

```bash
~/retook-editor/studio/slot 'cd $RETOOK_HOME/projects/example-red-stage && python3 $S/scripts/finals.py preview --batch build/preview.json'
```
It lands in `projects/example-red-stage/finals/`.

**For a video of your own**, start from the example's `reel.py`. The lines with `standin` draw the speaker, make the voice and write the preview list. Replace them:
- `P` = your project folder, with your own files in it (`../README.md`, "A new video");
- `L` = `json.load(open(P + "/build/lines.json"))`;
- `head=` = where the head is in your take;
- a `build/preview.json` like the one the example wrote.

For **Mascot** there is no take: `styles/mascot/STYLE.md`, "Making a reel", says how a script becomes the voice, and how to bring your own figure.

Each example shows the plan of its video at the top, line by line.

The word times in the examples are estimated from the length of the words. In a real video they come from the transcript.
