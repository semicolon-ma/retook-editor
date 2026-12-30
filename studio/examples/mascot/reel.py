"""Mascot, the worked example, in English: one page a day. Voice only; the voice is your Mac's and the story is made up.
The plan: lines | the picture, without words | the mascot, always at x 246 | the event on the marked words | what it gives to the next picture
A 1-2 | books land on a stack, ten of them, and a plate says how many were read | points, then shrugs | the last book on "ten books", the plate on "finish" | the top book
B 3-4 | the book opens into one page; its lines light up while a clock runs | points at it | the page number on "one page", the clock on "two minutes" | the page
C 5   | the view goes back: the page is one of twelve months, they fill up and close into a thick book | amazed, then glad | the book on "a whole book" | the book
D 6   | the viewer's comment is typed and sent, and a list comes | larger, waves | the comment on "page", the list on "list" | (the end)"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/examples", os.environ["STUDIO"] + "/styles/mascot"]; import standin
P = standin.folder("example-mascot")
standin.voice(P, [("You bought ten books this year.", .35), ("How many did you finish?", .6), ("So read just one page a day.", .45), ("It takes about two minutes.", .55), ("After a year, that is a whole book.", .65), ("Write page, and I send you a list of short ones.", 1.2)], "Samantha", 168)
standin.silent(P); standin.preview(P, "Mascot")
from mascot import *
D = Mascot(P, music={"id": "comical", "db": -24.0, "duck": -4.0}); w, at, G, X = D.word, D.at, GROUND, 246      # w(3, "page") = when line 3 says it; at(3) = its picture starts


# ---- the things of this reel, drawn with the words of shapes.py
def spine(i, x, y, w_, id=None):
    """a book that lies flat, its foot at y"""
    c = (WHITE, G2, WHITE, LIME)[i % 4]; return g(solid(rr(-w_ / 2, -48, w_, 48, 9), c, O, 4, -4, None, 0, "".join(line(f"M{q} -48 V0", 4, SHADE if c == WHITE else WHITE) for q in (-w_ / 2 + 34, w_ / 2 - 34))) + line(f"M{-w_ * .2} -24 H{w_ * .2}", 6, SOFT if c != LIME else ON), x, y, id=id)
def leaf(w_, h, n, lit=None):
    """one page around 0,0: lines of writing and its number; lit = the name of the lines that light up"""
    k = w_ / 420; rows_ = lambda c: "".join(rect(-w_ * .36, -h * .36 + i * 58 * k, w_ * (.72 if i % 4 != 3 else .44), 20 * k, 10 * k, c) for i in range(7))
    return card(-w_ / 2, -h / 2, w_, h, 26 * k) + rows_(G2) + (wiped(lit, -w_ * .37, -h * .38, w_ * .74, h * .72, rows_(LIME)) if lit else "") + (txt(n, 0, h * .43, 54 * k, "middle", 700) if n else "")
def thick_book(w_, h):
    """a closed book that stands, around 0,0"""
    return solid(rr(-w_ / 2 + 22, -h / 2 + 10, w_ - 14, h - 20, 8), WHITE, O, 0, 0, None, 0, "".join(line(f"M{w_ / 2 - 10 - i * 7} {-h / 2 + 10} V{h / 2 - 10}", 2, G2) for i in range(4))) + solid(rr(-w_ / 2, -h / 2, w_ - 24, h, 14), LIME, O, 6, -6, None, 8, line(f"M{-w_ / 2 + 30} {-h / 2} V{h / 2}", 5, LIME2)) + txt("365", 0, 10, w_ * .3, "middle", 800, ON) + txt("pages", 0, w_ * .215, w_ * .165, "middle", 700, ON)


# ============ A   ten books, none of them read
D.say(0, at(2), "You bought", "[ten books] this year.", now=True); D.say(at(2), at(3), "How many did", "you [finish?]")
WIDE = (400, 372, 410, 356, 392, 420, 366, 402, 384, 408); BX = lambda i: 672 + (6, -14, 10, -4, 16, -10, 4, -16, 8, -2)[i]; TOP_Y = G - 9 * 48
A = g(shadow(672, G + 3, 230), id="a-floor") + "".join(spine(i, BX(i), G - i * 48, WIDE[i], f"a-b{i}") for i in range(9)) + hold("a-top", spine(0, BX(9), TOP_Y, WIDE[9], "a-b9")) + label("Finished: 0", 672, TOP_Y - 122, 46, WHITE, "a-zero")
D.scene("a", 0, at(3), A + me("a-m1", "point", X) + me("a-m2", "shrug", X, ground=False), under=OV)
for i in range(3, 10): t = .25 + (w(1, "ten") + .1 - .25) * (i - 3) / 6; D.fade(f"#a-b{i}", t, .3, y=-60); D.sfx("tick", t + .2, f"book {i + 1}", -9 if i < 9 else -3)
D.swap("#a-m1", "#a-m2", at(2) + .1); D.live("a-m1", 0, at(2)); D.live("a-m2", at(2), at(3)); D.fade("#a-zero", w(2, "finish"), .3, y=26); D.sfx("pop", w(2, "finish"), "none was finished")

# ============ B   the top book opens into one page
D.say(at(3), at(4), "So read just", "[one page] a day."); D.say(at(4), at(5), "It takes about", "[two minutes].")
t, SPINE, PAGE = at(3), (BX(9), TOP_Y - 24, WIDE[9], 48), (672, 1010, 420, 560)
R = 74; clock = g(ring(0, 0, R, O, INK, "ws") + f'<circle id="b-run" r="{R - 20}" fill="none" stroke="{LIME}" stroke-width="20" pathLength="1" stroke-dasharray="1 1" transform="rotate(-90)"/>' + txt("2 min", 0, 11, 32, "middle", 800), 882, 768, id="b-clock")
B = blank("b-t") + g("".join(rect(672 - 420 * .36, 1010 - 560 * .36 + i * 58, 420 * (.72 if i % 4 != 3 else .44), 20, 10, G2) for i in (2, 3)), id="b-sign") + hold("b-page", g(leaf(420, 560, "1", "b-lit"), *PAGE[:2])) + g(ring(0, 0, 44, 6, LIME), 672, 1010 + 560 * .43 - 19, id="b-one") + clock
D.scene("b", t, at(5), B + me("b-m", "point", X) + me("b-m2", "think", X, ground=False), under=OV)
D.bye("a-m2", t); D.st("#a-m1-w", {"opacity": 0}, t); [D.off(f"#a-b{i}", t, .15) for i in range(9)]; D.off("#a-zero", t, .1); D.off("#a-floor", t, .15)
D.turns("b-t", t, SPINE, PAGE, 9, 26, "#a-top"); D.fade("#b-sign", t + .14, .12); D.st("#b-sign", {"opacity": 0}, t + .66); D.fade("#b-page", t + .42, .2); D.sfx("whoosh-soft", t + .1, "the book opens", -7)
D.fade("#b-one", w(3, "one"), .3, scale=1.6); D.sfx("pop", w(3, "one"), "page one"); D.swap("#b-m", "#b-m2", at(4) + .1); D.live("b-m", t, at(4)); D.live("b-m2", at(4), at(5))
D.off("#b-one", at(4), .2); D.fade("#b-clock", at(4) + .15, .3, scale=.8); D.st("#b-run", {"strokeDashoffset": 1}, at(4)); T2 = w(4, "minutes") + .4; D.to("#b-run", w(4, "two") - .1, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, T2 - w(4, "two") + .1, "none"); D.wipe("b-lit", w(4, "two") - .1, T2 - w(4, "two") + .1, "none"); D.sfx("success", T2, "two minutes are over", -6)

# ============ C   the view goes back: twelve months of pages, and they close into a book
D.say(at(5), at(6), "After a year,", "that is [a whole book].")
t = at(5); CELL = lambda i: (450 + i % 4 * 142, 790 + i // 4 * 200); BOOK = (672, 1040, 400, 520); GRID = (663, 990, 570, 600); fold = w(5, "whole") - .12
C = hold("c-all", hold("c-year", *(g(leaf(112, 150, ""), *CELL(i), id=f"c-p{i}") for i in range(12)))) + hold("c-book", g(thick_book(400, 520), *BOOK[:2]))
D.scene("c", t, at(6), g(shadow(672, G + 3, 190), id="c-floor") + C + me("c-m1", "oops", X) + me("c-m2", "cheer", X, ground=False), under=OV)
D.bye("b-m2", t); D.st("#b-m-w", {"opacity": 0}, t); D.off("#b-clock", t, .12); D.st("#b-page", {"opacity": 0}, t + .02); D.pull_back("#c-year", t, PAGE[:2], CELL(0), 420 / 112); D.sfx("whoosh-soft", t + .1, "the view goes back", -7)
for i in range(1, 12): D.fade(f"#c-p{i}", t + .45 + (fold - .35 - t - .45) * (i - 1) / 10, .25, y=14)
D.goes("#c-all", fold, GRID, BOOK, .45, .16, .16); D.comes("#c-book", fold, GRID, BOOK, .45, .1, .16); D.fade("#c-floor", fold + .2, .3); D.sfx("stamp", fold + .4, "the book is shut", -3); D.swap("#c-m1", "#c-m2", fold + .3); D.live("c-m1", t, fold + .3); D.live("c-m2", fold + .3, at(6)); D.lift("#c-m2-s", fold + .42)

# ============ D   the viewer's turn
D.say(at(6), D.T, "Write [page], and I send you", "a [list] of short ones.")
t = at(6); END = (842, 1258, 210, 273); q = g(field("d-q", "page"), 275, 664)
LIST = card(-170, -230, 340, 460, 34) + txt("Short books", -128, -150, 42, "start", 700) + "".join(rect(-128, -96 + i * 76, 44, 44, 12, LIME) + line(f"M{-118} {-74 + i * 76} l9 9 l16 -18", 5, ON) + rect(-66, -84 + i * 76, 150 if i % 2 else 186, 20, 10, G2) for i in range(4))
D.scene("d", t, D.T, g(shadow(842, G + 3, 110), id="d-floor") + q + g(LIST, 640, 1130, id="d-list") + hold("d-book", g(thick_book(400, 520), *END[:2], END[2] / 400)) + me("d-m1", "stand", 270, G, 1.9) + me("d-m2", "wave", 270, G, 1.9, ground=False))
D.bye("c-m2", t); D.travel("#d-m1", t, (X, G, S), (270, G, 1.9)); D.becomes("#c-book", "#d-book", t, BOOK, END); D.sfx("whoosh-soft", t + .1, "the book makes room", -7)
D.fade("#d-floor", t + .35, .25); D.comment("d-q", w(6, "page"), w(6, "send")); D.sfx("click", w(6, "send") + .05, "the comment is sent"); D.fade("#d-list", w(6, "list") - .06, .4, y=70, scale=.86); D.sfx("pop", w(6, "list"), "the list comes")
D.swap("#d-m1", "#d-m2", w(6, "list")); D.live("d-m1", t, w(6, "list")); D.live("d-m2", w(6, "list"), D.T); D.arm("d-m2", "r", w(6, "list"), 40, 0, .3)
D.stills(); D.done()
