"""Preview of the TB desktop companion: 3D voxel (cube) characters drawn as chunky pixel art, Yemeni dress.

Makes three candidate characters, each animated (walk, then wave + blink), and one side-by-side GIF to choose from.
Run: /usr/bin/python3 voxel_preview.py   -> ~/tb-os/companion/preview/
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "preview"
S = 5                    # voxel size in the small render; upscaled x3 with hard pixels
UP = 3

SKIN = (176, 120, 82)
DARK = (38, 28, 24)
WHITE = (236, 234, 224)
GOLD = (222, 180, 64)
GREEN = (24, 120, 72)
HORN = (214, 186, 140)           # jambiya handle
SILVER = (170, 178, 186)
RED = (196, 34, 44)
NAVY = (36, 44, 72)
METAL = (92, 104, 118)
CYAN = (0, 210, 255)
NEON = (0, 255, 156)


def box(v: dict, x0, x1, y0, y1, z0, z1, col) -> None:
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                v[(x, y, z)] = col(x, y, z) if callable(col) else col


def checker(a, b):
    return lambda x, y, z: a if (x + y + z) % 2 else b


def stripes(*cols):
    return lambda x, y, z: cols[z % len(cols)]


# ---------------------------------------------------------------- shared body parts (front = y 0, depth goes back)
def feet(v, f: int, col=(110, 70, 40)) -> None:
    up = (0, 1, 1, 0, 0, 0, 0, 0)[f % 8] if f < 8 else 0
    dn = (0, 0, 0, 0, 0, 1, 1, 0)[f % 8] if f < 8 else 0
    box(v, 2, 3, -1, 2, up, up, col)
    box(v, 6, 7, -1, 2, dn, dn, col)


def jambiya(v, z: int = 6) -> None:
    """The Yemeni curved dagger at the centre of the belt: horn handle, curved sheath turning up at the tip."""
    for p in ((4, -1, z + 1), (5, -1, z + 1), (4, -1, z + 2), (5, -1, z + 2)):
        v[p] = HORN
    v[(4, -1, z + 3)] = GOLD; v[(5, -1, z + 3)] = GOLD
    for p in ((4, -1, z), (5, -1, z), (4, -1, z - 1), (5, -1, z - 2), (6, -1, z - 3), (7, -1, z - 3), (8, -1, z - 2)):
        v[p] = GREEN
    v[(8, -1, z - 1)] = SILVER; v[(5, -1, z - 1)] = GOLD


def arms(v, f: int, sleeve, hand=SKIN) -> None:
    walk = f < 8
    a = (0, 1, 1, 0, 0, -1, -1, 0)[f % 8] if walk else 0
    box(v, 0, 0, 0, 2, 6 + max(a, 0), 11, sleeve); box(v, 0, 0, 0, 2, 5 + max(a, 0), 5 + max(a, 0), hand)
    if walk or f >= 14:
        b = -a
        box(v, 9, 9, 0, 2, 6 + max(b, 0), 11, sleeve); box(v, 9, 9, 0, 2, 5 + max(b, 0), 5 + max(b, 0), hand)
    else:                                                       # waving: arm up, hand moving side to side
        w = (f // 2) % 2
        box(v, 9, 9, 0, 2, 10, 11, sleeve); box(v, 10, 10, 0, 2, 11, 14, sleeve)
        box(v, 10 + w, 10 + w, 0, 2, 15, 16, hand)


def face(v, f: int, skin=SKIN, beard=True) -> None:
    box(v, 3, 6, 1, 4, 11, 11, skin)                            # neck
    box(v, 1, 8, 0, 5, 12, 19, skin)
    blink = f in (11, 12)
    for x in (2, 3, 6, 7):
        v[(x, 0, 16)] = skin if blink else (WHITE if x in (2, 7) else DARK)
        v[(x, 0, 17)] = skin if blink else (WHITE if x in (2, 7) else DARK)
    for x in (2, 3, 6, 7):
        v[(x, 0, 18)] = DARK                                    # eyebrows
    v[(4, -1, 15)] = shade(skin, 0.9); v[(5, -1, 15)] = shade(skin, 0.9)   # nose
    if beard:
        box(v, 3, 6, 0, 0, 14, 14, DARK)                        # moustache
        box(v, 1, 8, 0, 0, 12, 13, DARK)                        # beard
        v[(4, 0, 13)] = (150, 70, 60); v[(5, 0, 13)] = (150, 70, 60)   # mouth
        box(v, 1, 1, 0, 3, 12, 16, DARK); box(v, 8, 8, 0, 3, 12, 16, DARK)   # sideburns
        box(v, 2, 7, -1, -1, 12, 12, DARK)                     # beard tip


def imama(v, a=RED, b=WHITE) -> None:
    """Yemeni headwrap: wound band round the head, rounded top, tail hanging at the back."""
    band = lambda x, y, z: a if (x + z) % 3 == 0 else b
    box(v, 0, 9, -1, 6, 19, 20, band)
    box(v, 1, 8, 0, 5, 21, 21, band)
    box(v, 2, 7, 1, 4, 22, 22, band)
    box(v, 6, 7, 6, 6, 13, 18, band)                           # tail at the back


def body(v, f, thobe, jacket, belt, sleeve=None, hand=SKIN, shoe=(110, 70, 40)) -> None:
    feet(v, f, shoe)
    box(v, 1, 8, 0, 3, 1, 10, thobe)
    box(v, 0, 9, 0, 3, 1, 2, thobe)                             # hem flares a little
    if jacket:
        box(v, 1, 8, 0, 3, 6, 10, jacket); box(v, 3, 6, 0, 0, 7, 10, thobe)   # jacket, open front
    box(v, 1, 8, 0, 3, 6, 6, belt)
    jambiya(v, 6)
    arms(v, f, sleeve or jacket or thobe, hand)


# ---------------------------------------------------------------- the three candidates
def sanaani(f: int) -> dict:
    """A: Sana'a style. White thobe, dark jacket, green-gold belt with jambiya, red-white imama, beard."""
    v: dict = {}
    body(v, f, WHITE, NAVY, checker(GREEN, GOLD))
    face(v, f); imama(v)
    return v


