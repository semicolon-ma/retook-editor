"""The voice: a list of lines -> one voice track with the time of every word. The settings are in voice.json (your own: $RETOOK_HOME/mascot/voice.json, it wins).

    studio/run 'python3 $STUDIO/styles/mascot/voice.py <project>'            speaks projects/<project>/script.json
    studio/run 'python3 $STUDIO/styles/mascot/voice.py <project> --mine'     you spoke it yourself: assets/voice.wav is there, only the times are found

script.json: {"lang": "en", "lines": [{"text": "Two people, one house.", "gap": 0.2}, ...]}   gap = silence after the line, in seconds
Writes assets/voice.wav, assets/blank.mp4 (the shared builder wants a picture track), build/words.cut.json, build/lines.json.
Everything runs on this Mac. "engine": "mac" = the voices of macOS; "voicebox" = the free app Voicebox with its Kokoro voices, which sound better: it must be open."""
import json, os, re, subprocess as sp, sys, time, unicodedata, urllib.request as u
import numpy as np
HERE = os.path.dirname(os.path.realpath(__file__)); API = "http://127.0.0.1:17493"; SR = 24000; C, MODEL = {}, ""


def settings():
    """voice.json, yours or the one of the style, and where the transcriber is"""
    global C, MODEL
    sys.path.insert(0, os.path.join(os.environ.get("STUDIO") or os.path.join(HERE, "..", ".."), "kit")); import where
    own = os.path.join(where.HOME, "mascot", "voice.json"); C = json.load(open(own if os.path.exists(own) else os.path.join(HERE, "voice.json"))); MODEL = os.path.join(where.MODELS, "whisper-turbo-mlx"); return where.project


