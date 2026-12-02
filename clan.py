"""الفزعة: Hassan's clan raids the desktop (the last stage of hitting him too much). ALL FAKE.

A picture of your screens is taken, and the raid happens on that picture: the clan jumps in from the top, leaps from
spot to spot like it is a real place, and kicks pieces of the picture (icons, chats, windows, the dock) flying; the
pieces fall and pile up at the bottom. After ~18 s (or as soon as you click anywhere) every piece flies back home and
the clan leaves. Nothing real is moved, closed or deleted; it is only a picture shown over the screens.
"""
from __future__ import annotations

import math
import random
import time

from PyQt5.QtCore import QPoint, QRect, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QPixmap
from PyQt5.QtWidgets import QApplication, QWidget

TILE = 80
FRAME_MS = 33
RAID_S = 18.0
RESTORE_S = 1.4
GRAV = 1.2
WAR_CRY = "نحنا اصل العرب وللاااااك"          # all together, once, when the first of them lands
SHOUTS = ["الفزعة!", "هجووووم!", "لعيون حسان!", "وين الملك؟", "خذ هذا!", "ههههههه", "يا قبيلة حيّا!", "ما تعدي لك!"]


def grab_desktop() -> tuple[QPixmap, QRect]:
    """One picture of all screens side by side."""
    g = QRect()
    for s in QApplication.screens():
        g = g.united(s.geometry())
    pm = QPixmap(g.size()); pm.fill(Qt.black)
    p = QPainter(pm)
    for s in QApplication.screens():
        p.drawPixmap(s.geometry().topLeft() - g.topLeft(), s.grabWindow(0))
    p.end()
    return pm, g


class Tile:
    __slots__ = ("home", "pm", "x", "y", "vx", "vy", "rot", "vr", "loose", "rest")

    def __init__(self, home: QRect, pm: QPixmap) -> None:
        self.home, self.pm = home, pm
        self.x, self.y = float(home.x()), float(home.y())
        self.vx = self.vy = self.rot = self.vr = 0.0
        self.loose = self.rest = False


class Member:
    def __init__(self, sprites: dict, x: float, h: int) -> None:
        self.sp = sprites
        self.x, self.y = x, -random.uniform(50, 400)                 # drop in from above the screen
        self.vx, self.vy = random.uniform(-3, 3), 0.0
        self.state, self.until = "air", 0.0
        self.jump_from = self.jump_to = None
        self.jump_t0 = self.jump_s = 0.0
        self.facing = "walk_r"
        self.h = h
        self.shout, self.shout_until = "", 0.0


