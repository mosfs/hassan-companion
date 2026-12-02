"""Build the 3D preview: walks in from the left, turns to you, waves and blinks, turns and walks off to the left."""
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
R = HERE / "render3d"


def frame(n: int) -> Image.Image:
    im = Image.open(R / f"frame_{n:04d}.png").convert("RGBA")
    return im


def main() -> None:
    first = frame(1)
    box = None
    for n in range(1, 85):                                      # one crop box that fits every frame
        b = frame(n).getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    box = (max(box[0] - 10, 0), max(box[1] - 10, 0), min(box[2] + 10, first.width), min(box[3] + 6, first.height))
    sprites = {n: frame(n).crop(box) for n in range(1, 85)}
    sw, (cw, ch) = 1100, sprites[1].size
    out = []

    def put(sp, x):
        bg = Image.new("RGBA", (sw, ch + 30), (8, 12, 14, 255))
        bg.alpha_composite(sp, (int(x), 10))
        out.append(bg.convert("RGB"))

    x, speed = -cw * 0.6, 11
    for i in range(48):                                         # walk in (two walk cycles)
        put(sprites[1 + i % 24], x); x += speed
    for n in range(25, 75):                                     # turn to you, wave, blink
        put(sprites[n], x)
    for n in range(75, 85):                                     # turn (mirrored, so it ends facing left)
        put(ImageOps.mirror(sprites[n]), x)
    for i in range(72):                                         # walk away to the left (mirrored)
        put(ImageOps.mirror(sprites[1 + i % 24]), x); x -= speed
    out[0].save(HERE / "preview" / "full3d.gif", save_all=True, append_images=out[1:], duration=55, loop=0)


if __name__ == "__main__":
    main()