def call(path, body=None, method=None):
    r = u.urlopen(u.Request(API + path, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json"}, method=method), timeout=30).read()
    return json.loads(r) if r else None


def spoken(text, lang):
    """the same line with the names written the way the voice says them right"""
    say = C["say"].get(lang, {})
    return re.sub(r"\b(" + "|".join(sorted(map(re.escape, say), key=len, reverse=True)) + r")\b", lambda m: say[m[0]], text) if say else text


def pcm(path, sr=SR):
    return np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def trim(a, floor=.006, keep=.03):
    n = SR // 100; e = np.array([np.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, len(a) - n, n)]); on = np.where(e > floor)[0]
    return a[max(0, int((on[0] * .01 - keep) * SR)):int((on[-1] * .01 + .01 + keep * 2) * SR)]


def voicebox(lines, lang, tmp):
    try: call("/health")
    except OSError: raise SystemExit("Voicebox is closed: open it, then run this again")
    name = f"{C.get('profile', 'Mascot')} {lang}"; have = {p["name"]: p["id"] for p in call("/profiles")}
    pid = have.get(name) or call("/profiles", {"name": name, "language": lang, "voice_type": "preset", "preset_engine": "kokoro", "preset_voice_id": C["voices"][lang], "default_engine": "kokoro", "description": C.get("description", "made by voice.py; pitch and pace: voice.json")})["id"]
    out = []
    for n, l in enumerate(lines):
        i = call("/generate", {"profile_id": pid, "text": spoken(l["text"], lang), "language": lang, "engine": "kokoro", "seed": C["seed"], "require_downloaded": True, "effects_chain": C["app_effects"]})["id"]
        for _ in range(240):
            h = call("/history/" + i)
            if h["status"] in ("completed", "failed", "error", "cancelled"): break
            time.sleep(.25)
        if h["status"] != "completed": raise SystemExit(f"line {n + 1}: {h['status']} {h.get('error') or ''}")
        f = os.path.join(tmp, f"line-{n + 1}.wav"); open(f, "wb").write(u.urlopen(API + "/audio/" + i, timeout=30).read()); call("/history/" + i, method="DELETE"); out.append(trim(pcm(f)))
    return out


def mac(lines, lang, tmp):
    who = C["mac"].get(lang) or sys.exit(f"no macOS voice for {lang!r} in voice.json"); out = []
    for n, l in enumerate(lines): f = os.path.join(tmp, f"line-{n + 1}.aiff"); sp.run(["say", "-v", who, "-r", str(C["mac"].get("words_a_minute", 175)), "-o", f, spoken(l["text"], lang)], check=True); out.append(trim(pcm(f)))
    return out
def record(lines, lang, tmp): return {"mac": mac, "voicebox": voicebox}[C.get("engine", "voicebox")](lines, lang, tmp)


def finish(raw, tmp, dst):
    a, b = os.path.join(tmp, "raw.wav"), os.path.join(tmp, "pitched.wav")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", a], input=raw.astype(np.float32).tobytes(), check=True)
    if not C.get("pitch_semitones") and C.get("pace", 1) == 1: b = a                          # nothing to change
    else: sp.run([x.format(**C) if "{" in x else {"in.wav": a, "out.wav": b}.get(x, x) for x in C["pitch_command"].split()], check=True, capture_output=True)
    L = C["loudness"]; ln = f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}"
    r = sp.run(["ffmpeg", "-hide_banner", "-i", b, "-af", f"{C['filter']},{ln}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", b, "-af", f"{C['filter']},{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", str(C["output"]["rate"]), "-ac", str(C["output"]["channels"]), dst], check=True)


def plain(s): return re.sub(r"[^a-z0-9]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c)))


def words(voice, lines, lang):
    """when each word of the script is said: the local transcriber gives the times, the script gives the words"""
    import difflib, mlx_whisper
    a16 = pcm(voice, 16000); out = []; heard = []
    for l in lines:
        ws = re.sub(r"\s+([?!:;»])", r"\1", l["text"]).split(); clip = a16[int(l["a"] * 16000):int(l["b"] * 16000)].copy()
        r = mlx_whisper.transcribe(clip, path_or_hf_repo=MODEL, language=lang, word_timestamps=True, condition_on_previous_text=False)
        got = [(plain(w["word"]), w["start"], w["end"]) for s in r["segments"] for w in s["words"] if plain(w["word"])]; heard.append(r["text"].strip())
        # letters of the script against letters heard: every script letter gets a time, also when a name was heard as two words
        A = "".join(plain(w) for w in ws); B, T = "", []
        for w, s, e in got:
            for k in range(len(w)): T.append((s + (e - s) * k / len(w), s + (e - s) * (k + 1) / len(w)))
            B += w
        at = [None] * len(A)
        for m in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
            for k in range(m.size): at[m.a + k] = T[m.b + k]
        dur = l["b"] - l["a"]; known = [(-1, 0.0)] + [(k, (x[0] + x[1]) / 2) for k, x in enumerate(at) if x] + [(len(A), dur)]
        for k in range(len(A)):
            if at[k] is None:
                (p, tp), (q, tq) = max(x for x in known if x[0] < k), min(x for x in known if x[0] > k); c = tp + (tq - tp) * (k - p) / (q - p); at[k] = (c, c)
        n, prev = 0, 0.0
        for w in ws:
            z = len(plain(w))
            if not z: continue
            s, e = max(prev, at[n][0]), at[n + z - 1][1]; e = max(e, s + .06); out.append({"w": w, "s": round(l["a"] + s, 3), "e": round(min(l["a"] + e, l["b"]), 3)}); prev = e; n += z
    return out, heard


def main(P, mine=False):
    P = os.path.abspath(P); S = json.load(open(os.path.join(P, "script.json"))); lang, lines, tmp = S["lang"], S["lines"], os.path.join(P, "build", "voice"); os.makedirs(tmp, exist_ok=True); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
    if mine: return own(P, lines, lang)
    parts, t, k = [np.zeros(int(.06 * SR))], .06, C["pace"]; rec = record(lines, lang, tmp)
    for l, a in zip(lines, rec):
        g = l.get("gap", .18) * k; l["a"], l["b"] = round(t / k, 3), round((t + len(a) / SR) / k, 3); parts += [a, np.zeros(int(g * SR))]; t += len(a) / SR + int(g * SR) / SR
    voice = os.path.join(P, "assets", "voice.wav"); finish(np.concatenate(parts), tmp, voice)
    write(P, voice, lines, *words(voice, lines, lang))
def own(P, lines, lang):
    """your own recording: all lines are found in it at once"""
    voice = os.path.join(P, "assets", "voice.wav"); a = pcm(voice, 16000); W, heard = words(voice, [{"a": 0.0, "b": len(a) / 16000, "text": " ".join(l["text"] for l in lines)}], lang); n = 0
    r = np.array([np.sqrt(np.mean(a[i:i + 160] ** 2)) for i in range(0, len(a) - 160, 160)]); loud = r > np.percentile(r, 95) * .035; on = lambda t: loud[min(len(loud) - 1, int(round(t * 100)))]      # 10 ms each: is there sound?
    for l in lines:                                                                            # the transcriber starts a line inside the pause before it, and ends it too early
        k = sum(1 for w in l["text"].split() if plain(w)); i, j = W[n], W[n + k - 1]; stop = W[n + k]["s"] if n + k < len(W) else len(a) / 16000; n += k
        while not on(i["s"]) and i["s"] < i["e"] - .08: i["s"] = round(i["s"] + .01, 3)
        while on(j["e"]) and j["e"] < stop - .02: j["e"] = round(j["e"] + .01, 3)
        l["a"], l["b"] = i["s"], j["e"]
    write(P, voice, lines, W, heard + [""] * (len(lines) - 1))
def write(P, voice, lines, W, heard):
    json.dump(W, open(os.path.join(P, "build", "words.cut.json"), "w"), ensure_ascii=False)
    json.dump([{"line": n + 1, "a": l["a"], "b": l["b"], "text": l["text"]} for n, l in enumerate(lines)], open(os.path.join(P, "build", "lines.json"), "w"), ensure_ascii=False, indent=1)
    dur = len(pcm(voice, 16000)) / 16000
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xECEFE6:s=108x192:r=30:d={dur + .1:.3f}", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", os.path.join(P, "assets", "blank.mp4")], check=True)
    print(f"voice {dur:.2f} s, {len(W)} words")
    for l, h in zip(lines, heard): print(f"  {l['a']:5.2f}-{l['b']:5.2f}  {l['text']}   | heard: {h}")


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    main(settings()(sys.argv[1]), "--mine" in sys.argv)
