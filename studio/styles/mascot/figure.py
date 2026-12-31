"""The mascot itself. The style moves whatever figure you give it; ROBOT is a stand-in, so that nothing of anybody's brand is in this repository.

Three ways to bring your own. Keep it in your private folder ($RETOOK_HOME/assets/<brand>/mascot/), never in this one:

    me = Figure(head=..., torso=..., arm=..., leg=..., face=eyes, poses={...})      # five shapes: everything moves (arms, eyes, head). ROBOT at the end of this file shows how
    me = Picture("fox.png")                                                         # one picture with a transparent ground: it breathes, nods, walks, jumps
    me = Picture({"stand": "fox.png", "wave": "fox-wave.png"})                      # a picture for each pose

Then in a reel:  me("b-m", "point", 246)  = the drawing, with the names every move looks for:
    #b-m the place, -s squash and jumps, -b breathing, -h the head, -k where it looks, -e blinks, -l and -r the arms (data-o = the shoulder), -w the shadow on the floor."""
import base64, io, math, os
from shapes import *  # noqa: F401,F403
FLOOR_Y, SIZE = 1400, 1.37                                                                  # feet on the floor, about 280 px tall


class Figure:
    """Your own units: `mid` is the middle, `foot` the floor. head, torso, arm, leg = SVG paths around their own joint (head: its middle; torso: the neck; arm and leg: where they hang), 0 = hanging straight down.
    face(name, colour, width) = the eyes; every name in LOOKS must work. on_head, behind_head = drawn with the head (a hat, ears, a screen).
    poses: {"name": dict(L=(angle, 1 = in front of the body, dx, dy), R=..., head=(dx, turn, dy), look=(dx, dy), eyes="open", legs=(left, right), spread=14)}. The left arm swings out with +, the right one with -; 0 hangs down."""
    def __init__(self, head, torso, arm, leg, face, poses, mid=110, foot=250, torso_y=176, leg_y=222, shoulder=(30, 190), head_y=118, spread=14, shadow_w=50, reach=45, skin=(WHITE, SHADE), head_shade="#CFDCB6", chin="M-40 -4 H40 V20 H-40 Z", on_head="", behind_head="", line=(4, 3.2)):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})

    def _pose(self, pose, more):
        if pose not in self.poses: raise SystemExit(f"this mascot has no pose {pose!r}: {', '.join(self.poses)}")
        return {**self.poses[pose], **more}

    def hand(self, pose, x, y=FLOOR_Y, s=SIZE, side=1, flip=False, **more):
        """where the middle of a hand is on the page: a thing that is held starts here. side: 1 = the right one, -1 = the left one"""
        p = self._pose(pose, more); a = (*p["R" if side > 0 else "L"], 0, 0, 0)[:4]; r = math.radians(a[0]); (dx, sy), m = self.shoulder, self.mid
        u, v = m + side * dx + a[2] - math.sin(r) * self.reach, sy + a[3] + math.cos(r) * self.reach
        return x + (m - u if flip else u - m) * s, y + (v - self.foot) * s

    def __call__(self, id, pose, x, y=FLOOR_Y, s=SIZE, eye=None, flip=False, over="", ground=True, lw=.9, **more):
        """over = drawn on top, in the units of the figure. eye = another look than the one of the pose. lw = how thick its lines are"""
        P = self._pose(pose, more); hx, (dx, sy), (thick_, thin) = self.mid, self.shoulder, self.line; fill, shade = self.skin

        def part(d, t, k, front=False):
            w, c = (thin if k == "arm" else thick_) * lw, uid("c"); ox, oy = (6.4, -5) if k == "torso" else (3.6, -3)
            ao = pa(self.chin, "url(#gd)", f'transform="{t}"') if k == "torso" else ""
            return (f'<path d="{d}" transform="translate(-1.4 1.6) {t}" fill="{INK}" stroke="{INK}" stroke-width="{f(w * (1.6 if front else 1))}" stroke-linejoin="round" data-k="d"/><clipPath id="{c}"><path d="{d}" transform="{t}"/></clipPath>'
                    f'<g clip-path="url(#{c})"><path d="{d}" transform="{t}" fill="{shade}"/><path d="{d}" transform="translate({ox} {oy}) {t}" fill="{fill}"/>{ao}</g><path d="{d}" transform="{t}" fill="none" stroke="{INK}" stroke-width="{f(w)}" stroke-linejoin="round" data-k="d"/>')
        legs, sp = P.get("legs", (3, -3)), P.get("spread", self.spread)
        back = part(self.leg, f"translate({hx - sp} {f(self.leg_y)}) rotate({legs[0]})", "leg") + part(self.leg, f"translate({hx + sp} {f(self.leg_y)}) rotate({legs[1]})", "leg") + part(self.torso, f"translate({hx} {self.torso_y})", "torso"); front = ""
        for side, k in ((-1, "L"), (1, "R")):
            a = (*P[k], 0, 0, 0)[:4]; sx, sy2 = hx + side * dx + a[2], sy + a[3]
            arm = f'<g id="{id}-{k.lower()}" data-o="{f(sx)} {f(sy2)}">' + part(self.arm, f"translate({f(sx)} {f(sy2)}) rotate({a[0]})", "arm", a[1]) + "</g>"
            if a[1]: front += arm
            else: back += arm
        h, lk, c, H = (*P.get("head", (0, 0)), 0)[:3], P.get("look", (0, 0)), uid("h"), self.head
        eyes_ = f'<g transform="translate({f(lk[0])} {f(lk[1])})"><g id="{id}-k"><g id="{id}-e">{self.face(eye or P.get("eyes", "open"), INK, 4.6 * lw)}</g></g></g>'
        hd = (f'{self.behind_head}<path d="{H}" transform="translate(-1.4 1.6)" fill="{INK}" stroke="{INK}" stroke-width="{f(thick_ * lw)}" data-k="d"/><clipPath id="{c}"><path d="{H}"/></clipPath><g clip-path="url(#{c})"><path d="{H}" fill="{self.head_shade}"/>'
              f'<path d="{H}" transform="translate(6.500 -6)" fill="url(#hd)"/></g><path d="{H}" fill="none" stroke="{INK}" stroke-width="{f(thick_ * lw)}" data-k="d"/>{self.on_head}{eyes_}')
        head = f'<g transform="translate({hx + h[0]} {f(self.head_y + h[2])}) rotate({h[1]})"><g id="{id}-h">{hd}</g></g>'
        body = f'<g transform="translate({f(x)} {f(y)}) scale({f"{-s if flip else s}"} {s}) translate(-{hx} -{self.foot})">{back}{head}{front}{over}</g>'
        return (f'<g id="{id}-w">{shadow(x, y + 4, self.shadow_w * s)}</g>' if ground else "") + f'<g id="{id}"><g id="{id}-s"><g id="{id}-b">{body}</g></g></g>'


