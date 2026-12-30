"""Red Stage: the 36 ready pictures of pic(), 2.5 s each (KS=0|1: first or second half, KT, KL)"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/tests", os.environ["STUDIO"] + "/styles/red-stage"]; import base; from redstage import *
import pictures as PC
S = int(os.environ.get("KS", "0")); K = RedStage(base.project(), theme=os.environ.get("KT", "dark"), lang=os.environ.get("KL", "ar"), head=base.HEAD); K.layout([(0, "stage"), (46.6, "face")])
for i, n in enumerate(list(PC.D)[S * 18:S * 18 + 18]): t = i * 2.58; K.title(t, t + 2.54, n.split("-")[0], "*" + " ".join(n.split("-")[1:] or [n]) + "*", size=60, big=80); K.pic(f"p{i}", t, t + 2.54, n, times=[t + .7 + .45 * j for j in range(len(PC.SAY[n]))])
K.caps(off=[(0, 48)]); K.finish_style()
