"""Daylight: its 54 pictures, 4.6 s each, nine to a page (KS=0..5)"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/tests", os.environ["STUDIO"] + "/styles/daylight"]; import base; import pictures as PX; from daylight import *
N, d = list(PX.PICS)[9 * int(os.environ.get("KS", "0")):][:9], 4.6; T = len(N) * d
M = Daylight(base.project(T), series="Image", head=base.HEAD); M.layout([(0, "stage")])
for i, n in enumerate(N): a = i * d; M.title(a, a + d, n, now=True); M.pic(f"p{i}", a, a + d, n, sounds=False)
M.caps(); M.finish_style()
