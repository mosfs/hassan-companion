"""TB companion, 2D pixel-art version: a man from the south of Yemen (v2, from the owner's reference photos).

Masr: dusty mauve-grey (Kashmiri shawl "T4") with a dark-red embroidered border and paisley. Navy long-sleeve shirt,
dark striped shawl over both shoulders with white tassels, dark striped ma'awaz with white tassels down the front
edge and hem, beige slide sandals. No face: the head is plain, on purpose.
Side-view walk cycle (8 frames) + front view (idle, wave). Drawn pixel by pixel, then scaled up with hard edges.
Run: /usr/bin/python3 pixel2d.py  -> preview/pixel2d.gif
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent / "preview"
W, H = 40, 54
UP = 6

# colour = (light, mid, dark)
SKIN = ((222, 168, 118), (190, 132, 86), (146, 96, 60))
MASR = ((192, 172, 168), (162, 142, 140), (122, 104, 102))
EMB_RED, EMB_DARK = (132, 30, 44), (74, 38, 36)
SHIRT = ((56, 78, 160), (36, 54, 124), (22, 34, 86))
SHAWL = ((88, 84, 102), (62, 58, 76), (40, 38, 52))
SHAWL_STRIPE, SHAWL_THIN = (104, 100, 120), (146, 144, 158)
MAAWAZ = ((72, 70, 86), (50, 48, 62), (32, 30, 42))
STRIPE_SILVER, STRIPE_LILAC = (156, 156, 170), (118, 108, 150)
TASSEL = (244, 244, 246)
BELT = ((52, 50, 60), (36, 34, 44), (24, 22, 30))
SANDAL = ((218, 208, 190), (188, 178, 160), (142, 134, 120))
OUTLINE = (22, 16, 18)

# Outfits: the same drawing with other colours. "home" = the owner's reference clothes.
OUTFITS = {
    "home": {},
    "herald": {                                                   # court herald: white thobe, black bisht with gold
        "SHIRT": ((252, 250, 244), (230, 228, 218), (186, 184, 174)),
        "SHAWL": ((46, 44, 50), (28, 26, 32), (14, 12, 18)),
        "SHAWL_STRIPE": (212, 172, 64), "SHAWL_THIN": (240, 206, 110),
        "MAAWAZ": ((252, 250, 244), (230, 228, 218), (186, 184, 174)),
        "STRIPE_SILVER": (230, 228, 218), "STRIPE_LILAC": (230, 228, 218),
        "TASSEL": (240, 200, 90),
        "MASR": ((250, 250, 246), (232, 232, 226), (190, 190, 182)), "EMB_RED": (212, 172, 64), "EMB_DARK": (160, 120, 40),
        "BELT": ((232, 196, 96), (212, 172, 64), (160, 120, 40)),
    },
    "commander": {                                                # army leader: khaki, olive, gold epaulettes
        "SHIRT": ((176, 158, 108), (150, 132, 84), (108, 94, 58)),
        "SHAWL": ((104, 112, 70), (82, 90, 52), (58, 64, 36)),
        "SHAWL_STRIPE": (212, 172, 64), "SHAWL_THIN": (120, 128, 84),
        "MAAWAZ": ((104, 112, 70), (82, 90, 52), (58, 64, 36)),
        "STRIPE_SILVER": (96, 104, 62), "STRIPE_LILAC": (70, 78, 44),
        "TASSEL": (220, 180, 70),
        "MASR": ((112, 120, 74), (88, 96, 56), (62, 68, 38)), "EMB_RED": (212, 172, 64), "EMB_DARK": (150, 110, 36),
        "BELT": ((96, 70, 40), (74, 52, 30), (50, 34, 20)),
    },
}


class dressed:
    """with dressed("herald"): ...draw...  Swaps the colour constants for one outfit, then puts them back."""

    def __init__(self, name: str) -> None:
        self.new, self.old = OUTFITS.get(name, {}), {}

    def __enter__(self):
        g = globals()
        for k, v in self.new.items():
            self.old[k] = g[k]; g[k] = v
        return self

    def __exit__(self, *exc) -> None:
        globals().update(self.old)


class Canvas:
    def __init__(self) -> None:
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x, y, c) -> None:
        if 0 <= x < W and 0 <= y < H:
            self.px[x, y] = (*c[:3], 255)

    def rect(self, x0, y0, x1, y1, c) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c)

    def part(self, x0, y0, x1, y1, tones) -> None:
        """Filled block lit from the upper left: light left edge, dark right edge and bottom."""
        l, m, d = tones
        self.rect(x0, y0, x1, y1, m)
        self.rect(x0, y0, x0, y1, l)
        self.rect(x1, y0, x1, y1, d)
        if x1 - x0 > 4:
            self.rect(x1 - 1, y0, x1 - 1, y1, d)

    def line(self, x0, y0, x1, y1, c, w=1) -> None:
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
            self.rect(x - w // 2, y - w // 2, x - w // 2 + w - 1, y - w // 2 + w - 1, c)

    def outline(self) -> Image.Image:
        out = self.im.copy(); o = out.load()
        for y in range(H):
            for x in range(W):
                if self.px[x, y][3] == 0 and any(
                        0 <= x + dx < W and 0 <= y + dy < H and self.px[x + dx, y + dy][3]
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    o[x, y] = (*OUTLINE, 255)
        return out



def maawaz_rows(cv: Canvas, y0: int, y1: int, span, phase_shift: int = 0) -> None:
    """Dark ma'awaz with thin horizontal silver and lilac stripes. span(y) -> (x0, x1)."""
    for y in range(y0, y1 + 1):
        x0, x1 = span(y)
        k = (y - y0) % 6
        for x in range(x0, x1 + 1):
            col = MAAWAZ[1]
            if x == x0:
                col = MAAWAZ[0]
            elif x >= x1 - 1:
                col = MAAWAZ[2]
            if k == 2 and x0 < x < x1 - 1:
                col = STRIPE_SILVER
            elif k == 4 and x0 < x < x1 - 1 and (x + phase_shift) % 2:
                col = STRIPE_LILAC
            cv.dot(x, y, col)