class Raid(QWidget):
    def __init__(self, outfits: dict, on_done=lambda: None) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.X11BypassWindowManagerHint)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.shot, g = grab_desktop()
        self.setGeometry(g)
        self.on_done = on_done
        self.base = QPixmap(self.shot)                              # the picture with holes where pieces came off
        self.tiles = [Tile(QRect(x, y, TILE, TILE), self.shot.copy(x, y, TILE, TILE))
                      for y in range(0, g.height(), TILE) for x in range(0, g.width(), TILE)]
        self.grid = {(t.home.x() // TILE, t.home.y() // TILE): t for t in self.tiles}
        self.W, self.H = g.width(), g.height()
        names = list(outfits)
        h = outfits[names[0]]["idle"][0].height()
        self.members = [Member(outfits[names[i % len(names)]], random.uniform(100, self.W - 100), h) for i in range(7)]
        self.t0 = time.time(); self.restore_at = 0.0; self.f = 0
        self.chanted = False
        self.font_ = QFont("IBM Plex Sans", 10, QFont.Bold)
        self.timer = QTimer(self); self.timer.timeout.connect(self.step); self.timer.start(FRAME_MS)
        self.show(); self.raise_()

    # ------------------------------------------------------------------------------------------ pieces
    def knock(self, x: float, y: float, power: float) -> None:
        """Kick the pieces around a point loose."""
        cx, cy = int(x // TILE), int(y // TILE)
        for dx in (-1, 0, 1):
            for dy in (-1, 0):
                t = self.grid.get((cx + dx, cy + dy))
                if t and not t.loose and random.random() < 0.8:
                    self.loosen(t, random.uniform(-power, power) + dx * power * 0.6, -random.uniform(power * 0.6, power * 1.4))

    def loosen(self, t: Tile, vx: float, vy: float) -> None:
        t.loose, t.vx, t.vy, t.vr = True, vx, vy, random.uniform(-14, 14)
        p = QPainter(self.base)                                       # scorched hole where it was
        p.fillRect(t.home, QColor(14, 10, 10))
        p.fillRect(t.home.adjusted(6, 6, -6, -6), QColor(28, 18, 14))
        p.setPen(QPen(QColor(255, 120, 40, 90), 2)); p.drawRect(t.home.adjusted(1, 1, -1, -1))
        p.end()

    # ------------------------------------------------------------------------------------------ the loop
    def mousePressEvent(self, _e) -> None:
        self.restore()

    def restore(self) -> None:
        if not self.restore_at:
            self.restore_at = time.time()

    def step(self) -> None:
        self.f += 1
        now = time.time()
        if not self.restore_at and now - self.t0 > RAID_S:
            self.restore()
        if self.restore_at:
            k = (now - self.restore_at) / RESTORE_S
            if k >= 1:
                self.timer.stop(); self.close(); self.deleteLater(); self.on_done(); return
            for m in self.members:                                    # the clan jumps out the top
                m.y -= 30; m.state = "air"
        else:
            for t in self.tiles:
                if t.loose and not t.rest:
                    t.vy += GRAV; t.x += t.vx; t.y += t.vy; t.rot += t.vr; t.vx *= 0.99
                    if t.x < 0 or t.x > self.W - TILE:
                        t.vx = -t.vx * 0.6; t.x = min(max(t.x, 0), self.W - TILE)
                    if t.y > self.H - TILE:
                        t.y = self.H - TILE - random.uniform(0, 60); t.vy = -t.vy * 0.3; t.vx *= 0.6; t.vr *= 0.5
                        if abs(t.vy) < 2:
                            t.rest = True
            for m in self.members:
                self.move_member(m, now)
        self.update()

    def move_member(self, m: Member, now: float) -> None:
        if m.state == "air":                                          # falling in, or knocked off
            m.vy += GRAV; m.x += m.vx; m.y += m.vy
            if m.y >= self.H - 4:
                m.y, m.vy = self.H - 4.0, 0.0
                self.knock(m.x, m.y - 10, 14); self.land(m, now)
        elif m.state == "jump":
            k = (now - m.jump_t0) / m.jump_s
            (x0, y0), (x1, y1) = m.jump_from, m.jump_to
            if k >= 1:
                m.x, m.y = x1, y1
                self.knock(m.x, m.y + 4, 16); self.land(m, now)
            else:
                m.x = x0 + (x1 - x0) * k
                m.y = y0 + (y1 - y0) * k - math.sin(math.pi * k) * (180 + abs(x1 - x0) * 0.25)
        elif m.state == "stand":
            under = self.grid.get((int(m.x // TILE), int((m.y + 4) // TILE)))
            if m.y < self.H - 10 and (under is None or under.loose):  # the piece he stood on is gone: he falls
                m.state, m.vx, m.vy = "air", 0.0, 0.0
            elif now > m.until:
                self.jump(m, now)
            elif self.f % 8 == 0 and random.random() < 0.5:
                self.knock(m.x + random.choice((-60, 60)), m.y, 12)  # kicking things around while standing

    def land(self, m: Member, now: float) -> None:
        m.state, m.until = "stand", now + random.uniform(0.5, 1.4)
        if not self.chanted:
            self.chanted = True
            for o in self.members:
                o.shout, o.shout_until = WAR_CRY, now + 3.5
            m.until = now + 2.5                                         # stand still for the war cry
        elif now > m.shout_until and random.random() < 0.35:
            m.shout, m.shout_until = random.choice(SHOUTS), now + 1.6

    def jump(self, m: Member, now: float) -> None:
        """Leap to the top of a piece that is still in place, anywhere on the screens."""
        still = [t for t in self.tiles if not t.loose]
        if not still:
            m.state = "air"; return
        t = random.choice(still)
        m.jump_from, m.jump_to = (m.x, m.y), (t.home.x() + TILE / 2, float(t.home.y()))
        m.jump_t0, m.jump_s = now, random.uniform(0.6, 1.1)
        m.facing = "walk_r" if m.jump_to[0] > m.x else "walk_l"
        m.state = "jump"

    # ------------------------------------------------------------------------------------------ drawing
    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        now = time.time()
        if self.restore_at:                                           # everything flies back home
            k = min(1.0, (now - self.restore_at) / RESTORE_S); e = k * k * (3 - 2 * k)
            p.drawPixmap(0, 0, self.base)
            for t in self.tiles:
                if t.loose:
                    x = t.x + (t.home.x() - t.x) * e; y = t.y + (t.home.y() - t.y) * e
                    self.draw_tile(p, t, x, y, t.rot * (1 - e))
        else:
            p.drawPixmap(0, 0, self.base)
            for t in self.tiles:
                if t.loose:
                    self.draw_tile(p, t, t.x, t.y, t.rot)
        p.setFont(self.font_); fm = QFontMetrics(self.font_)
        for m in self.members:
            S = m.sp
            if m.state in ("air", "jump"):
                pm = S["shield"][0]
            elif m.state == "stand":
                pm = S["wave"][(self.f // 4) % 2]
            else:
                pm = S[m.facing][(self.f // 2) % 8]
            p.drawPixmap(int(m.x - pm.width() / 2), int(m.y - pm.height()), pm)
            if now < m.shout_until:
                r = fm.boundingRect(m.shout).adjusted(-8, -4, 8, 4)
                r.moveCenter(QPoint(int(m.x), int(m.y - pm.height() - 16)))
                p.setPen(QPen(QColor(232, 190, 80), 1.4)); p.setBrush(QColor(8, 12, 14, 235)); p.drawRoundedRect(r, 6, 6)
                p.setPen(QColor(250, 236, 200)); p.drawText(r, Qt.AlignCenter, m.shout)
        if not self.restore_at:
            p.setPen(QColor(255, 255, 255, 150)); p.setFont(QFont("IBM Plex Sans", 10))
            p.drawText(QRect(0, 8, self.W, 20), Qt.AlignCenter, "Just a picture: nothing is really touched. Click anywhere to put it all back.")
        p.end()

    @staticmethod
    def draw_tile(p: QPainter, t: Tile, x: float, y: float, rot: float) -> None:
        p.save(); p.translate(x + TILE / 2, y + TILE / 2); p.rotate(rot)
        p.drawPixmap(QRectF(-TILE / 2, -TILE / 2, TILE, TILE), t.pm, QRectF(0, 0, TILE, TILE))
        p.setPen(QPen(QColor(0, 0, 0, 160), 2)); p.drawRect(QRectF(-TILE / 2, -TILE / 2, TILE, TILE))
        p.restore()
