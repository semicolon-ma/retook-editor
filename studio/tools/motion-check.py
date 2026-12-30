#!/usr/bin/env python3
"""The checks of the motionmaxxing skill that are fair for the studio styles, on the newest finished video and on the page of a project.
    studio/motion-check <project> [more projects]
What it leaves out, and why: kit/PLAN.md. A ✓ means "nothing found by a script". Look at build/motion/sheet.jpg yourself before you call a video good."""
import glob, json, os, re, subprocess, sys
g = os.environ["STUDIO"]; home = os.environ["RETOOK_HOME"]; skill = os.path.expanduser("~/.claude/skills/motionmaxxing/scripts")
HOLD, STILL = 2.2, 3.0                       # the last page stays longer than the skill's 1.4 s: the question has to be read
FAIR = {"C1", "C2", "C3", "C4", "C6", "P1", "T1", "V1", "V2", "V5"}      # C7, D1 take the captions for a layout; V4, C5 do not fit these drawings

def start(p):
    d = f"{home}/projects/{p}"; out = f"{d}/build/motion"; os.makedirs(out, exist_ok=True)
    v = max(glob.glob(f"{d}/finals/*.mp4"), key=os.path.getmtime, default=None); js = {}
    if v: js["film"] = subprocess.Popen([f"{g}/run", f"python3 '{skill}/look.py' '{v}' --out '{out}' --hold-warn {HOLD} --expect-audio"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if os.path.exists(f"{d}/index.html"): js["page"] = subprocess.Popen([f"{g}/run", f"node '{skill}/lint.mjs' '{d}/index.html' --json"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return d, out, v, js

def report(p, d, out, v, js):
    bad = []; say = lambda ok, text: (print(("  ✓ " if ok else "  ✗ ") + text), None if ok else bad.append(text))
    print(f"== {p}" + (f"  ({os.path.relpath(v, d)})" if v else "  (no finished video yet)"))
    if "film" in js:
        text = js["film"].communicate()[0]
        try: r = json.load(open(f"{out}/gates.json"))
        except (OSError, ValueError): r = None
        if not r or os.path.realpath(os.path.join(home, "projects", r["film"])) != os.path.realpath(v) and os.path.basename(r["film"]) != os.path.basename(v): say(False, "the video could not be read: " + text.strip()[-300:])
        else:
            for q in r["gates"]:
                if q["id"] in ("G0", "G2"): say(q["status"] != "FAIL", {"G0": "the video is whole, with sound", "G2": "no empty picture"}[q["id"]] + ": " + q["detail"])
            hold = next((re.search(r"end hold ([\d.]+)", q["detail"]) for q in r["gates"] if q["id"] == "G3"), None)
            if hold: say(float(hold[1]) <= HOLD, f"the last picture stands still for {hold[1]} s (up to {HOLD})")
            rows = [x.split() for x in open(f"{out}/still.txt") if x.strip() and x[0] != "#"]      # start end duration
            long_ = [f"{x[0]} to {x[1]} s" for x in rows if float(x[2]) > STILL]; say(not long_, f"nothing stands dead still for more than {STILL:.0f} s" + (": " + ", ".join(long_) if long_ else ""))
            print(f"  · movement {r['motion_mean_luma_diff']} (a number to compare your own videos with; the skill's 4 to 10 is no target here)")
    if "page" in js:
        o, e = js["page"].communicate()
        try: rules = json.loads(o)["rules"]
        except (ValueError, KeyError): say(False, "the page could not be read: " + (e or o).strip()[-300:]); rules = []
        hits = [q for q in rules if q["id"] in FAIR and q["status"] == "FAIL"]
        for q in hits: say(False, f"{q['name']} ({q['id']}): " + "; ".join(f"{(h.get('times') or ['?'])[0]} s \"{(h.get('text') or h.get('snippet') or '')[:50]}\"" for h in q["hits"][:3]))
        if rules and not hits: say(True, f"none of {len(FAIR)} signs of a machine-made page")
    return bad

if len(sys.argv) < 2: sys.exit(__doc__)
if not os.path.isdir(skill): sys.exit("The skill motionmaxxing is not installed: see kit/PLAN.md")
wrong = 0
for k in range(1, len(sys.argv), 2):         # two projects at a time
    jobs = [(p, *start(p)) for p in sys.argv[k:k + 2]]; wrong += sum(bool(report(*j)) for j in jobs)
print("Now look at build/motion/sheet.jpg yourself: a script can't see whether one picture causes the next."); sys.exit(1 if wrong else 0)