def tihami(f: int) -> dict:
    """B: Coast / village style. Striped ma'awaz wrap, light shirt, red vest, white-gold kufi, shoulder scarf."""
    v: dict = {}
    feet(v, f, (60, 40, 30))
    box(v, 1, 8, 0, 3, 1, 5, stripes((30, 60, 140), (20, 20, 30), (230, 230, 230)))    # ma'awaz
    box(v, 0, 9, 0, 3, 1, 1, (30, 60, 140))
    box(v, 1, 8, 0, 3, 6, 10, (150, 190, 220))                  # shirt
    box(v, 1, 2, 0, 3, 7, 10, (130, 36, 40)); box(v, 7, 8, 0, 3, 7, 10, (130, 36, 40))   # vest
    box(v, 1, 8, 0, 3, 6, 6, checker((130, 36, 40), GOLD))
    jambiya(v, 6)
    arms(v, f, (150, 190, 220))
    face(v, f, beard=False)
    box(v, 3, 6, 0, 0, 14, 14, DARK); v[(4, 0, 13)] = (150, 70, 60); v[(5, 0, 13)] = (150, 70, 60)
    box(v, 1, 8, 0, 5, 19, 20, checker(WHITE, (236, 214, 150))); box(v, 1, 8, 0, 0, 19, 19, GOLD)   # kufi
    box(v, 1, 3, 0, 3, 11, 11, checker(RED, WHITE)); box(v, 1, 1, -1, -1, 6, 11, checker(RED, WHITE))  # scarf
    return v


