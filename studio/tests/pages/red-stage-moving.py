"""Red Stage: the 54 moving graphics of move(), 4.6 s each, ten to a page. KS=0..5: the graphics; KS=6: moments tied to words, own words, short and long scenes (KT, KL)"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/tests", os.environ["STUDIO"] + "/styles/red-stage"]; import base; from redstage import *
import moving as MV
S = int(os.environ.get("KS", "0")); K = RedStage(base.project(), theme=os.environ.get("KT", "dark"), lang=os.environ.get("KL", "ar"), head=base.HEAD); K.layout([(0, "stage"), (46.6, "face")])
if S < 6:
    names = list(MV.S)[10 * S:10 * S + 10]; names = os.environ["ONLY"].split(",") if os.environ.get("ONLY") else names
    for i, n in enumerate(names): t = i * 4.6; K.title(t, t + 4.56, n.split("-")[0], "*" + " ".join(n.split("-")[1:]) + "*"); K.move(f"m{i}", t, t + 4.56, n)
else:      # (start, end, name, seconds of the moments, own words)
    for i, (a, b, n, ts, w) in enumerate([(0, 5, "startup-iceberg", (1.5, 2.5, 3.2, 4.0), {"النجاح": "ألف كليان", "الفشل": "ثلاث سنين ديال الخدمة"}), (5, 10, "news-chess", (8.5,), None), (10, 15, "startup-domino", (11.5, 14), None), (15, 19, "tools-box", (15.6, 16.6, 17.2, 18.2), None),
                                          (19, 20.6, "cto-climb", (), {"القمة": "My product"}), (20.6, 27.6, "sentry-radar", (24.6,), None), (27.6, 31, "cto-hats", (28, 28.7, 29.4, 30.1), ["كود", "Design", "فاتورات", "كليان", "كلشي بوحدي", "أنا"]), (31, 36, "cto-friday", (31.8, 34.6), None),
                                          (36, 38, "cto-chapter", (37,), {"1": "12"}), (38, 42, "startup-pivot", (38.6, 39.6), {"الفكرة 1": "تطبيق صغير", "الفكرة 2": "المنصة الكبيرة"}), (42, 46.6, "cto-juggling", (), None)]): K.title(a, b - .04, n.split("-")[0], "*" + " ".join(n.split("-")[1:]) + "*"); K.move(f"m{i}", a, b - .04, n, words=w, times=ts)
K.caps(off=[(0, 48)]); K.finish_style()
