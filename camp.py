"""خيمة حسان: the away scene. When you leave the PC, the screens dim a little and Hassan rests in the Yemeni mountains:
terraced coffee mountains at dusk, a tower house on a far peak, his black goat-hair tent with a sadu band, a fire with a
dallah, his camel chewing, his hooded falcon that sometimes flies a loop, stars and shooting stars.

Light on the PC: the landscape is drawn once into one picture; only a few small sprites change, 8 times a second,
and only the bottom panel is repainted. Clicks always pass through to your windows.
"""
from __future__ import annotations

import math
import random
import time

from PIL import Image, ImageDraw
from PyQt5.QtCore import QPoint, QRect, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPen, QPixmap, QRadialGradient, QTransform
from PyQt5.QtWidgets import QApplication, QWidget

import pixel2d as px2

PX = 4                     # one scene pixel = 4 screen pixels on a 1920-wide screen (less on smaller screens)
CW = 480                   # scene width in scene pixels
CH = 135                   # scene height in scene pixels (540 screen pixels)
FPS_MS = 125
DIM = 115                  # how dark the rest of the screen gets (0-255)
FADE_S = 1.2

LINES = ["قهوة يا مولاي؟ الدلة حامية.", "الجبل هادي.. والسيرفرات كمان.", "الصقر شاف كل التحديثات من فوق.",
         "الجمل يسأل: متى يرجع الملك؟", "حارس الكمبيوتر حاضر وأنت غايب يا مولاي.", "هذي القهوة الخامسة.. لا تقول لأحد.",
         "يا مولاي، الهوا هنا أحلى من المكيف.", "الجمل أكل نص الحصيرة.. سامحه.", "حسان ما ينام.. بس يريّح عيونه."]


DHIKR = ["سبحان الله وبحمده، سبحان الله العظيم", "الحمد لله على نعمه", "أستغفر الله وأتوب إليه",
         "لا إله إلا الله", "اللهم صلِّ وسلم على نبينا محمد", "سبحان ربي العظيم وبحمده"]


def to_pixmap(im: Image.Image, scale: int = PX) -> QPixmap:
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST).convert("RGBA")
    q = QImage(im.tobytes("raw", "RGBA"), im.width, im.height, QImage.Format_RGBA8888)
    return QPixmap.fromImage(q.copy())


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


# ------------------------------------------------------------------------------------------ the still landscape
def far_h(x: int) -> float:
    return 64 + 8 * math.sin(x * 0.03) + 5 * math.sin(x * 0.071 + 1) + 3 * math.sin(x * 0.17)


def mid_h(x: int) -> float:
    return 92 + 9 * math.sin(x * 0.022 + 2) + 6 * math.sin(x * 0.05) + 2 * math.sin(x * 0.2)