def masr(cv: Canvas, x0, x1, y0, y1) -> None:
    """Wrapped T4 shawl: mauve-grey wraps, the dark-red embroidered border running along the wrap edge, a paisley."""
    cv.part(x0, y0 + 1, x1, y1, MASR)
    cv.rect(x0 + 2, y0, x1 - 2, y0, MASR[1]); cv.rect(x0 + 3, y0, x1 - 5, y0, MASR[0])
    for y in range(y0 + 1, y1 + 1):                               # soft diagonal wrap folds
        for x in range(x0, x1 + 1):
            if (x + 2 * y) % 9 == 0:
                cv.dot(x, y, MASR[2])
    by = y1 - 2                                                   # embroidered border band along the lower wrap
    for x in range(x0, x1 + 1):
        cv.dot(x, by, EMB_RED if x % 2 else EMB_DARK)
        if x % 3 == 0:
            cv.dot(x, by - 1, EMB_RED)                            # little loops on the edge
    cx, cy = x0 + 4, by - 5                                       # paisley (teardrop with a curled tip) on the front
    shape = ("..##.",
             ".####",
             "#####",
             "####.",
             ".##..",
             "..#..")
    for dy, row in enumerate(shape):
        for dx, ch in enumerate(row):
            if ch == "#":
                cv.dot(cx + dx, cy + dy, EMB_RED)
    cv.dot(cx + 2, cy + 2, EMB_DARK); cv.dot(cx + 1, cy + 3, EMB_DARK)
    cv.rect(x0 + 1, y1, x1 - 1, y1, MASR[2])


def head_plain(cv: Canvas, x0, x1, y0, y1) -> None:
    """Head with no face: just a softly shaded skin shape."""
    cv.part(x0, y0, x1, y1, SKIN)
    cv.rect(x0 + 1, y1 + 1, x1 - 1, y1 + 1, SKIN[2])              # rounded chin


def tassels(cv: Canvas, pts) -> None:
    for x, y in pts:
        cv.dot(x, y, TASSEL)


