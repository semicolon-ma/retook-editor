"""A drawn speaker with a voice of your Mac, for the examples and the tests: nobody has to be filmed, and no real person is in this repository.
Not for a real video: there you put your own assets/wide.mp4, assets/voice.wav, build/words.cut.json, build/lines.json and build/face.json.
The word times are estimated from the length of the words (a real video gets them from the transcript), so a word can light up a little early or late."""
import glob, json, math, os, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.dirname(HERE); sys.path.insert(0, STUDIO + "/kit")
import where
CX, CY, KK, W, H = 540, 760, 2.6, 1080, 1920; HEAD = {"cx": 540, "t": 427, "b": 1012}      # where the drawn head is: head= of every style
run = lambda *a, **k: subprocess.run(a, check=True, **k)


def folder(name):
    P = os.path.join(where.PROJECTS, name); [os.makedirs(f"{P}/{d}", exist_ok=True) for d in ("assets", "build")]; return P


def dump(P, name, x): json.dump(x, open(f"{P}/build/{name}", "w", encoding="utf8"), ensure_ascii=False, indent=1)


def face(P, T): dump(P, "face.json", {"fps": 5, "w": W, "h": H, "samples": [[round(i / 5, 2), CY - 128 * KK, CY + 97 * KK, CX - 105 * KK, CX + 105 * KK, CY, CY + 140] for i in range(int(T * 5) + 2)]})


def voice(P, lines, who, rate):
    """lines: [(text, seconds of silence after it), ...] -> assets/voice.wav, build/lines.json, build/words.cut.json. Made again only when the text changes"""
    key = json.dumps([lines, who, rate, 2]); mark = f"{P}/build/standin.key"
    if os.path.exists(mark) and open(mark).read() == key: return json.load(open(f"{P}/build/lines.json"))
    d = f"{P}/build/standin"; os.makedirs(d, exist_ok=True); t, parts, out, words = .1, ["s.wav"], [], []; run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.1", f"{d}/s.wav")
    for i, (text, gap) in enumerate(lines):
        run("say", "-v", who, "-r", str(rate), "-o", f"{d}/{i}.aiff", text)
        run("ffmpeg", "-v", "error", "-y", "-i", f"{d}/{i}.aiff", "-af", f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur={gap}", "-ar", "48000", "-ac", "1", f"{d}/{i}.wav")
        ws = []
        for w in text.split():      # " ?" stays with the word before
            if ws and not any(c.isalnum() for c in w): ws[-1] += "\u00a0" + w
            else: ws.append(w)
        n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{d}/{i}.wav"], capture_output=True, text=True).stdout)
        size = [len(w) + 1.5 + (5 if w[-1] in ",.?!:" else 0) for w in ws]; at, k = t, (n - gap) / (sum(size) - (5 if ws[-1][-1] in ",.?!:" else 0))
        for w, s in zip(ws, size): e = (s - (5 if w[-1] in ",.?!:" else 0)) * k; words.append({"w": w, "s": round(at, 3), "e": round(at + e, 3)}); at += s * k
        out.append({"line": i + 1, "a": round(t, 3), "b": round(t + n, 3), "text": text}); t += n; parts.append(f"{i}.wav")
    open(f"{d}/list.txt", "w").write("".join(f"file '{x}'\n" for x in parts)); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{d}/list.txt", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", f"{P}/assets/voice.wav")
    dump(P, "lines.json", out); dump(P, "words.cut.json", words); open(mark, "w").write(key); return out


def layers(d, note):
    """the drawing in parts: the room, the shoulders, a head for every mouth and both eyes"""
    from PIL import Image
    sys.path.insert(0, STUDIO + "/styles/daylight"); import light as D
    chrome = [f for f in sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/**/chrome-headless-shell"), recursive=True)) if os.path.isfile(f)]
    if not chrome: raise SystemExit("the renderer's Chrome is missing: bash studio/setup.sh")

    def shot(name, make, clear=True):
        s = D.Z("m"); g = make(s); page = f"{d}/{name}.html"
        open(page, "w", encoding="utf8").write(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0}}.mv{{animation:none!important}}</style><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{s.defs(g)}</defs>{g}</svg>')
        run(chrome[-1], "--headless", "--no-sandbox", "--hide-scrollbars", *(["--default-background-color=00000000"] if clear else []), f"--window-size={W},{H}", f"--screenshot={d}/{name}.png", "file://" + page, stderr=subprocess.DEVNULL); return Image.open(f"{d}/{name}.png").convert("RGBA")
    room = lambda s: D._gr("m_room", [(0, "#E3ECF3"), (1, "#B4C8DA")]) + D.rr(0, 0, W, H, 0, "url(#m_room)") + D.zellige("m", W, H, D.K, .05, 120)
    body = lambda s: D.T(CX, CY + 40, D.bust3(s), 0, KK) + D.rr(0, 1570, W, 360, 0, D.K) + "".join(D.tx(540, 1590 + 60 * i, x, 46, "#fff", "Arial", 700, "middle") for i, x in enumerate(note))
    mouth = {0: D.li("M-24,50q24,16 48,0", D.K, 8), 1: f'<ellipse cx="0" cy="55" rx="20" ry="9" fill="{D.K}"></ellipse>', 2: f'<ellipse cx="0" cy="58" rx="23" ry="17" fill="{D.K}"></ellipse>' + D.rr(-15, 45, 30, 7, 3, "#fff")}
    return shot("room", room, False), shot("body", body), {(m, e): shot(f"h{m}{e}", lambda s: D.T(CX, CY, D.head3(s, "shut" if e else "open", "") + mouth[m], 0, KK)) for m in mouth for e in (0, 1)}


