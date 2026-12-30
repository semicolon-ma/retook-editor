"""Red Stage Podcast, the worked example, in English: a short clip of one guest. A real clip comes out of podcast.py, which also finds the speakers and the shots (STYLE.md, section 1).
The speaker is a drawing and the voice is your Mac's; the bread is made up.
 1-2  the question and where the story begins, eye to eye   | FACE
 3    what was wanted and what came out                     | under: a line and a mountain below it
 4    one small step a week                                 | stairs
 5    the part nobody sees                                  | roots
 6    what it means for you                                 | FACE to the end"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/examples", os.environ["STUDIO"] + "/styles/red-stage-podcast"]; import standin
P = standin.folder("example-red-stage-podcast")
LN = standin.voice(P, [("How long does it take to get good at something?", .4), ("My first hundred loaves of bread were bricks.", .35), ("I wanted a perfect bread, and I got a stone.", .4), ("So every single week, I changed one small thing.", .4), ("What you eat today is the last part. The roots are ten years of early mornings.", .45),
                      ("So please, never compare your first week with my ten years.", 1.2)], "Daniel", 172)
standin.speaker(P); standin.clip(P, LN, "A Baker", "Example guest"); standin.preview(P, "Red Stage Podcast")
from vectors import *
a = lambda i: LN[i - 1]["a"]; at = lambda i, k: a(i) + k * (LN[i - 1]["b"] - a(i))
K = Vector(P, lang="en", music={"id": "lo-fi-02", "db": -27.0, "duck": -5.0})
K.under(a(3), a(4), "Perfect", "A stone", at(3, .3), at(3, .74), via="rise")
K.stairs(a(4), a(5), (at(4, .25), at(4, .85)), "Good bread", at(4, .85))
K.roots(a(5), a(6), at(5, .5), at(5, .72), via="back")
K.caps(["How long does it take", "to get *good* / at something?", "My first hundred loaves / of bread were *bricks.*", "I wanted a *perfect* bread,", "and I got / a *stone.*", "So every single *week,*", "I changed / +one small thing.+", "What you eat today / is the *last part.*", "The *roots* / are ten years / of early mornings.", "So please, *never compare*", "your first week / with my [ten years.]"])
K.finish_style()
