"""Red Stage, the worked example, in English: the five beats of the style in half a minute.
    studio/look example-red-stage                                                     the stills (how to start it: ../README.md)
The speaker is a drawing and the voice is your Mac's. The messages on screen are made up. Times come from the lines, so another voice or text still fits.
 1  "Nobody reads this message": the message itself, then the verdict   | email, stamp
 2  "And yet, we all send it", eye to eye                                | FACE
 3  three steps, names hidden                                            | the map (spine, teaser)
 4  step one: what to cut                                                | strike
 5  step two: one question                                               | a 3D object (solid)
 6  step three: a date                                                   | calendar
 7  the same message, before and after: the proof                        | compare
 8  the whole map, to save                                               | spine
 9  one easy question; the last page asks what the first one showed      | cta"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/examples", os.environ["STUDIO"] + "/styles/red-stage"]; import standin; from redstage import *
P = standin.folder("example-red-stage")
L = standin.voice(P, [("Nobody reads this message, and you know it.", .35), ("And yet, we all send one, every single day. Me too.", .35), ("You can fix it in three small steps, in one minute.", .3), ("Step one. Cut the long hello, and the sorry before the question.", .3), ("Step two. Ask one single question.", .3),
                      ("Step three. Give a date, so people can answer.", .3), ("Now look at the same message, before and after.", 1.1), ("Cut, ask, date. Save this for your next message.", .35), ("What is the worst message you ever got? Tell me.", 1.2)], "Samantha", 178)
standin.speaker(P, cut=True); standin.preview(P, "Red Stage"); a = lambda i: L[i - 1]["a"]; e = lambda i: L[i]["a"] if i < len(L) else None; at = lambda i, k: a(i) + k * (L[i - 1]["b"] - a(i))      # line i begins; ends where the next one begins; a moment inside it
K = RedStage(P, theme="dark", lang="en", head=standin.HEAD, music={"id": "lo-fi-02", "db": -27.0, "duck": -5.0}, quiet=[(at(7, .86), e(7))])
K.layout([(0, "stage"), (a(2), "face"), (a(3), "stage")])
STEPS, BAD = ["Cut", "Ask", "Date"], "Sorry to bother you again, but"

K.title(0, a(2), "Nobody reads", "[this message]", size=60, big=88, now=True); K.email("m1", 0, a(2), BAD, enter=False, zoom=2.0, stamp="TOO LONG", t_stamp=at(1, .72))
K.title(a(3), a(4), "Fix it", "[in 3 steps]"); K.spine("s0", a(3), a(4), STEPS, teaser=True)
K.title(a(4), a(5), "Step one:", "*cut*"); K.strike("r1", a(4), a(5), [("Hello, how are you?", at(4, .3), at(4, .44)), ("Sorry to bother you", at(4, .56), at(4, .72))])
K.title(a(5), a(6), "Step two:", "*one question*"); K.solid("q1", a(5), a(6), "question")
K.title(a(6), a(7), "Step three:", "*a date*"); K.calendar("c1", a(6), a(7), "May", [(12, 12, at(6, .45))])
K.title(a(7), a(8), "The same message", "*before and after*"); K.compare("b1", a(7), a(8), BAD, "Hi Sam,", ["Can you send the invoice", "before Friday, May 12?"], t_turn=at(7, .6))
K.title(a(8), a(9), "Three steps", "[save them]"); K.spine("s5", a(8), a(9), STEPS); K.fx.via(s0="rise", q1="dive", c1="back", s5="back")
K.title(a(9), K.T, "The worst message", "[you ever got?]", size=60, big=80, stay=True); K.cta("t1", a(9), K.T, "It said...", at(9, .6), hint="Add a comment")
K.caps(); K.finish_style()