def speaker(P, note=("A stand-in drawing:", "your own video goes here"), cut=False):
    """assets/wide.mp4 and build/face.json: the drawn person, whose mouth follows assets/voice.wav. cut=True also makes assets/cut_out.webm, the person without the room (a filmed person needs setup.sh --cutout for that)"""
    if os.path.exists(f"{P}/assets/wide.mp4") and os.path.getmtime(f"{P}/assets/wide.mp4") > os.path.getmtime(f"{P}/assets/voice.wav") and (not cut or os.path.exists(f"{P}/assets/cut.ready")): return
    d = f"{P}/build/standin"; os.makedirs(d, exist_ok=True); room, body, heads = layers(d, note)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{P}/assets/voice.wav", "-ac", "1", "-ar", "24000", "-f", "s16le", "-"], capture_output=True).stdout; x = struct.unpack(f"<{len(raw) // 2}h", raw); n = len(x) // 800; amp = [max(abs(v) for v in x[i * 800:(i + 1) * 800]) / 32768 for i in range(n)]
    colour = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]; pipe = lambda fmt, *a: subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{W}x{H}", "-r", "30", "-i", "-", *a], stdin=subprocess.PIPE)
    film = pipe("rgb24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", *colour, f"{P}/assets/wide.mp4")
    alone = pipe("rgba", "-vf", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "20", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "8", "-row-mt", "1", "-tile-columns", "2", "-threads", "6", "-auto-alt-ref", "0", "-g", "60", "-metadata:s:v:0", "alpha_mode=1", f"{P}/assets/cut_out.webm") if cut else None
    seen, m = {}, 0
    for i in range(n):
        if i % 3 == 0: a = max(amp[i:i + 3]); m = 0 if a < .05 else 1 if a < .24 or i % 2 else 2
        k = (m, 1 if i % 83 in (40, 41, 42, 43) else 0, max(0, round(5 * math.sin(i / 30 * 2.1)) + 6))
        if k not in seen: f = body.copy(); f.alpha_composite(heads[k[:2]], (0, k[2])); g = room.copy(); g.alpha_composite(f); seen[k] = g.convert("RGB").tobytes(), f.tobytes() if cut else None
        film.stdin.write(seen[k][0]); alone and alone.stdin.write(seen[k][1])
    for p in filter(None, (film, alone)):
        p.stdin.close()
        if p.wait(): raise SystemExit("ffmpeg could not write the stand-in")
    if cut: json.dump([[0, n / 30 + 5]], open(f"{P}/assets/cut.ready", "w"))
    face(P, n / 30)


def silent(P):
    """assets/blank.mp4: nobody is filmed (the Mascot style). The shared builder wants a picture track all the same"""
    n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{P}/assets/voice.wav"], capture_output=True, text=True).stdout)
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xECEFE6:s=108x192:r=30:d={n + .1:.3f}", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", f"{P}/assets/blank.mp4")


def clip(P, lines, name="", role=""):
    """what podcast.py cut writes for a clip: one shot per line, a little closer every second time, and the colours"""
    head = [round(CX - 105 * KK), HEAD["t"], round(CX + 105 * KK), HEAD["b"]]
    dump(P, "shots.json", {"clip": {"id": "example", "title": "example", "why": "a worked example", "spans": [[0, lines[-1]["b"]]]}, "episode": "example", "lang": "en", "people": {"p1": {"name": name, "role": role, "part": "guest"}},
                           "shots": [{"t0": 0 if not i else x["a"], "t1": x["b"], "who": "p1", "speaker": "p1", "mode": "speaker", "size": i % 2, "head": head, "ep": [x["a"], x["b"]], "cam": 0} for i, x in enumerate(lines)]})
    dump(P, "palettes.json", [{"hue": 205, "weight": 1, "bright": "#F3BD86", "main": "#C2782E", "dark": "#633D17", "white": "#F7F4F0", "black": "#120E0A"}])


def preview(P, style): dump(P, "preview.json", {"reels": [{"project": P, "out": P + "/finals", "style": style, "code": "EXAMPLE", "workers": 6}]})