# ----------------------------------------------------------------------------------- front view
def front(wave=-1, bob=0, shield=False, hand=None, tea=False, rpg=False, scroll=False, misbaha=None, takbir=False, climb=None) -> Image.Image:
    """wave: -1 none, 0/1 hand side to side. shield: both arms up over the head (being hit, or lifted by the mouse).
    hand: 0/1 right hand held out for a handshake (two heights, so it shakes). tea: holding a small glass of tea.
    rpg: an RPG on the shoulder, both hands on it. misbaha: 0..7, both hands at the chest passing prayer beads.
    takbir: both hands raised beside the head (adhan time)."""
    cv = Canvas(); b = bob
    # sandals with toes showing
    for fx in (12, 22):
        cv.rect(fx + 1, 48 + b, fx + 4, 48 + b, SKIN[1])
        cv.part(fx, 49 + b, fx + 5, 50 + b, SANDAL)
    # ma'awaz: front overlap edge with tassels, tassels on the hem
    maawaz_rows(cv, 36 + b, 47 + b, lambda y: (11, 28) if y < 44 + b else (10, 29))
    cv.line(24, 36 + b, 26, 47 + b, MAAWAZ[2])
    tassels(cv, [(25 + (y - 37) // 5, y + b) for y in range(37, 48, 2)])
    tassels(cv, [(x, 48 + b) for x in range(11, 29, 3)])
    cv.rect(13, 44 + b, 15, 44 + b, TASSEL); cv.dot(14, 45 + b, TASSEL)          # small woven motif
    # navy shirt
    cv.part(11, 24 + b, 28, 35 + b, SHIRT)
    cv.rect(18, 24 + b, 21, 24 + b, SHIRT[2]); cv.dot(19, 25 + b, SHIRT[2]); cv.dot(20, 25 + b, SHIRT[2])
    for y in range(27, 34, 3):
        cv.dot(20, y + b, SHIRT[0])
    # belt with the white tassel ornament
    cv.part(11, 34 + b, 28, 35 + b, BELT)
    cv.rect(17, 36 + b, 19, 36 + b, TASSEL); cv.dot(18, 37 + b, TASSEL); cv.dot(18, 38 + b, STRIPE_LILAC)
    # shawl over both shoulders, hanging down the front on both sides, striped, white tassel edges
    cv.rect(9, 23 + b, 30, 25 + b, SHAWL[1]); cv.rect(9, 23 + b, 30, 23 + b, SHAWL[0])
    for x0, x1 in ((9, 14), (25, 30)):
        cv.part(x0, 24 + b, x1, 39 + b, SHAWL)
        for x in range(x0 + 1, x1):
            if (x - x0) % 2 == 1:
                cv.rect(x, 24 + b, x, 39 + b, SHAWL_STRIPE if (x - x0) % 4 == 1 else SHAWL_THIN)
    tassels(cv, [(8, y + b) for y in range(25, 40, 2)] + [(31, y + b) for y in range(25, 40, 2)])
    tassels(cv, [(x, 40 + b) for x in list(range(9, 15, 2)) + list(range(25, 31, 2))])
    # arms (navy sleeves)
    if not (shield or rpg or takbir or misbaha is not None or climb is not None):
        cv.part(6, 26 + b, 8, 37 + b, SHIRT); cv.part(6, 38 + b, 8, 39 + b, SKIN)
    if shield or rpg or climb is not None:
        pass
    elif takbir:
        pass                                                      # drawn after the head, below
    elif misbaha is not None:                                     # hands together at the chest with a misbaha
        cv.line(8, 27 + b, 15, 32 + b, SHIRT[1], 3); cv.line(31, 27 + b, 24, 32 + b, SHIRT[0], 3)
        beads = [(16, 34), (17, 36), (18, 37), (20, 37), (21, 36), (22, 34), (21, 33), (18, 33)]
        for i, (bx, by) in enumerate(beads):
            cv.dot(bx, by + b, (250, 214, 120) if i == misbaha % len(beads) else (150, 92, 40))
        cv.rect(19, 38 + b, 19, 40 + b, (40, 120, 70)); cv.dot(18, 41 + b, (40, 120, 70)); cv.dot(20, 41 + b, (40, 120, 70))
        cv.part(15, 31 + b, 17, 33 + b, SKIN); cv.part(22, 31 + b, 24, 33 + b, SKIN)
    elif hand is not None:                                        # handshake: arm out, hand open, moving up and down
        hy = 29 + b + (1 if hand else -1)
        cv.line(31, 27 + b, 37, hy, SHIRT[1], 3)
        cv.part(37, hy - 2, 39, hy + 1, SKIN); cv.dot(38, hy - 3, SKIN[0])
        if scroll:                                                # rolled royal message with a red seal
            cv.rect(36, hy - 9, 39, hy - 3, (238, 226, 196)); cv.rect(36, hy - 9, 39, hy - 9, (200, 184, 150))
            cv.rect(36, hy - 3, 39, hy - 3, (200, 184, 150)); cv.part(37, hy - 7, 38, hy - 5, ((210, 40, 40), (170, 24, 30), (120, 16, 20)))
    elif tea:                                                     # elbow bent, small glass of tea held up
        cv.part(31, 26 + b, 33, 31 + b, SHIRT); cv.line(32, 31 + b, 34, 24 + b, SHIRT[1], 3)
        cv.part(33, 21 + b, 35, 23 + b, SKIN)
        cv.rect(34, 17 + b, 36, 20 + b, (196, 104, 32)); cv.rect(34, 17 + b, 36, 17 + b, (240, 220, 200))
        cv.dot(36, 18 + b, (250, 250, 250))
    elif wave < 0:
        cv.part(31, 26 + b, 33, 37 + b, SHIRT); cv.part(31, 38 + b, 33, 39 + b, SKIN)
    else:
        hx = 35 + (1 if wave else -1)
        cv.line(32, 27 + b, hx, 15 + b, SHIRT[1], 3)
        cv.part(hx - 1, 10 + b, hx + 1, 13 + b, SKIN); cv.dot(hx - 2, 11 + b, SKIN[0]); cv.dot(hx + 2, 12 + b, SKIN[1])
    # head: no face
    cv.part(16, 21 + b, 23, 23 + b, SKIN)                         # neck
    head_plain(cv, 12, 27, 11 + b, 21 + b)
    cv.rect(11, 15 + b, 11, 17 + b, SKIN[2]); cv.rect(28, 15 + b, 28, 17 + b, SKIN[2])   # ears
    # masr + its tail falling behind the left ear
    masr(cv, 10, 29, 3 + b, 12 + b)
    for i, y in enumerate(range(10, 22)):
        x = 8 + (1 if i % 4 < 2 else 0) - (1 if i > 8 else 0)
        cv.rect(x, y + b, x + 1, y + b, EMB_RED if i in (9, 10) else MASR[1])
    if shield:                                                    # both arms crossed over the head
        cv.line(8, 27 + b, 16, 4 + b, SHIRT[1], 3); cv.line(31, 27 + b, 23, 4 + b, SHIRT[0], 3)
        cv.part(15, 1 + b, 18, 4 + b, SKIN); cv.part(21, 1 + b, 24, 4 + b, SKIN)
    if climb is not None:                                         # climbing (0/1 alternate) or hanging (2)
        ly, ry = {0: (2, 13), 1: (13, 2), 2: (1, 1)}[climb]
        cv.line(8, 27 + b, 8, ly + 4 + b, SHIRT[1], 3); cv.line(31, 27 + b, 31, ry + 4 + b, SHIRT[0], 3)
        cv.part(6, ly + b, 9, ly + 3 + b, SKIN); cv.part(30, ry + b, 33, ry + 3 + b, SKIN)
    if takbir:                                                    # hands open beside the head (adhan)
        cv.line(7, 27 + b, 6, 18 + b, SHIRT[1], 3); cv.line(32, 27 + b, 33, 18 + b, SHIRT[0], 3)
        cv.part(4, 12 + b, 7, 17 + b, SKIN); cv.part(32, 12 + b, 35, 17 + b, SKIN)
        cv.rect(5, 12 + b, 5, 16 + b, SKIN[0]); cv.rect(34, 12 + b, 34, 16 + b, SKIN[2])
    if rpg:                                                       # launcher on the shoulder, pointing right
        OL, OLD, OLL = (92, 104, 60), (64, 74, 40), (128, 140, 84)
        cv.line(8, 27 + b, 13, 25 + b, SHIRT[1], 3); cv.line(31, 27 + b, 26, 25 + b, SHIRT[0], 3)
        cv.rect(1, 21 + b, 33, 23 + b, OL); cv.rect(1, 21 + b, 33, 21 + b, OLL); cv.rect(1, 23 + b, 33, 23 + b, OLD)
        cv.rect(0, 20 + b, 1, 24 + b, OLD)                                       # rear opening
        cv.rect(34, 20 + b, 36, 24 + b, OLD); cv.rect(37, 21 + b, 38, 23 + b, OLD); cv.dot(39, 22 + b, OLD)   # warhead
        cv.rect(18, 19 + b, 19, 20 + b, OLD)                                     # sight
        cv.part(12, 24 + b, 14, 26 + b, SKIN); cv.part(25, 24 + b, 27, 26 + b, SKIN)
    return cv.outline()


def drone(spin: int) -> Image.Image:
    """Small TB quadcopter (side view), propellers blur in two frames."""
    im = Image.new("RGBA", (26, 10), (0, 0, 0, 0)); px = im.load()

    def r(x0, y0, x1, y1, c):
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                px[xx, yy] = (*c, 255)
    r(9, 4, 16, 6, (52, 56, 64)); r(10, 3, 15, 3, (80, 86, 96)); px[12, 5] = (0, 255, 156, 255); px[13, 5] = (0, 255, 156, 255)
    r(3, 4, 22, 4, (40, 42, 48)); r(3, 2, 4, 4, (40, 42, 48)); r(21, 2, 22, 4, (40, 42, 48))
    for cx in (3, 22):
        if spin:
            r(cx - 3, 1, cx + 3, 1, (180, 190, 200))
        else:
            r(cx - 1, 1, cx + 1, 1, (180, 190, 200))
    r(12, 7, 13, 9, (40, 42, 48))                                               # hook for the rope
    return im


def rocket(flame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 5), (0, 0, 0, 0)); px = im.load()
    for x in range(5, 13):
        for y in range(1, 4):
            px[x, y] = (92, 104, 60, 255)
    for x, y in ((13, 1), (13, 2), (13, 3), (14, 2), (15, 2)):
        px[x, y] = (64, 74, 40, 255)
    for x in range(0, 5 - flame):
        px[x, 2] = (255, 200, 40, 255)
    px[4, 1] = px[4, 3] = (255, 120, 20, 255)
    return im


# ----------------------------------------------------------------------------------- side view (facing right)
def side(phase: float, bob: int) -> Image.Image:
    """phase 0..1 through one walk cycle (two steps)."""
    cv = Canvas(); b = bob
    s = math.sin(2 * math.pi * phase); c = math.cos(2 * math.pi * phase)
    fa = -s                                                       # far arm behind the body
    cv.line(19, 26 + b, 19 + round(5 * fa), 37 + b, SHIRT[2], 3)
    cv.rect(18 + round(5 * fa), 38 + b, 20 + round(5 * fa), 39 + b, SKIN[2])
    for sign in (1, -1):                                          # feet; the moving foot lifts
        fx = 19 + round(7 * s * sign)
        lift = 1 if (c * sign) > 0.2 else 0
        cv.rect(fx - 1, 46 + b - lift, fx + 1, 48 + b - lift, SKIN[1])
        cv.part(fx - 2, 49 + b - lift, fx + 3, 50 + b - lift, SANDAL)
    spread = round(4 * abs(s))                                    # ma'awaz opens with the stride
    maawaz_rows(cv, 36 + b, 47 + b, lambda y: (13 - round(spread * (y - 36 - b) / 11), 25 + round(spread * (y - 36 - b) / 11)),
                round(phase * 8))
    tassels(cv, [(25 + round(spread * (y - 36) / 11) + 1, y + b) for y in range(37, 48, 2)])   # front edge
    tassels(cv, [(x, 48 + b) for x in range(13 - spread, 26 + spread, 3)])
    cv.part(13, 24 + b, 24, 35 + b, SHIRT)                        # torso
    cv.part(12, 34 + b, 25, 35 + b, BELT)
    cv.rect(25, 35 + b, 26, 35 + b, TASSEL); cv.dot(26, 36 + b, TASSEL)
    # shawl over the shoulder: front and back panels with tassels
    cv.rect(13, 23 + b, 25, 25 + b, SHAWL[1])
    for x0, x1 in ((12, 15), (22, 25)):
        cv.part(x0, 24 + b, x1, 39 + b, SHAWL)
        cv.rect(x0 + 1, 24 + b, x0 + 1, 39 + b, SHAWL_STRIPE)
        cv.rect(x1 - 1, 24 + b, x1 - 1, 39 + b, SHAWL_THIN)
    tassels(cv, [(11, y + b) for y in range(25, 40, 2)] + [(26, y + b) for y in range(25, 40, 2)])
    tassels(cv, [(x, 40 + b) for x in (12, 14, 22, 24)])
    head_plain(cv, 14, 25, 11 + b, 21 + b)                            # head, no face
    cv.rect(17, 14 + b, 18, 17 + b, SKIN[2])                      # ear
    cv.part(17, 21 + b, 22, 23 + b, SKIN)                         # neck
    masr(cv, 12, 27, 3 + b, 12 + b)
    px_, py_ = 12, 9                                              # tail ribbon from the back of the masr
    for i in range(1, 13):
        x = 12 - round(i * (0.45 + 0.35 * abs(c)))
        y = 9 + i + round(0.8 * math.sin(phase * 6.3 + i * 0.6))
        cv.line(px_, py_ + b, x, y + b, EMB_RED if i in (10, 11) else MASR[1], 2)
        px_, py_ = x, y
    na = s                                                        # near arm, swinging
    hx = 19 + round(6 * na)
    cv.line(19, 26 + b, hx, 36 + b, SHIRT[1], 3); cv.dot(18, 26 + b, SHIRT[0])
    cv.part(hx - 1, 37 + b, hx + 1, 39 + b, SKIN)
    return cv.outline()


# ----------------------------------------------------------------------------------- preview scene
def scene() -> list[Image.Image]:
    sw, sh = 1100, H * UP + 60
    frames = []

    def put(sprite, x):
        bg = Image.new("RGB", (sw, sh), (8, 12, 14))
        for gx in range(0, sw, 24):                                # pixel floor
            bg.paste((14, 40, 30), (gx, sh - 48, gx + 18, sh - 42))
        big = sprite.resize((W * UP, H * UP), Image.NEAREST)
        bg.paste(big, (int(x), sh - 48 - H * UP + 6 * UP - 8), big)
        frames.append(bg)

    x = -60
    for i in range(32):                                            # walk right
        put(side((i % 8) / 8, 0 if i % 4 in (0, 1) else -1), x); x += 13
    for i in range(3):
        put(front(), x)
    for i in range(12):                                            # wave
        put(front(wave=(i // 2) % 2), x)
    put(front(), x); put(front(), x)
    for i in range(4):
        put(front(bob=(i % 2)), x)
    for i in range(32):                                            # walk back left
        put(ImageOps.mirror(side((i % 8) / 8, 0 if i % 4 in (0, 1) else -1)), x); x -= 13
    return frames


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    f = scene()
    f[0].save(OUT / "pixel2d.gif", save_all=True, append_images=f[1:], duration=90, loop=0)
    sheet = Image.new("RGB", (W * UP * 4, H * UP), (8, 12, 14))
    for i, sp in enumerate((front(), front(wave=1), side(0.0, 0), side(0.25, 0))):
        big = sp.resize((W * UP, H * UP), Image.NEAREST); sheet.paste(big, (i * W * UP, 0), big)
    sheet.save(OUT / "pixel2d.png")


if __name__ == "__main__":
    main()