def robot(f: int) -> dict:
    """C: TB-01 the robot in Yemeni dress: metal head, cyan visor eyes, imama, jacket with neon trim, jambiya."""
    v: dict = {}
    body(v, f, WHITE, (28, 32, 36), checker(GREEN, GOLD), hand=METAL, shoe=METAL)
    box(v, 1, 1, -1, -1, 7, 10, NEON); box(v, 8, 8, -1, -1, 7, 10, NEON)     # neon trim
    v[(4, -1, 9)] = CYAN; v[(5, -1, 9)] = CYAN                  # chest light
    box(v, 3, 6, 1, 4, 11, 11, METAL)
    box(v, 1, 8, 0, 5, 12, 19, METAL)
    box(v, 1, 8, -1, -1, 15, 17, (10, 14, 18))                  # visor
    if f not in (11, 12):
        for x in (2, 3, 6, 7):
            v[(x, -2, 16)] = CYAN
    box(v, 3, 6, -1, -1, 13, 13, (60, 70, 80))                  # mouth grille
    imama(v)
    v[(4, 3, 23)] = NEON; v[(4, 3, 24)] = NEON                  # antenna through the imama
    return v


# ---------------------------------------------------------------- renderer: 3/4 front view of cubes, 3 shades, outline
def proj(x, y, z, ox, oy):
    return ox + x * S + (y * S) // 2, oy - z * S - (y * S) // 2


def shade(c, k):
    return tuple(max(0, min(255, int(ch * k))) for ch in c)


def render(v: dict, size=(84, 150), bob: int = 0) -> Image.Image:
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 14, size[1] - 14 - bob
    d.ellipse([ox - 4, size[1] - 20, ox + 12 * S, size[1] - 8], fill=(0, 0, 0, 110))   # ground shadow
    P = lambda a, b, c: proj(a, b, c, ox, oy)
    for (x, y, z) in sorted(v, key=lambda p: (-p[1], p[2], p[0])):
        c = v[(x, y, z)]
        if (x, y, z + 1) not in v:
            d.polygon([P(x, y, z + 1), P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x, y + 1, z + 1)], fill=shade(c, 1.18))
        if (x + 1, y, z) not in v:
            d.polygon([P(x + 1, y, z), P(x + 1, y + 1, z), P(x + 1, y + 1, z + 1), P(x + 1, y, z + 1)], fill=shade(c, 0.7))
        if (x, y - 1, z) not in v:
            d.polygon([P(x, y, z), P(x + 1, y, z), P(x + 1, y, z + 1), P(x, y, z + 1)], fill=c)
    a = im.getchannel("A").point(lambda p: 255 if p > 200 else 0)
    ring = a.filter(ImageFilter.MaxFilter(3))
    outline = Image.new("RGBA", size, (14, 16, 20, 255)); outline.putalpha(ring)
    out = Image.alpha_composite(outline, im)
    return out.resize((size[0] * UP, size[1] * UP), Image.NEAREST)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    chars = (("A  Sana'ani", sanaani), ("B  Tihami", tihami), ("C  TB-01 robot", robot))
    sheet_frames = []
    for f in range(16):
        tiles = [render(fn(f), bob=(1 if f < 8 and f % 4 in (1, 2) else 0)) for _, fn in chars]
        w, h = tiles[0].size
        frame = Image.new("RGB", (w * 3, h + 40), (6, 10, 12)); dr = ImageDraw.Draw(frame)
        for i, (t, (name, _)) in enumerate(zip(tiles, chars)):
            frame.paste(t, (i * w, 0), t)
            dr.text((i * w + w // 2 - 40, h + 8), name, fill=NEON)
        sheet_frames.append(frame)
    sheet_frames[0].save(OUT / "companions.gif", save_all=True, append_images=sheet_frames[1:], duration=130, loop=0)
    sheet_frames[10].save(OUT / "companions.png")


if __name__ == "__main__":
    main()
