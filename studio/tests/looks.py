#!/usr/bin/env python3
"""Do the styles still look as approved? Builds every scene, ready picture and moving graphic of the four styles with a drawn speaker and compares the pages with tests/looks.json (the first time under a minute, then a few seconds).
    studio/looks                       compare; the changed scenes are named, exit code 1 when there is one
    studio/looks daylight              only the pages with this word in their name
    studio/looks --pictures            also make the overview pictures again (styles/*/*.jpg; a few minutes), to look at a change
    studio/looks --save                take today's look as the approved one. Only with the yes of the style's owner: studio/CONTRIBUTING.md"""
import glob, hashlib, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.dirname(HERE); sys.path.insert(0, HERE); import base
SAVED = HERE + "/looks.json"; args = [a for a in sys.argv[1:] if a[0] != "-"]; flags = {a for a in sys.argv[1:] if a[0] == "-"}
if flags - {"--save", "--pictures"}: raise SystemExit(__doc__)
J = [("red-stage-scenes-dark", "red-stage-scenes", {"KT": "dark"}), ("red-stage-scenes-light", "red-stage-scenes", {"KT": "light"}), ("red-stage-more-dark", "red-stage-more", {"KT": "dark"}), ("red-stage-more-light", "red-stage-more", {"KT": "light"}), ("red-stage-more-english", "red-stage-more", {"KL": "en"}), ("red-stage-counts", "red-stage-counts", {})]
J += [(f"red-stage-pictures-{k}", "red-stage-pictures", {"KS": str(k)}) for k in range(2)] + [(f"red-stage-moving-{k}", "red-stage-moving", {"KS": str(k)}) for k in range(7)] + [("red-stage-podcast", "red-stage-podcast", {})] + [(f"daylight-{k}", "daylight", {"KS": str(k)}) for k in range(6)]
J += [("red-stage-scenes-calm", "red-stage-scenes", {"MOTION": "calm"}), ("red-stage-podcast-calm", "red-stage-podcast", {"MOTION": "calm"}), ("daylight-calm", "daylight", {"MOTION": "calm"})]
J += [("mascot", "mascot", {}), ("mascot-calm", "mascot", {"MOTION": "calm"}), ("mascot-brand-calm", "mascot", {"KC": "#C2410C", "MOTION": "calm"})]
J = [j for j in J if not args or any(a in j[0] for a in args)]


def page(j):
    """the page of one job, one piece a line, without what differs from computer to computer (folders, sound files)"""
    name, src, env = j; P = f"{base.ROOT}/{name}"; r = subprocess.run([sys.executable, f"{HERE}/pages/{src}.py"], env={**{k: v for k, v in os.environ.items() if k not in ("KT", "KL", "KS", "KC", "MOTION", "MASCOT_COLOR")}, **env, "LOOK_PAGE": name, "AR_DRAFT": "1", "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
    if r.returncode: return name, None, (r.stdout + r.stderr)[-900:]
    t = open(P + "/index.html", encoding="utf8").read().replace(base.ROOT, "@"); t = re.sub(r"<audio\b.*?(</audio>|/>|>)", "", t, flags=re.S); return name, [x for x in re.split(r"\n|(?=<div id=)", t) if x.strip()], None


def scenes(name, lines):
    """the scenes a changed piece belongs to"""
    b = [(x["id"], x["label"]) for x in json.load(open(f"{base.ROOT}/{name}/build/beats.json"))["beats"] if x["type"] == "scene"]; got = []
    for l in lines:
        for i in re.findall(r'(?:id="|#)([A-Za-z]+\d+)', l)[:3]: got += [n for s, n in b if s == i and n not in got]
    return got


if not glob.glob(os.path.dirname(STUDIO) + "/library/sfx/x-*.wav"): raise SystemExit("the sounds are not on this computer yet, and no page builds without them: bash studio/setup.sh")
base.make(); old = json.load(open(SAVED)) if os.path.exists(SAVED) else {}; new, bad, broken = {}, 0, []; h = lambda x: hashlib.sha1(x.encode()).hexdigest()[:8]
first = [j for j in ([x for x in J if x[1] != "daylight"][:1] + [x for x in J if x[1] == "daylight"][:1])]      # one of each length, then the others
with ThreadPoolExecutor(5) as ex:
    done = {r[0]: r for r in ex.map(page, first)}; [base.keep(n) for n, x, e in done.values() if not e]; rest = {r[0]: r for r in ex.map(page, [j for j in J if j[0] not in done])}
    for name, lines, err in ({**done, **rest}[j[0]] for j in J):
        if err: bad += 1; broken.append(name); print(f"✗ {name}: does not build\n{err}"); continue
        new[name] = [h(x) for x in lines]
        if "--save" in flags: continue
        if name not in old: bad += 1; print(f"✗ {name}: not in looks.json yet"); continue
        have = set(old[name]); diff = [x for x, y in zip(lines, new[name]) if y not in have]; gone = len(have - set(new[name]))
        if diff or gone: bad += 1; print(f"✗ {name}: {len(diff)} pieces changed, {gone} gone" + (f". Scenes: {', '.join(scenes(name, diff)[:12])}" if scenes(name, diff) else ". The frame of the style itself (every scene)")); [print("    now: " + re.sub(r"\s+", " ", x)[:170]) for x in diff[:2]]
        else: print(f"✓ {name}")
if "--save" in flags:
    if bad: raise SystemExit("not saved: every page has to build first")
    json.dump({**old, **new}, open(SAVED, "w"), separators=(",", ":")); print(f"saved {len(new)} pages in tests/looks.json")
if "--pictures" in flags:
    import overview; overview.make(J, base.ROOT, STUDIO)
if broken: raise SystemExit(f"\n{len(broken)} pages do not build. Fix that first: it says nothing about the look yet.")
if bad: raise SystemExit("\nThe look changed. Meant so? Show stills before and after (studio/CONTRIBUTING.md). Not meant? Take the change back.")
