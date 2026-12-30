"""Mascot: every pose and look of the stand-in, the words to draw with, every way one picture becomes the next, the viewer's comment and one page that stays (English)"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/tests", os.environ["STUDIO"] + "/styles/mascot"]; import base, standin; from mascot import *
SAY = ["One two three four.", "Five six seven eight.", "Nine ten eleven twelve.", "Another one comes here.", "The view goes back.", "One page that stays.", "Write yes to me."]; d = 4.0; T = d * len(SAY)
P = base.project(T); standin.dump(P, "lines.json", [{"line": i + 1, "a": round(i * d, 2), "b": round(i * d + d - .4, 2), "text": t} for i, t in enumerate(SAY)])
standin.dump(P, "words.cut.json", [{"w": w, "s": round(i * d + .3 + .6 * k, 2), "e": round(i * d + .8 + .6 * k, 2)} for i, t in enumerate(SAY) for k, w in enumerate(t.split())])
if not os.path.exists(P + "/assets/blank.mp4"): standin.silent(P)
C = os.environ.get("KC"); D = Mascot(P, tail=0, color=brand(C) if C else "warm"); at = lambda i: (i - 1) * d; L = list(ROBOT.poses)  # noqa: F405
for i, t in enumerate(SAY): *a, z = t.split(); D.say(at(i + 1), at(i + 2), " ".join(a[:2]), " ".join(a[2:]) + (" " if a[2:] else "") + f"[{z[:-1]}]{z[-1]}", now=not i)
name = lambda t, x, y: txt(t, x, y + 42, 27, "middle", 500, SOFT)
row = lambda n, names, y, s=.86: "".join(me(f"{n}{i}", p, 180 + i * 180, y, s) + name(p, 180 + i * 180, y) for i, p in enumerate(names))
D.scene("a", 0, at(2), row("a-u", L[:5], 900) + row("a-v", L[5:10], 1150) + row("a-w", L[10:], 1400)); [D.live(f"a-u{i}", 0, at(2)) for i in range(5)]; D.arm("a-u1", "r", 1, 20); D.look("a-u0", 1, 6); D.hop("a-v0", 2); D.bump("a-v1", 2.6);
from figure import LOOKS
D.scene("b", at(2), at(3), "".join(me(f"b-m{i}", "stand", 180 + i % 5 * 180, 1020 + i // 5 * 330, .95, eye=e, flip=i > 6) + name(e, 180 + i % 5 * 180, 1020 + i // 5 * 330) for i, e in enumerate(LOOKS)))
ONE, TWO, TRI = (420, 960, 300, 380), (660, 1040, 400, 520), (640, 900, 420, 220)
D.scene("c", at(3), at(4), shadow(420, 1400, 160) + hold("c-card", card(270, 770, 300, 380)) + box(640, 1180, 180, 210, 40) + ball(860, 860, 50) + solid(rr(640, 800, 130, 130, 24), LIME) + tube("M620 1010 H900", 26) + label("A label", 720, 1090, id="c-l") + spark(900, 1000) + g(tick := line("M0 0 l20 20 l34 -40", 9), 420, 960, id="c-t") + me("c-m", "hold", 200), under=OV)
D.fade("#c-l", at(3) + 1.8, .3, y=20); D.lift("#c-t", at(3) + 2); D.live("c-m", at(3), at(4))
D.scene("d", at(4), at(5), blank("d-t") + hold("d-new", card(460, 780, 400, 520)) + hold("d-two", card(430, 790, 420, 220)) + me("d-m", "point", 200) + me("d-m2", "cheer", 200, ground=False), under=OV)
D.bye("c-m", at(4)); D.turns("d-t", at(4), ONE, TWO, 20, 26, "#c-card"); D.fade("#d-new", at(4) + .4, .2); D.goes("#d-new", at(4) + 2, TWO, TRI); D.comes("#d-two", at(4) + 2, TWO, TRI); D.swap("#d-m", "#d-m2", at(4) + 2.2)
D.scene("e", at(5), at(6), hold("e-all", *(card(380 + i % 3 * 170, 760 + i // 3 * 200, 150, 180, 20) for i in range(9))) + me("e-m", "think", 200), under=OV); D.bye("d-m2", at(5)); D.pull_back("#e-all", at(5), TRI[:2], (455, 850), 2.4); D.walk("e-m", at(5) + 2.4, 0, 40)
B = D.story("f", at(6), at(7), {"x": (card(-150, -110, 300, 220), 300, 220), "y": (solid(rr(-150, -110, 300, 220, 30), LIME), 300, 220), "z": (card(-300, -100, 600, 200), 600, 200)}, front=me("f-m", "shrug", 540)); B.put("x", 540, 880, 1.2); B.row(at(6) + 1, "x", "y"); B.room(at(6) + 2.2, "x", "y", new="z", z=.6)
D.scene("g", at(7), D.T, g(field("g-q", "yes"), 275, 664) + hold("g-c", card(560, 900, 300, 400)) + me("g-m", "wave", 270, GROUND, 1.9)); D.comment("g-q", at(7) + .9, at(7) + 1.5); D.becomes("#f__z", "#g-c", at(7), (540, 880, 600, 200), (710, 1100, 300, 400)); D.travel("#g-m", at(7), (200, GROUND, S), (270, GROUND, 1.9))
D.stills(); D.done()
