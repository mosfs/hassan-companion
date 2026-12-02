"""Make the pictures for the README and user guide from the real drawing code.
Run from the companion folder:  QT_QPA_PLATFORM=offscreen /usr/bin/python3 docs/make_images.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
OUT = HERE / "images"
BG = (14, 18, 22, 255)
FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
LATIN = str(Path.home() / ".local/share/fonts/IBMPlex/IBMPlexMono-Regular.ttf")

import camp  # noqa: E402
import pixel2d as p  # noqa: E402


def big(im: Image.Image, k: int = 4) -> Image.Image:
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(items: list[tuple[str, Image.Image]], k: int = 4) -> Image.Image:
    w, h = 40 * k, 54 * k
    out = Image.new("RGBA", (len(items) * (w + 20) + 20, h + 60), BG); d = ImageDraw.Draw(out)
    try:
        f = ImageFont.truetype(LATIN, 15)
    except OSError:
        f = ImageFont.load_default()
    for i, (label, im) in enumerate(items):
        b = big(im, k)
        out.alpha_composite(b, (20 + i * (w + 20) + (w - b.width) // 2, 10 + h - b.height))
        d.text((20 + i * (w + 20) + w // 2, h + 32), label, font=f, fill=(0, 255, 156), anchor="mm")
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    outfits = []
    for name, label in (("home", "everyday"), ("herald", "herald (bisht)"), ("commander", "commander")):
        with p.dressed(name):
            outfits.append((label, p.front(hand=0, scroll=name != "home")))
    sheet(outfits).save(OUT / "outfits.png")
    poses = [("walk", p.side(0.25, 0)), ("wave", p.front(wave=1)), ("hover", p.front(hand=1)),
             ("tea", p.front(tea=True)), ("misbaha", p.front(misbaha=2)), ("hit", p.front(shield=True)),
             ("RPG", p.front(rpg=True))]
    with p.dressed("herald"):
        poses.append(("adhan", p.front(takbir=True)))
    sheet(poses, 3).save(OUT / "poses.png")

    cw = camp.CW
    scene = Image.new("RGBA", (cw, camp.CH), (40, 44, 52, 255)); scene.alpha_composite(camp.landscape(cw))
    for im, xy in ((camp.fire(1), (246, 107)), (camp.hassan_sitting(2), (178, 74)), (camp.camel(0, False), (300, 80)),
                   (camp.falcon(0), (224, 87))):
        scene.alpha_composite(im, xy)
    big(scene, 3).save(OUT / "camp.png")

    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)  # noqa: F841
    import companion as c
    c.Buddy.find_docks = lambda self: setattr(self, "docks", [])
    b = c.Buddy()
    shots = {
        "hover.png": lambda: (b.set_state("greet", 30), b.say("أمرك يا مولاي\nGPU 33°C · 16% · 14.4/16 GB · CPU 7% · RAM 53/125 GB\n"
                                                             "Claude: 2 working, 3 waiting\nTraining: nothing running\n"
                                                             "Robots: Jetson (USB) (d61)\nNext prayer: العصر 16:26 (in 1h 10m)", 30)),
        "delivery.png": lambda: (setattr(b, "outfit", "herald"), b.set_state("give", 10),
                                 b.say("Claude finished in my-robot.", 10, royal=True)),
        "dhikr.png": lambda: (b.set_state("dhikr", 12), b.say("سبحان الله وبحمده، سبحان الله العظيم", 12, royal="dhikr")),
        "adhkar.png": lambda: (b.start_adhkar("morning"),),
        "adhan.png": lambda: (setattr(b, "outfit", "herald"), b.set_state("adhan", 40),
                              b.say("حان الآن موعد أذان العصر\nالله أكبر، الله أكبر\n(اضغط عليّ لإغلاق التذكير)", 40, royal=True)),
    }
    for name, setup in shots.items():
        b.outfit = "home"; setup(); b.update()
        img = b.grab().toImage(); path = str(OUT / name); img.save(path)
        im = Image.open(path).convert("RGBA"); bg = Image.new("RGBA", im.size, BG); bg.alpha_composite(im); bg.save(path)
    print("pictures in", OUT)


if __name__ == "__main__":
    main()
