"""Animated examples for the README, rendered from the real code on a made-up demo desktop (no real screen).
Run from the repo folder:  QT_QPA_PLATFORM=offscreen python3 docs/make_gifs.py
"""
from __future__ import annotations

import random
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
OUT = HERE / "images"
W, H = 800, 600                       # the offscreen "screen"

import camp  # noqa: E402
import pixel2d as p  # noqa: E402


def font(size: int):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def fake_desktop() -> Image.Image:
    """A made-up desktop: wallpaper, a terminal, a chat window, icons and a dock."""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(10 + y // 30, 40 + y // 12, 44 + y // 14))
    for i, name in enumerate(("Projects", "Robots", "Notes", "Trash")):                 # desktop icons
        d.rounded_rectangle([20, 20 + i * 80, 70, 70 + i * 80], 8, fill=(60 + i * 40, 140, 200 - i * 30))
        d.text((45, 78 + i * 80), name, fill=(240, 240, 240), font=font(11), anchor="mm")
    d.rounded_rectangle([110, 40, 470, 330], 8, fill=(22, 24, 28)); d.rectangle([110, 40, 470, 64], fill=(44, 48, 56))
    d.text((120, 46), "terminal", fill=(200, 200, 200), font=font(12))
    for i, line in enumerate(("$ ros2 topic list", "/cmd_vel", "/odom", "/scan", "$ python3 train.py",
                              "epoch 12  loss 0.031", "epoch 13  loss 0.028", "$ _")):
        d.text((122, 76 + i * 22), line, fill=(0, 255, 156) if line.startswith("$") else (210, 210, 210), font=font(13))
    d.rounded_rectangle([500, 90, 770, 400], 8, fill=(236, 238, 242)); d.rectangle([500, 90, 770, 114], fill=(70, 110, 220))
    d.text((510, 96), "chat", fill=(255, 255, 255), font=font(12))
    for i, (x, txt) in enumerate(((515, "is the robot ready?"), (600, "yes, flying at 5"), (515, "send me the log"))):
        d.rounded_rectangle([x, 130 + i * 50, x + 150, 165 + i * 50], 10, fill=(255, 255, 255) if x == 515 else (200, 230, 255))
        d.text((x + 10, 140 + i * 50), txt, fill=(30, 30, 30), font=font(12))
    d.rounded_rectangle([240, H - 52, 560, H - 6], 12, fill=(30, 34, 40))                 # dock
    for i in range(6):
        d.rounded_rectangle([256 + i * 50, H - 44, 290 + i * 50, H - 12], 8, fill=[(220, 80, 60), (60, 160, 220),
                            (240, 190, 60), (90, 200, 120), (170, 100, 220), (230, 230, 230)][i])
    return im


def save_gif(frames: list[Image.Image], name: str, ms: int = 60, scale: float = 1.0) -> None:
    if scale != 1.0:
        frames = [f.resize((int(f.width * scale), int(f.height * scale)), Image.LANCZOS) for f in frames]
    frames = [f.convert("P", palette=Image.ADAPTIVE, colors=128) for f in frames]
    frames[0].save(OUT / name, save_all=True, append_images=frames[1:], duration=ms, loop=0, optimize=True)
    print(name, len(frames), "frames", (OUT / name).stat().st_size // 1024, "KB")


def qimage_to_pil(q) -> Image.Image:
    q = q.convertToFormat(q.Format_RGBA8888)
    return Image.frombuffer("RGBA", (q.width(), q.height()), bytes(q.constBits().asstring(q.byteCount())), "raw", "RGBA", 0, 1)


# ------------------------------------------------------------------------------------------ pure sprite GIFs
def walk_gif() -> None:
    bg = fake_desktop().crop((0, 380, W, 600)); frames = []
    for i in range(48):
        f = bg.copy(); s = p.side((i % 8) / 8, 0 if i % 4 in (0, 1) else -1)
        s = s.resize((s.width * 3, s.height * 3), Image.NEAREST)
        f.paste(s, (40 + i * 13, bg.height - s.height - 50), s); frames.append(f)
    save_gif(frames, "walk.gif", 80)


def camp_gif() -> None:
    base = Image.new("RGBA", (camp.CW, camp.CH), (34, 38, 46, 255)); base.alpha_composite(camp.landscape(camp.CW))
    frames = []
    for f in range(40):
        im = base.copy()
        im.alpha_composite(camp.fire(f % 4), (246, 107))
        cyc = (f // 3) % 12
        im.alpha_composite(camp.hassan_sitting(2 if cyc in (6, 7) else 1 if cyc in (5, 8) else 0), (178, 74))
        im.alpha_composite(camp.camel(f % 2, f % 13 == 0), (300, 80))
        im.alpha_composite(camp.falcon(1 if f % 15 == 0 else 0), (224, 87))
        d = ImageDraw.Draw(im); rng = random.Random(4)
        for _ in range(40):
            x, y = rng.randint(0, camp.CW - 1), rng.randint(2, 50)
            if (x + f) % 5:
                d.point((x, y), fill=(255, 250, 230, 255))
        frames.append(im.resize((camp.CW * 2, camp.CH * 2), Image.NEAREST).convert("RGB"))
    save_gif(frames, "camp.gif", 120)


# ------------------------------------------------------------------------------------------ live app GIFs
def app_gifs() -> None:
    from PyQt5.QtCore import QPoint
    from PyQt5.QtGui import QPixmap
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    import clan
    import companion as c
    import effects
    import feed

    c.Buddy.find_docks = lambda self: setattr(self, "docks", [])
    c.active_window = lambda: None
    desk = fake_desktop()

    def scene(b, extra=None) -> Image.Image:
        img = desk.copy().convert("RGBA")
        g = b.geometry()
        img.alpha_composite(qimage_to_pil(b.grab().toImage()), (max(0, g.x()), max(0, g.y())) if g.y() >= 0 else (g.x(), 0))
        if extra is not None:
            img.alpha_composite(extra)
        return img.convert("RGB")

    def run(b, seconds: float, every: int = 2, extra=lambda: None) -> list[Image.Image]:
        out, t0, n = [], time.time(), 0
        while time.time() - t0 < seconds:
            b.tick(); app.processEvents(); n += 1
            if n % every == 0:
                out.append(scene(b, extra()))
            time.sleep(0.04)
        return out

    b = c.Buddy(); b.feed.src = {}; b.feed.first = False
    b.x, b.y = 330.0, float(H - 56); b.set_state("idle", 100); b.place()

    b.pending = [feed.Line("Claude finished in my-robot.", feed.URGENT, "done")]          # royal delivery
    b.set_state("idle", 0)
    save_gif(run(b, 9.5), "delivery.gif", 80, 0.8)

    b.outfit = "home"; b.set_state("idle", 100); b.bubble = ""                           # hover
    b.enterEvent(None); b.say("أمرك يا مولاي\nGPU 41°C · 32% · 6.1/16 GB · CPU 9% · RAM 21/64 GB\nClaude: 1 working, 2 waiting\n"
                              "Next prayer: العصر 15:32 (in 0h 47m)", 30)
    save_gif(run(b, 2.5), "hover.gif", 80, 0.8)
    b.leaveEvent(None)

    b.outfit = "home"; b.set_state("idle", 100); b.bubble = ""                           # hit -> knocked -> getup
    frames = []
    for i in range(7):
        b.hit(); frames += run(b, 0.12, 1)
    frames += run(b, 5.0)
    save_gif(frames, "hit.gif", 80, 0.8)

    b.outfit = "home"; b.set_state("idle", 100); b.bubble = ""                           # throw -> drone
    b.x, b.y = 200.0, 330.0; b.vx, b.vy = 9.0, -14.0; b.apex = b.y; b.drone_plan = "drone"
    b.say(c.pick("lifted"), 1.5); b.set_state("fall", 999)
    save_gif(run(b, 6.0), "throw.gif", 70, 0.8)

    b.outfit = "home"; b.x, b.y = 160.0, float(H - 56); b.set_state("rpg_say", 99); b.bubble = ""   # RPG
    b.say("والله لارجع حقي!", 3); b.place()
    rocket = b.sp["fx"]["rocket"]
    fx = {"w": None}

    def boom():
        if fx["w"] is None:
            return None
        return qimage_to_pil(fx["w"].grab().toImage()).resize((W, H))
    frames = run(b, 1.2, 2)
    fx["w"] = effects.Effects(rocket, QPoint(250, H - 110), QPoint(600, 220))
    b.set_state("rpg_after", 3)
    frames += run(b, 4.5, 2, boom)
    save_gif(frames, "rpg.gif", 70, 0.8)

    pm = QPixmap(); pm.loadFromData(_png_bytes(desk))                                    # clan raid on the demo desktop
    clan.grab_desktop = lambda: (pm, b.screen().geometry())
    r = clan.Raid({k: v for k, v in b.sp.items() if k != "fx"}, lambda: None)
    frames, t0 = [], time.time()
    while time.time() - t0 < 7.5:
        app.processEvents(); time.sleep(0.03)
        if time.time() - t0 > 6:
            r.restore()
        try:
            frames.append(qimage_to_pil(r.grab().toImage()).convert("RGB"))
        except RuntimeError:                                       # the raid window closed itself: done
            break
    save_gif(frames[::4], "raid.gif", 120, 0.6)


def _png_bytes(im: Image.Image) -> bytes:
    import io
    buf = io.BytesIO(); im.save(buf, "PNG"); return buf.getvalue()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1:]
    if not only:
        walk_gif(); camp_gif()
    app_gifs()