class Picture:
    """a mascot that is a picture (PNG, WebP or JPG; best with a transparent ground, cut close around the figure). files = one path, or {"pose": path}: a pose without a picture uses the first one. height = how tall it stands at s = SIZE, in page px.
    It has no arms or eyes of its own: D.arm and D.look do nothing, D.live lets it breathe and nod, D.walk, D.bump and D.hop move it."""
    def __init__(self, files, height=280, shadow_w=None):
        from PIL import Image
        files = files if isinstance(files, dict) else {"stand": files}; self.poses, self.height, self.pics = tuple(files), height, {}
        for k, p in files.items():
            im = Image.open(os.path.expanduser(p)).convert("RGBA"); box = im.getbbox(); im = im.crop(box) if box else im
            if im.height > height * 3: im = im.resize((round(im.width * height * 3 / im.height), height * 3), Image.LANCZOS)
            b = io.BytesIO(); im.save(b, "PNG", optimize=True); self.pics[k] = ("data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), im.width / im.height)
        self.first = next(iter(files)); self.shadow_w = shadow_w

    def hand(self, pose, x, y=FLOOR_Y, s=SIZE, side=1, flip=False, **more):
        """there is no hand: the side of the figure, at half its height"""
        w = self.height * s / SIZE * self.pics.get(pose, self.pics[self.first])[1]; return x + side * w * .5, y - self.height * s / SIZE * .5

    def __call__(self, id, pose, x, y=FLOOR_Y, s=SIZE, eye=None, flip=False, over="", ground=True, lw=None, **more):
        src, k = self.pics.get(pose, self.pics[self.first]); h = self.height * s / SIZE; w = h * k; none = lambda q: f'<g id="{id}-{q}" data-o="0 0"></g>'
        body = f'<g transform="translate({f(x)} {f(y)}) scale({-1 if flip else 1} 1)"><g id="{id}-h"><image href="{src}" x="{f(-w / 2)}" y="{f(-h)}" width="{f(w)}" height="{f(h)}"/></g>{none("k")}{none("e")}{none("l")}{none("r")}{over}</g>'
        return (f'<g id="{id}-w">{shadow(x, y + 4, self.shadow_w or w * .34)}</g>' if ground else "") + f'<g id="{id}"><g id="{id}-s"><g id="{id}-b">{body}</g></g></g>'


# ---- the stand-in: a small robot with a screen for a face
LOOKS = ("open", "up", "content", "closed", "wink", "wide", "sad", "determined", "joy")


def robot_eyes(k, c=INK, w=4.6):
    """round lights on a screen"""
    X, Y = 22, 0; D_ = lambda s, r=7.5, dy=0: f'<circle cx="{f(s * X)}" cy="{f(Y + dy)}" r="{f(r)}" fill="{c}"/>'; P = lambda d, q=5: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{q}" stroke-linecap="round" stroke-linejoin="round" data-k="c"/>'
    arc = lambda s, b: P(f"M{s*X-10} {Y+b*4} Q{s*X} {Y-b*10} {s*X+10} {Y+b*4}"); two = lambda fn: fn(-1) + fn(1)
    return {"open": lambda: two(D_), "up": lambda: two(lambda s: D_(s, 7.5, -9)), "content": lambda: two(lambda s: arc(s, 1)), "closed": lambda: two(lambda s: P(f"M{s*X-10} {Y+2} H{s*X+10}")), "wink": lambda: D_(-1) + P(f"M{X-10} {Y+2} H{X+10}"),
            "wide": lambda: two(lambda s: D_(s, 11)), "sad": lambda: two(lambda s: D_(s, 6.5, 5) + P(f"M{s*(X+11)} {Y-7} L{s*(X-8)} {Y-14}", 4)), "determined": lambda: two(lambda s: D_(s, 7, 3) + P(f"M{s*(X+11)} {Y-15} L{s*(X-9)} {Y-8}", 4)),
            "joy": lambda: two(lambda s: arc(s, 1)) + P(f"M-9 {Y+15} Q0 {Y+22} 9 {Y+15}", 4)}[k]()


ROBOT = Figure(
    head=rr(-70, -48, 140, 96, 26), torso="M-24 0 H24 Q34 0 35 11 L38 42 Q39 54 27 54 H-27 Q-39 54 -38 42 L-35 11 Q-34 0 -24 0 Z",
    arm="M-6 -2 A6 6 0 0 1 6 -2 V34 A11 11 0 1 1 -6 34 Z", leg="M-7 0 H7 V17 H12 Q16 17 16 22 V28 H-13 V22 Q-13 17 -9 17 H-7 Z", face=robot_eyes,
    behind_head=f'<path d="M0 -48 V-66" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" data-k="d"/>' + ring(0, -72, 8, 4, INK, "ws"), on_head=f'<path d="{rr(-53, -32, 106, 64, 18)}" fill="url(#gy)" stroke="{INK}" stroke-width="3" data-k="d"/>',
    poses={
        "stand": dict(L=(14,), R=(-14,)), "wave": dict(L=(14,), R=(-150, 1, 2, 0), head=(0, -5), eyes="content"), "point": dict(L=(14,), R=(-98, 1, 2, 2), head=(3, 3), look=(9, 0)), "press": dict(L=(30,), R=(-88, 1, 4, 4), head=(5, 6), look=(11, 2), eyes="determined"),
        "think": dict(L=(14,), R=(-166, 1, -8, 16), head=(0, 6), look=(7, -7), eyes="up"), "cheer": dict(L=(132, 1, -4, 2), R=(-132, 1, 4, 2), head=(0, 0, -2), eyes="joy", legs=(16, -16)), "oops": dict(L=(62,), R=(-62,), head=(0, -7), eyes="wide"),
        "shrug": dict(L=(104, 0, 0, 4), R=(-104, 0, 0, 4), head=(0, 6), eyes="up"), "push": dict(L=(-84, 1, 10, 6), R=(-90, 1, 0, 4), head=(5, 5), look=(9, 2), eyes="determined", legs=(20, -14)), "hold": dict(L=(-70, 1, 16, 10), R=(-84, 1, 0, 6), head=(0, 3), look=(6, 3)),
        "sit": dict(L=(26,), R=(-26,), eyes="content", legs=(66, -66), spread=16), "sleep": dict(L=(8,), R=(-8,), head=(3, 11, 4), eyes="closed"), "carry": dict(L=(158, 1, -26, 0), R=(-158, 1, 26, 0), eyes="determined", legs=(10, -10)),
        "pull": dict(L=(14,), R=(-106, 1, 2, 4), head=(-3, -7), look=(8, 0), eyes="determined", legs=(-14, -22)), "walk": dict(L=(-38, 1, 4, 0), R=(-26, 1, 0, 0), head=(3, 4), look=(7, 0), legs=(26, -26), spread=9)})
