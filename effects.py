"""Full-desktop effects for the companion: the RPG rocket, the explosion and the 'cracked screen'.

A see-through window over every screen that never takes clicks (your windows keep working underneath) and closes
itself after a few seconds. Nothing on the PC is touched; the crack is only a picture.
"""
from __future__ import annotations

import math
import random
import time

from PyQt5.QtCore import QPointF, QRect, Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtWidgets import QApplication, QWidget

ROCKET_S, BOOM_S, CRACK_S, FADE_S = 0.55, 0.7, 5.5, 1.5


def desktop() -> QRect:
    r = QRect()
    for s in QApplication.screens():
        r = r.united(s.geometry())
    return r


def crack_lines(cx: float, cy: float, rng: random.Random) -> list[list[tuple[float, float]]]:
    """Radial cracks with jitter, plus broken rings joining them, like a hit phone screen."""
    lines, rays = [], []
    n = rng.randint(11, 15)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        length = rng.uniform(220, 620)
        pts, r = [(cx, cy)], 0.0
        while r < length:
            r += rng.uniform(25, 60)
            a += rng.uniform(-0.18, 0.18)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        lines.append(pts); rays.append(pts)
        if rng.random() < 0.6:                                     # side branch
            i = rng.randint(2, max(2, len(pts) - 2))
            bx, by = pts[min(i, len(pts) - 1)]
            ba = a + rng.choice((-1, 1)) * rng.uniform(0.5, 1.1)
            bl = rng.uniform(60, 180)
            lines.append([(bx, by), (bx + bl * math.cos(ba), by + bl * math.sin(ba))])
    for ring in (45, 100, 175):                                    # rings between neighbouring rays
        for k in range(n):
            if rng.random() < 0.7:
                p1 = _at(rays[k], ring); p2 = _at(rays[(k + 1) % n], ring * rng.uniform(0.85, 1.15))
                if p1 and p2:
                    lines.append([p1, p2])
    return lines


def _at(ray, r):
    x0, y0 = ray[0]
    for x, y in ray[1:]:
        if math.hypot(x - x0, y - y0) >= r:
            return (x, y)
    return None


class Effects(QWidget):
    def __init__(self, rocket_frames: list[QPixmap], start, target) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.X11BypassWindowManagerHint
                         | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_DeleteOnClose)
        g = desktop(); self.setGeometry(g); self.origin = g.topLeft()
        self.rocket = rocket_frames
        self.start, self.target = start, target
        self.t0 = time.time()
        rng = random.Random()
        tx, ty = target.x() - g.left(), target.y() - g.top()
        self.cracks = crack_lines(tx, ty, rng)
        self.shards = [self._shard(tx, ty, rng) for _ in range(9)]
        self.timer = QTimer(self); self.timer.timeout.connect(self.update); self.timer.start(30)
        self.show(); self.raise_()

    @staticmethod
    def _shard(cx, cy, rng):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(20, 160)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        return [QPointF(x + rng.uniform(-25, 25), y + rng.uniform(-25, 25)) for _ in range(3)]

    def paintEvent(self, _e) -> None:
        t = time.time() - self.t0
        if t > ROCKET_S + BOOM_S + CRACK_S:
            self.timer.stop(); self.close(); return
        p = QPainter(self)
        sx, sy = self.start.x() - self.origin.x(), self.start.y() - self.origin.y()
        tx, ty = self.target.x() - self.origin.x(), self.target.y() - self.origin.y()
        if t < ROCKET_S:                                           # rocket flying, with a smoke trail
            k = t / ROCKET_S
            x, y = sx + (tx - sx) * k, sy + (ty - sy) * k - 120 * math.sin(math.pi * k)
            for j in range(12):
                kj = max(0.0, k - j * 0.03)
                px_, py_ = sx + (tx - sx) * kj, sy + (ty - sy) * kj - 120 * math.sin(math.pi * kj)
                c = 170 - j * 12
                p.fillRect(int(px_) - 4, int(py_) - 4, 8 - j // 3, 8 - j // 3, QColor(c, c, c, 160 - j * 12))
            ang = math.degrees(math.atan2((ty - sy) - 120 * math.pi * math.cos(math.pi * k), tx - sx))
            pm = self.rocket[int(t * 20) % len(self.rocket)]
            p.save(); p.translate(x, y); p.rotate(ang); p.drawPixmap(-pm.width() // 2, -pm.height() // 2, pm); p.restore()
            return
        tb = t - ROCKET_S
        if tb < BOOM_S:                                            # pixel explosion
            if tb < 0.08:
                p.fillRect(self.rect(), QColor(255, 255, 255, 90))
            r = 30 + 170 * (tb / BOOM_S)
            rng = random.Random(int(tb * 30))
            for _ in range(140):
                a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0, r)
                col = QColor(255, rng.randint(120, 230), rng.randint(0, 60), int(255 * (1 - tb / BOOM_S)))
                s = rng.randint(6, 16)
                p.fillRect(int(tx + d * math.cos(a)) - s // 2, int(ty + d * math.sin(a)) - s // 2, s, s, col)
        tc = t - ROCKET_S - 0.12
        if tc > 0:                                                 # cracked glass, fading out at the end
            left = ROCKET_S + BOOM_S + CRACK_S - t
            a = 1.0 if left > FADE_S else max(0.0, left / FADE_S)
            p.setRenderHint(QPainter.Antialiasing)
            for sh in self.shards:
                p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, int(28 * a))); p.drawPolygon(QPolygonF(sh))
            p.setBrush(QColor(10, 10, 10, int(200 * a))); p.drawEllipse(QPointF(tx, ty), 16, 13)
            for pen in (QPen(QColor(0, 0, 0, int(120 * a)), 3), QPen(QColor(235, 240, 245, int(220 * a)), 1.4)):
                p.setPen(pen)
                for line in self.cracks:
                    p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in line]))
        p.end()