def landscape(cw: int) -> Image.Image:
    im = Image.new("RGBA", (cw, CH), (0, 0, 0, 0)); p = im.load(); d = ImageDraw.Draw(im)
    for y in range(0, 100):                                     # dusk sky, clear at the top so the screen shows through
        t = y / 100
        col = lerp((18, 16, 44), (232, 122, 70), max(0.0, (t - 0.45) / 0.55)) if t > 0.45 else (18, 16, 44)
        a = min(240, int(255 * min(1.0, t * 1.5)))
        for x in range(cw):
            p[x, y] = (*col, a)
    mx, my = 60, 20                                             # crescent moon
    for y in range(my - 6, my + 7):
        for x in range(mx - 6, mx + 7):
            if (x - mx) ** 2 + (y - my) ** 2 <= 36 and (x - mx - 3) ** 2 + (y - my + 1) ** 2 > 30:
                p[x, y] = (244, 234, 200, 255)
    for x in range(cw):                                         # far mountains
        for y in range(int(far_h(x)), CH):
            p[x, y] = (72, 60, 102, 255) if y > far_h(x) + 1 else (98, 84, 132, 255)
    tx = min(range(cw * 2 // 3, cw - 10), key=far_h)            # Yemeni tower house on a far peak
    ty = int(far_h(tx))
    d.rectangle([tx - 4, ty - 14, tx + 3, ty], fill=(132, 88, 64, 255)); d.rectangle([tx - 4, ty - 15, tx + 3, ty - 15], fill=(236, 230, 214, 255))
    for wy in range(ty - 12, ty - 1, 4):
        for wx in (tx - 3, tx + 1):
            p[wx, wy] = (250, 220, 120, 255); p[wx, wy - 1] = (236, 230, 214, 255)
    for x in range(cw):                                         # near terraced coffee mountains
        top = int(mid_h(x))
        for y in range(top, CH):
            k = y - top
            col = (118, 82, 62) if k > 1 else (148, 106, 78)
            if k > 2 and k % 4 == 0:
                col = (92, 62, 46)                              # terrace walls
            elif k > 2 and k % 4 == 1 and (x * 7 + y * 13) % 11 == 0:
                col = (64, 118, 64)                             # coffee bushes on the terraces
            p[x, y] = (*col, 255)
    for y in range(106, CH):                                    # sandy ground in front
        for x in range(cw):
            n = (x * 31 + y * 17) % 29
            p[x, y] = (*((142, 102, 64) if n == 0 else (170, 128, 82) if y > 107 else (150, 110, 70)), 255)
    tent(d, p, 90)
    rug(p, 160, 118)
    for x, y in ((245, 122), (248, 124), (252, 124), (257, 124), (261, 122), (262, 120)):   # fire stones
        d.rectangle([x, y, x + 2, y + 1], fill=(120, 116, 112, 255))
    d.line([(247, 123), (260, 119)], fill=(96, 60, 32, 255), width=2); d.line([(247, 119), (260, 123)], fill=(80, 50, 26, 255), width=2)
    dallah(p, 264, 110)
    d.line([(232, 100), (232, 123)], fill=(110, 72, 40, 255), width=2); d.rectangle([228, 98, 236, 100], fill=(130, 88, 50, 255))   # falcon perch
    return im


def tent(d: ImageDraw.ImageDraw, p, x0: int) -> None:
    """Black goat-hair tent: low peaked roof, striped walls with a red-white sadu band, poles, ropes, open front."""
    roof = [(x0, 96), (x0 + 20, 80), (x0 + 40, 77), (x0 + 60, 80), (x0 + 80, 96)]
    d.polygon(roof + [(x0 + 80, 98), (x0, 98)], fill=(34, 30, 32, 255))
    for x in range(x0, x0 + 81):
        for y in range(76, 99):
            if p[x, y][:3] == (34, 30, 32) and (x - x0) % 5 == 0:
                p[x, y] = (56, 50, 54, 255)
    d.rectangle([x0 + 2, 98, x0 + 78, 120], fill=(30, 26, 28, 255))
    d.rectangle([x0 + 22, 92, x0 + 58, 120], fill=(10, 8, 8, 255))                 # open front, dark inside
    d.rectangle([x0 + 28, 112, x0 + 40, 118], fill=(160, 36, 44, 255)); d.rectangle([x0 + 42, 114, x0 + 52, 118], fill=(40, 90, 140, 255))  # cushions
    for x in list(range(x0 + 2, x0 + 22)) + list(range(x0 + 59, x0 + 79)):         # sadu band on the side walls
        for y in range(104, 108):
            p[x, y] = (196, 40, 44, 255) if (x + y) % 4 < 2 else (236, 230, 214, 255)
    for px_ in (x0 + 22, x0 + 58):
        d.line([(px_, 84), (px_, 120)], fill=(120, 80, 44, 255), width=1)
    d.line([(x0, 96), (x0 - 12, 121)], fill=(170, 160, 140, 255)); d.line([(x0 + 80, 96), (x0 + 92, 121)], fill=(170, 160, 140, 255))
    d.rectangle([x0 - 13, 120, x0 - 11, 122], fill=(100, 70, 40, 255)); d.rectangle([x0 + 91, 120, x0 + 93, 122], fill=(100, 70, 40, 255))


def rug(p, x0: int, y0: int) -> None:
    for x in range(x0, x0 + 82):
        for y in range(y0, y0 + 7):
            edge = y in (y0, y0 + 6) or x in (x0, x0 + 81)
            pat = (x - x0 + y) % 6 < 2
            p[x, y] = ((232, 190, 80, 255) if edge else (30, 24, 28, 255) if pat else (150, 30, 40, 255))


def dallah(p, x0: int, y0: int) -> None:
    """Brass Arabic coffee pot: round belly, tall neck, beaked spout, peaked lid."""
    G, L, D = (222, 176, 70), (250, 214, 120), (160, 116, 36)
    shape = ["...LG...",
             "...GG...",
             "...GD...",
             "..LGGD..",
             ".DLGGDD.",
             "GGLGGGD.",
             "D.LGGGD.",
             "..LGGGD.",
             ".LGGGGGD",
             ".DDDDDDD"]
    for dy, row in enumerate(shape):
        for dx, c in enumerate(row):
            if c != ".":
                p[x0 + dx, y0 + dy] = (*{"G": G, "L": L, "D": D}[c], 255)


# ------------------------------------------------------------------------------------------ moving parts
def hassan_sitting(sip: int) -> Image.Image:
    """Hassan cross-legged on the rug, finjan in hand. sip 0 = resting, 1 = halfway, 2 = drinking."""
    cv = px2.Canvas()
    px2.maawaz_rows(cv, 41, 49, lambda y: (4, 35) if y > 43 else (8, 31))           # crossed legs under the ma'awaz
    px2.tassels(cv, [(x, 50) for x in range(5, 35, 3)])
    cv.rect(4, 47, 7, 48, px2.SKIN[1]); cv.rect(32, 47, 35, 48, px2.SKIN[1])        # feet
    cv.part(11, 30, 28, 41, px2.SHIRT)
    for x0, x1 in ((9, 14), (25, 30)):
        cv.part(x0, 30, x1, 43, px2.SHAWL)
        cv.rect(x0 + 1, 30, x0 + 1, 43, px2.SHAWL_STRIPE); cv.rect(x1 - 1, 30, x1 - 1, 43, px2.SHAWL_THIN)
    px2.tassels(cv, [(8, y) for y in range(31, 44, 2)] + [(31, y) for y in range(31, 44, 2)])
    cv.line(10, 32, 7, 42, px2.SHIRT[1], 3); cv.part(5, 42, 7, 44, px2.SKIN)        # left hand on the knee
    cv.part(16, 28, 23, 30, px2.SKIN)
    px2.head_plain(cv, 12, 27, 18, 28)
    cv.rect(11, 22, 11, 24, px2.SKIN[2]); cv.rect(28, 22, 28, 24, px2.SKIN[2])
    px2.masr(cv, 10, 29, 10, 19)
    for i, y in enumerate(range(17, 29)):
        cv.rect(8 + (1 if i % 4 < 2 else 0), y, 9 + (1 if i % 4 < 2 else 0), y, px2.EMB_RED if i in (9, 10) else px2.MASR[1])
    hand = {0: (32, 42), 1: (34, 35), 2: (29, 26)}[sip]
    cv.line(29, 32, hand[0], hand[1], px2.SHIRT[0], 3)
    cv.part(hand[0] - 1, hand[1] - 1, hand[0] + 1, hand[1] + 1, px2.SKIN)
    cx, cy = hand[0] + (1 if sip < 2 else -1), hand[1] - 3                           # small white finjan
    cv.rect(cx - 1, cy, cx + 1, cy + 1, (246, 244, 236)); cv.dot(cx, cy - 1 if sip == 2 else cy, (120, 72, 30))
    return cv.outline()


def camel(chew: int, blink: bool) -> Image.Image:
    """Camel resting (kneeling) facing left, saddle blanket on the hump."""
    im = Image.new("RGBA", (66, 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    L, M, Dk = (214, 168, 110), (184, 136, 82), (136, 96, 56)
    d.ellipse([14, 22, 60, 42], fill=M); d.ellipse([16, 22, 58, 34], fill=L)
    d.ellipse([26, 12, 46, 30], fill=L)                                              # hump
    d.rectangle([28, 14, 44, 22], fill=(160, 30, 40)); d.rectangle([28, 18, 44, 19], fill=(232, 190, 80))
    d.rectangle([30, 22, 42, 24], fill=(40, 110, 70))
    d.rectangle([16, 39, 58, 44], fill=Dk)                                           # folded legs
    d.line([(20, 30), (10, 12)], fill=M, width=6)                                    # neck
    d.ellipse([2, 4, 16, 14], fill=L)                                                # head
    d.rectangle([0, 8 + chew, 5, 12 + chew], fill=M)                                 # snout, chewing
    d.rectangle([10, 2, 11, 4], fill=Dk)                                             # ear
    if not blink:
        d.point((7, 7), fill=(20, 14, 12))
    d.line([(59, 28), (63, 36)], fill=Dk, width=2)                                   # tail
    return _outline(im)


def falcon(wings: int) -> Image.Image:
    """Hooded falcon on its perch; wings 1 = stretching."""
    im = Image.new("RGBA", (16, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if wings:
        d.polygon([(8, 5), (0, 1), (2, 6)], fill=(110, 80, 50)); d.polygon([(8, 5), (16, 1), (14, 6)], fill=(110, 80, 50))
    d.ellipse([5, 3, 11, 11], fill=(116, 84, 52)); d.ellipse([6, 5, 10, 11], fill=(232, 214, 176))
    d.point([(7, 7), (9, 8), (8, 9)], fill=(110, 80, 50))
    d.ellipse([6, 0, 10, 4], fill=(150, 92, 46)); d.point((8, 0), fill=(232, 190, 80))   # leather hood with a tuft
    d.point((10, 3), fill=(240, 200, 60))                                            # beak
    d.rectangle([7, 11, 9, 11], fill=(240, 200, 60))                                 # feet
    return _outline(im)


def falcon_flying(up: int) -> Image.Image:
    im = Image.new("RGBA", (16, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([6, 3, 11, 6], fill=(116, 84, 52)); d.point((12, 4), fill=(240, 200, 60))
    if up:
        d.polygon([(8, 4), (2, 0), (5, 4)], fill=(96, 68, 42)); d.polygon([(9, 4), (12, 0), (11, 4)], fill=(96, 68, 42))
    else:
        d.polygon([(8, 5), (1, 7), (5, 4)], fill=(96, 68, 42)); d.polygon([(9, 5), (13, 7), (11, 4)], fill=(96, 68, 42))
    d.polygon([(6, 4), (2, 3), (3, 5)], fill=(96, 68, 42))                            # tail
    return _outline(im)


def fire(frame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = random.Random(frame)
    for col, h, w in (((220, 70, 20), 12, 6), ((255, 150, 30), 9, 4), ((255, 228, 110), 5, 2)):
        top = 13 - h - rng.randint(0, 2)
        d.polygon([(8 - w, 13), (8 + w, 13), (8 + rng.randint(-2, 2), top)], fill=col)
    for _ in range(2):
        d.point((rng.randint(3, 12), rng.randint(0, 4)), fill=(255, 210, 90))       # sparks
    return im


def _outline(im: Image.Image) -> Image.Image:
    out = im.copy(); a = im.load(); o = out.load()
    for y in range(im.height):
        for x in range(im.width):
            if a[x, y][3] == 0 and any(0 <= x + dx < im.width and 0 <= y + dy < im.height and a[x + dx, y + dy][3]
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = (22, 16, 18, 255)
    return out


# ------------------------------------------------------------------------------------------ the window
class Camp(QWidget):
    def __init__(self, screen: QRect, news_waiting=lambda: 0) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.X11BypassWindowManagerHint
                         | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        for a in (Qt.WA_TranslucentBackground, Qt.WA_TransparentForMouseEvents, Qt.WA_ShowWithoutActivating):
            self.setAttribute(a)
        g = QRect()
        for s in QApplication.screens():
            g = g.united(s.geometry())
        self.setGeometry(g); self.origin = g.topLeft()
        self.news_waiting = news_waiting
        self.px = px = max(1, min(PX, screen.width() // CW))
        self.cw = CW
        left = screen.left() - g.left() + (screen.width() - CW * px) // 2
        self.panel = QRect(left, screen.bottom() - g.top() - CH * px + 1, CW * px, CH * px)
        P = lambda im: to_pixmap(im, px)  # noqa: E731
        self.bg = P(landscape(CW))
        self.hassan = [P(hassan_sitting(i)) for i in range(3)]
        self.camel = {(c, b): P(camel(c, b)) for c in (0, 1) for b in (False, True)}
        self.falcon = [P(falcon(i)) for i in (0, 1)]
        self.falcon_fly = [P(falcon_flying(i)) for i in (0, 1)]
        self.fire = [P(fire(i)) for i in range(4)]
        rng = random.Random(3)
        self.stars = [(rng.randint(0, self.cw - 1), rng.randint(2, 55), rng.random() * 6) for _ in range(70)]
        self.t0 = time.time(); self.f = 0
        self.leaving_at = 0.0
        self.bubble, self.bubble_until, self.next_line = "", 0.0, time.time() + 4
        self.flight_at = time.time() + random.uniform(15, 30)
        self.shooting_at = time.time() + random.uniform(10, 25)
        self.font_ = QFont("IBM Plex Sans", 11)
        self.timer = QTimer(self); self.timer.timeout.connect(self.step); self.timer.start(FPS_MS)
        self.show()

    def leave(self) -> None:
        """Fade out, then close."""
        if not self.leaving_at:
            self.leaving_at = time.time()

    def fade(self) -> float:
        now = time.time()
        if self.leaving_at:
            return max(0.0, 1 - (now - self.leaving_at) / (FADE_S * 0.6))
        return min(1.0, (now - self.t0) / FADE_S)

    def step(self) -> None:
        self.f += 1
        now = time.time()
        if self.leaving_at and self.fade() <= 0:
            self.timer.stop(); self.close(); self.deleteLater(); return
        if now > self.next_line:
            n = self.news_waiting()
            r = random.random()
            if n and r < 0.3:
                line = f"وصلت {n} أخبار وأنت غايب يا مولاي.. أعطيك إياها لما ترجع."
            elif r < 0.6:
                line = random.choice(DHIKR)
            else:
                line = random.choice(LINES)
            self.bubble, self.bubble_until, self.next_line = line, now + 6, now + random.uniform(20, 35)
        fading = now - self.t0 < FADE_S + 0.2 or self.leaving_at
        if fading:
            self.update()                                          # whole screen only while fading
        else:
            self.update(self.panel.adjusted(0, -140, 0, 0))        # otherwise just the scene

    def S(self, x: float, y: float) -> QPoint:                     # scene pixel -> window point
        return QPoint(int(self.panel.left() + x * self.px), int(self.panel.top() + y * self.px))

    def paintEvent(self, e) -> None:
        p = QPainter(self)
        a = self.fade(); p.setOpacity(a)
        p.fillRect(e.rect(), QColor(0, 0, 0, DIM))
        p.drawPixmap(self.panel.topLeft(), self.bg)
        now = time.time(); f = self.f
        for x, y, ph in self.stars:                                # twinkling stars
            b = 0.5 + 0.5 * math.sin(now * 2 + ph)
            if b > 0.25:
                p.fillRect(QRect(self.S(x, y), self.S(x, y) + QPoint(max(1, self.px - 2), max(1, self.px - 2))), QColor(255, 250, 230, int(220 * b)))
        if now > self.shooting_at:                                 # shooting star
            k = (now - self.shooting_at) / 0.9
            if k < 1:
                x0, y0 = self.cw * 0.2 + k * self.cw * 0.4, 6 + k * 20
                for j in range(8):
                    p.fillRect(QRect(self.S(x0 - j * 2, y0 - j), self.S(x0 - j * 2, y0 - j) + QPoint(self.px, self.px)),
                               QColor(255, 255, 255, 220 - j * 26))
            else:
                self.shooting_at = now + random.uniform(15, 40)
        glow = QRadialGradient(self.S(254, 118), 46 * self.px)          # fire light on the ground, flickering
        glow.setColorAt(0, QColor(255, 150, 60, 70 + (f * 37) % 30)); glow.setColorAt(1, QColor(255, 120, 40, 0))
        p.setPen(Qt.NoPen); p.setBrush(glow); p.drawEllipse(self.S(254, 118), 46 * self.px, 22 * self.px)
        p.drawPixmap(self.S(246, 107), self.fire[(f // 2) % 4])
        for j in range(3):                                         # steam from the dallah
            sy = 108 - ((f + j * 6) % 18) / 2
            p.fillRect(QRect(self.S(268 + (f // 4 + j) % 2, sy), self.S(268, sy) + QPoint(self.px, self.px)), QColor(230, 230, 230, 120))
        cyc = (f // 8) % 12                                        # sip every ~12 s: rest, lift, drink, lift
        sip = 2 if cyc in (6, 7) else 1 if cyc in (5, 8) else 0
        p.drawPixmap(self.S(178, 74), self.hassan[sip])
        p.drawPixmap(self.S(300, 80), self.camel[((f // 3) % 2, (f // 5) % 23 == 0)])
        flying = now - self.flight_at
        if 0 < flying < 6:                                         # the falcon flies a loop over the mountains
            k = flying / 6
            fx = 232 + math.sin(k * 2 * math.pi) * 120; fy = 90 - math.sin(k * math.pi) * 70
            pm = self.falcon_fly[(f // 2) % 2]
            if math.cos(k * 2 * math.pi) < 0:
                pm = pm.transformed(QTransform().scale(-1, 1))
            p.drawPixmap(self.S(fx - 8, fy - 4), pm)
        else:
            if flying >= 6:
                self.flight_at = now + random.uniform(25, 50)
            p.drawPixmap(self.S(224, 87), self.falcon[1 if (f // 6) % 20 == 0 else 0])
        p.setOpacity(a)
        p.setFont(QFont("IBM Plex Sans", 12, QFont.Bold)); p.setPen(QColor(240, 200, 100))
        p.drawText(QRect(self.S(90, 64), self.S(170, 74)), Qt.AlignCenter, "خيمة حسان")
        if self.bubble and now < self.bubble_until:
            self.draw_bubble(p, self.S(198, 72))
        p.end()

    def draw_bubble(self, p: QPainter, anchor: QPoint) -> None:
        p.setFont(self.font_); fm = QFontMetrics(self.font_)
        tr = fm.boundingRect(QRect(0, 0, 340, 300), Qt.TextWordWrap, self.bubble)
        br = QRect(anchor.x() - tr.width() // 2 - 14, anchor.y() - tr.height() - 34, tr.width() + 28, tr.height() + 18)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(232, 190, 80), 1.6)); p.setBrush(QColor(8, 12, 14, 235)); p.drawRoundedRect(br, 9, 9)
        p.drawPolygon(QPoint(anchor.x() - 8, br.bottom()), QPoint(anchor.x() + 8, br.bottom()), QPoint(anchor.x(), br.bottom() + 11))
        p.setPen(QColor(250, 236, 200))
        p.drawText(br.adjusted(14, 9, -14, -9), Qt.TextWordWrap | Qt.AlignRight, self.bubble)
