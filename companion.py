"""TB companion: the pixel man from the south of Yemen, your loyal man on the desktop (you are the king).

His name is حسان (Hassan). Away 5 min: the screens dim and he rests at his tent in the mountains with\ncoffee, camel and falcon (camp.py). Everyday: walks anywhere along the bottom of every screen (stands on the dock), breathes, waves, drinks tea,
sleeps when you are away, dances when work finishes. Hides while a fullscreen app is in front.

Royal deliveries (feed.py): a puff of smoke, he changes into his court clothes (black-gold bisht for news and
finished work, khaki commander for robots and warnings), announces «مولاي، هناك تحديث جديد!» and holds out a sealed
scroll with the update. Important ones: he first walks to the window you are using.

Mouse:
  hover            -> «أمرك يا مولاي» + everything at a glance, and he offers his hand (shaking)
  one click        -> «حاضر يا مولاي» and TB Home opens
  fast clicks      -> he covers his head; more -> knocked down with stars -> «ماتعدي لك يا غاااالي.. أوريك!»
  keep hitting     -> «والله لارجع حقي!» -> RPG -> rocket at your pointer -> boom -> cracked screen (only a picture)
  still hitting    -> «الفزعة يا قبيلة!!» -> his clan raids a PICTURE of the desktop (clan.py), click to end
  drag and throw   -> real throw with bounces; from high up a TB drone often catches him and lands him softly
                      -> «كبيرة عليك ياغالي!»
  right click      -> quiet mode, hide for an hour, quit
Prayer (prayer.py, Kuala Lumpur, Umm al-Qura): reminder 10 min before, adhan announcement in his white thobe
with hands raised; أذكار الصباح after Fajr and أذكار المساء after Asr, read one by one by clicking him.
Dhikr: every 20 min when calm he holds his misbaha and says a dhikr (green bubble); salawat more on Fridays.
Climbing: he climbs window sides, walks on top (riding when you move the window), hangs from maximized windows.
Settings (companion.json in %APPDATA%\\hassan or ~/.config/hassan): scale, quiet, away_minutes, dhikr_minutes,
click_command. Runs on Linux (X11) and Windows (desktop.py).
"""
from __future__ import annotations

import collections
import datetime as dt
import dataclasses
import json
import math
import os
import queue
import random
import tempfile
import sys
import threading
import time
from pathlib import Path

from PIL import Image, ImageOps
from PyQt5.QtCore import QLockFile, QPoint, QRect, Qt, QTimer
from PyQt5.QtGui import QColor, QCursor, QFont, QFontMetrics, QImage, QPainter, QPen, QPixmap, QRegion
from PyQt5.QtWidgets import QAction, QApplication, QMenu, QWidget

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adhkar  # noqa: E402
import camp  # noqa: E402
import clan  # noqa: E402
import desktop  # noqa: E402
import effects  # noqa: E402
import pixel2d  # noqa: E402
import prayer  # noqa: E402
import feed  # noqa: E402
from feed import CHATTER, URGENT, Feed  # noqa: E402

SETTINGS = desktop.config_dir() / "companion.json"
TB_HOME = Path.home() / ".local/bin/tb-home"                     # inside TB OS a click opens TB Home
TICK_MS = 40
POLL_S = 15
WIN_W, BUBBLE_MAX_W = 360, 290
GRAVITY = 1.1
NEON, BG = QColor(0, 255, 156), QColor(8, 12, 14, 238)
GOLD = QColor(232, 190, 80)

SAY = {
    "announce": ["مولاي، هناك تحديث جديد!", "مولاي! خبر جديد وصل!", "يا طويل العمر، عندي لك خبر!"],
    "hover": ["أمرك يا مولاي", "تحت أمرك يا مولاي", "سمّ يا طويل العمر"],
    "click": ["حاضر يا مولاي!", "على راسي يا مولاي!", "أبشر يا طويل العمر!"],
    "ouch": ["آخ!", "يا ساتر!", "بس بس!", "خلاص عاد!", "يا مولاي ليش؟!"],
    "knocked": ["ماتعدي لك ياغاااالي.. أوريك!", "ماتعدي لك يا غالي! والله أوريك!"],
    "revenge": ["والله لارجع حقي!"],
    "even": ["خالصين يا غالي.", "هاه؟ مين اللي بدأ؟", "خلاص.. نرجع أصحاب؟"],
    "lifted": ["نزلني! نزلني!", "يا مولاي أنا أخاف من المرتفعات!", "على مهلك!"],
    "landed": ["كبيرة عليك ياغالي!", "كبيرة عليك ياغالي.. هه!"],
    "crash": ["آخ ظهري.. بس كبيرة عليك ياغالي!"],
    "drone": ["يا درون! الحقني!", "شكراً يا درون!"],
    "tea": ["شاهي عدني.. أحلى شي", "استراحة شاهي يا مولاي"],
    "dance": ["خلصت المهمة يا مولاي!", "تم بأمر مولاي!"],
    "wake": ["هاه؟! صاحي صاحي يا مولاي!"],
    "back": ["مرحبا بعودتك يا مولاي! حسان كان حارس.", "رجع الملك! القهوة لسه حامية يا مولاي."],
    "clan_call": ["الفزعة يا قبيلة!!", "يا عيال العم.. الفزعة!!"],
    "clan_done": ["رجعناها لك يا مولاي.. بس لا تعيدها!", "القبيلة رجعت الجبل.. اعتبرها نصيحة يا غالي."],
    "climb": ["خليني أطلع أشوف!", "الجبل ولا الشباك.. كله واحد", "طالع يا مولاي!"],
    "gone": ["وين راح الشباك؟!", "يا ساتر.. الأرض راحت!"],
    "ride": ["هوووه!", "على مهلك يا مولاي!", "الشباك يمشي!"],
    "touch": ["لا تهزني!", "هيه! أنا فوق!", "بشويش يا مولاي!"],
    "jump": ["هووووب!", "يا صقري!", "انتبهوا تحت!"],
    "falcon_up": ["يا صقري، طيرني فوق!", "رحلة جوية يا مولاي!"],
    "falcon": ["يا صقري! الحقني!", "الصقر جا! ما أحد يقدر على حسان!"],
}
DHIKR = ["سبحان الله", "الحمد لله", "لا إله إلا الله", "الله أكبر",
         "سبحان الله وبحمده، سبحان الله العظيم", "سبحان ربي العظيم وبحمده", "أستغفر الله وأتوب إليه",
         "لا حول ولا قوة إلا بالله", "اللهم صلِّ وسلم على نبينا محمد",
         "لا إله إلا الله وحده لا شريك له، له الملك وله الحمد، وهو على كل شيء قدير",
         "سبحان الله وبحمده، عدد خلقه، ورضا نفسه، وزنة عرشه، ومداد كلماته",
         "حسبي الله لا إله إلا هو، عليه توكلت وهو رب العرش العظيم", "رب اغفر لي ولوالديّ",
         "اللهم إنك عفوٌّ تحب العفو فاعفُ عني", "يا حي يا قيوم برحمتك أستغيث",
         "سبحان الله، والحمد لله، ولا إله إلا الله، والله أكبر"]
SALAWAT = "اللهم صلِّ وسلم وبارك على نبينا محمد"
OUTFIT_FOR = {"done": "herald", "news": "herald", "info": "herald", "robot": "commander", "warn": "commander"}
CALM = ("idle", "walk", "wave", "tea", "dance")
UP_THERE = ("climb", "ledge", "hang", "falcon_up")


def pick(key: str) -> str:
    return random.choice(SAY[key])


def settings() -> dict:
    try:
        return {"scale": 2, "quiet": False, **json.loads(SETTINGS.read_text())}
    except (OSError, ValueError):
        return {"scale": 2, "quiet": False}


def save_settings(d: dict) -> None:
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(d, indent=1))


def to_pixmap(im: Image.Image, scale: int) -> QPixmap:
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST).convert("RGBA")
    q = QImage(im.tobytes("raw", "RGBA"), im.width, im.height, QImage.Format_RGBA8888)
    return QPixmap.fromImage(q.copy())


def build_sprites(scale: int) -> dict[str, dict[str, list[QPixmap]]]:
    out = {}
    for outfit in pixel2d.OUTFITS:
        with pixel2d.dressed(outfit):
            walk = [pixel2d.side(i / 8, 0 if i % 4 in (0, 1) else -1) for i in range(8)]
            front = pixel2d.front()
            P = lambda im: to_pixmap(im, scale)  # noqa: E731
            out[outfit] = {
                "walk_r": [P(f) for f in walk], "walk_l": [P(ImageOps.mirror(f)) for f in walk],
                "idle": [P(front), P(pixel2d.front(bob=1))],
                "wave": [P(pixel2d.front(wave=0)), P(pixel2d.front(wave=1))],
                "hand": [P(pixel2d.front(hand=0)), P(pixel2d.front(hand=1))],
                "scroll": [P(pixel2d.front(hand=0, scroll=True)), P(pixel2d.front(hand=1, scroll=True))],
                "shield": [P(pixel2d.front(shield=True))],
                "tea": [P(pixel2d.front(tea=True)), P(pixel2d.front(tea=True, bob=1))],
                "rpg": [P(pixel2d.front(rpg=True))],
                "misbaha": [P(pixel2d.front(misbaha=i)) for i in range(8)],
                "takbir": [P(pixel2d.front(takbir=True))],
                "climb": [P(pixel2d.front(climb=0)), P(pixel2d.front(climb=1))],
                "hang": [P(pixel2d.front(climb=2))],
                "down": [P(front.rotate(90, expand=True))],
            }
    out["fx"] = {"drone": [to_pixmap(pixel2d.drone(i), scale + 1) for i in (0, 1)],
                 "clan_call": ["الفزعة يا قبيلة!!", "يا عيال العم.. الفزعة!!"],
    "clan_done": ["رجعناها لك يا مولاي.. بس لا تعيدها!", "القبيلة رجعت الجبل.. اعتبرها نصيحة يا غالي."],
    "falcon": [to_pixmap(camp.falcon_flying(i), scale + 3) for i in (0, 1)],
                 "rocket": [to_pixmap(pixel2d.rocket(i), scale + 1) for i in (0, 1)]}
    return out


run = desktop.run
active_window = desktop.active_window
idle_seconds = desktop.idle_seconds


def click_command(cfg: dict):
    """What one click starts: the "click_command" setting, else TB Home if this is TB OS, else nothing."""
    if cfg.get("click_command"):
        return cfg["click_command"]
    return [str(TB_HOME)] if TB_HOME.exists() else None


class Buddy(QWidget):
    revenge_pending = False

    def __init__(self) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                         | Qt.X11BypassWindowManagerHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMouseTracking(True)
        self.cfg = settings()
        self.scale = int(self.cfg.get("scale", 2))
        self.sp = build_sprites(self.scale)
        self.spr_h = self.sp["home"]["idle"][0].height()
        self.win_h = self.spr_h + 170
        self.base_h, self.win_w, self.bubble_w = self.win_h, WIN_W, BUBBLE_MAX_W
        self.setFixedSize(WIN_W, self.win_h)
        self.font_ = QFont("IBM Plex Sans", 10)
        self.dhikr_font = QFont("Noto Naskh Arabic", 13)

        self.docks: list[tuple[int, int, int]] = []
        self.find_docks()
        scr = self.screen_for(QCursor.pos().x())
        self.x, self.y = float(scr.center().x()), self.floor_at(scr.center().x())
        self.vx = self.vy = 0.0
        self.speed = 2.4
        self.outfit = "home"
        self.state, self.state_until, self.frame, self.target = "idle", time.time() + 3, 0, self.x
        self.facing = "walk_r"
        self.bubble, self.bubble_until, self.bubble_royal = "", 0.0, False
        self.pending: list = []
        self.delivery = None                     # the Line being delivered
        self.hits: list[float] = []
        self.revenge_until = 0.0
        self.clan_until = 0.0
        self.raid = None
        self.press: QPoint | None = None
        self.dragging = False
        self.trail: collections.deque = collections.deque(maxlen=6)
        self.apex = self.y
        self.drone_plan = ""                      # "drone" | "falcon" | "" : who catches him if thrown high
        self.rescuer = "drone"
        self.drone_y = 0.0                       # how far the drone has flown up after landing him
        self.hovered = False
        self.hidden_until = 0.0
        self.fx = None
        self.camp = None
        self.wins: list = []                       # other windows, topmost first: (id, x, y, w, h)
        self.on, self.on_rect = None, None         # the window he climbs / stands on / hangs from
        self.plan = None                           # (window id, side) he is walking to, to climb
        self.fly_to = None                         # where the falcon is carrying him: (x, y, window id)
        self.last_cursor, self.said_at = QCursor.pos(), 0.0
        self.dhikr_bag: list[str] = []
        self.prayer_done: set[str] = set()
        self.adhkar_items: list = []
        self.adhkar_i = 0
        self.next_dhikr = time.time() + 60 * float(self.cfg.get("dhikr_minutes", 20)) / 2
        self.camp_cursor = QPoint()

        self.q: queue.Queue = queue.Queue()
        self.feed = Feed()
        threading.Thread(target=self.feed_loop, daemon=True).start()
        threading.Thread(target=self.window_loop, daemon=True).start()
        self.timers = []
        for ms, fn in ((TICK_MS, self.tick), (2000, self.check_fullscreen), (30000, self.find_docks), (5000, self.check_away), (20000, self.check_prayer)):
            t = QTimer(self); t.timeout.connect(fn); t.start(ms); self.timers.append(t)
        self.place(); self.show()

    # ------------------------------------------------------------------------------------------ world
    def screens(self) -> list[QRect]:
        return [s.availableGeometry() for s in QApplication.screens()]

    def screen_for(self, x: float) -> QRect:
        rs = self.screens()
        for r in rs:
            if r.left() <= x <= r.right():
                return r
        return min(rs, key=lambda r: min(abs(r.left() - x), abs(r.right() - x)))

    def floor_at(self, x: float) -> float:
        """Bottom of the screen; over the dock's icons he stands on top of them."""
        for x0, x1, top in self.docks:
            if x0 <= x <= x1:
                return float(top)
        return float(self.screen_for(x).bottom())

    def floor(self) -> float:
        return self.floor_at(self.x)

    def bounds(self) -> tuple[float, float, float]:
        r = self.screens()
        return min(q.left() for q in r) + 30, max(q.right() for q in r) - 30, min(q.top() for q in r)

    def find_docks(self) -> None:
        self.docks = desktop.dock_tops()

    def random_spot(self) -> float:
        r = random.choice(self.screens())
        return float(random.randint(r.left() + 60, r.right() - 60))

    def window_loop(self) -> None:
        while True:
            try:
                self.wins = desktop.windows()
            except Exception:
                self.wins = []
            time.sleep(1.0)

    def win(self, wid):
        return next((w for w in self.wins if w[0] == wid), None)

    def screen_top(self, x: float) -> float:
        return float(self.screen_for(x).top())

    def climbable(self) -> list:
        """Windows reaching down near the floor whose side he can walk to."""
        lo, hi, _ = self.bounds()
        return [w for w in self.wins if w[2] + w[4] >= self.floor_at(w[1] + w[3] / 2) - 150 and w[3] > 250]

    def feed_loop(self) -> None:
        while True:
            for line in self.feed.poll():
                self.q.put(line)
            time.sleep(POLL_S)

    # ------------------------------------------------------------------------------------------ speaking
    def set_state(self, s: str, seconds: float) -> None:
        self.state, self.state_until, self.frame = s, time.time() + seconds, 0

    def say(self, text: str, seconds: float | None = None, royal: bool | str = False) -> None:
        self.bubble, self.bubble_royal = text, royal
        self.bubble_until = time.time() + (seconds or min(14.0, max(4.0, 3 + len(text) * 0.06)))
        self.bubble_w = 460 if royal == "dhikr" and len(text) > 70 else BUBBLE_MAX_W
        self.fit_window()

    def fit_window(self) -> None:
        """Grow the window for long bubbles (Ayat al-Kursi), shrink back afterwards."""
        if self.bubble:
            font = self.dhikr_font if self.bubble_royal == "dhikr" else self.font_
            fm = QFontMetrics(font)
            h = sum(fm.boundingRect(QRect(0, 0, self.bubble_w - 26, 900), Qt.TextWordWrap, t).height()
                    for t in self.bubble.split("\n", 1)) + 18
            w_, h_ = max(WIN_W, self.bubble_w + 24), max(self.base_h, self.spr_h + h + 40)
        else:
            w_, h_ = WIN_W, self.base_h
        if (w_, h_) != (self.win_w, self.win_h):
            self.win_w, self.win_h = w_, h_
            self.setFixedSize(w_, h_); self.place()

    def walk_to(self, x: float, fast: bool = False) -> None:
        lo, hi, _ = self.bounds()
        self.target = min(max(x, lo), hi)
        self.speed = 5.0 if fast else 2.4
        self.set_state("walk", 120)

    def next_message(self) -> None:
        while not self.q.empty():
            line = self.q.get_nowait()
            if self.cfg.get("quiet") and line.level < URGENT:
                continue
            self.pending.append(line)
        if not self.pending or self.state not in CALM or self.hovered:
            return
        line = self.pending.pop(0)
        if line.level == CHATTER:                                  # small talk: no costume change
            self.say(line.text); self.set_state("idle", 4)
            return
        if line.level >= URGENT:
            w = active_window()
            if w and not w[4] and abs((w[0] + w[2] / 2) - self.x) > 120:
                self.walk_to(w[0] + w[2] / 2, fast=True)
                self.pending.insert(0, dataclasses.replace(line, level=1))   # deliver it once he arrives
                return
        if line.kind == "prayer":                                  # 10 minutes before: a calm reminder, no costume
            self.say(line.text, 15, royal=True); self.set_state("wave", 2.5)
            return
        self.delivery = line
        self.set_state("puff_in", 0.6)

    # ------------------------------------------------------------------------------------------ the loop
    def tick(self) -> None:
        now = time.time()
        if self.hidden_until:
            if now < self.hidden_until:
                return
            self.hidden_until = 0.0; self.show()
        self.frame += 1
        s = self.state
        if s == "camp":
            if self.frame % 5 == 0:
                self.check_back()
            return
        if s == "raid":
            return
        if s in UP_THERE:
            self.up_there(now)
        elif s == "walk":
            self.walking()
        elif s == "fall":
            self.falling()
        elif s == "drone":
            self.y += 2.2
            if self.y >= self.floor():
                self.y = self.floor(); self.drone_y = 0.0
                self.set_state("drone_off", 1.2); self.say(pick("landed"), 5)
        elif s == "drag":
            p = QCursor.pos(); self.x, self.y = float(p.x()), float(p.y() + self.spr_h * 0.55)
            self.trail.append((now, self.x, self.y))
        elif s == "rpg_after" and now < self.state_until - 2.4:
            self.x -= 3.0                                          # recoil
        elif s == "drone_off":
            self.drone_y += 6
        if now > self.state_until and s not in ("walk", "fall", "drag", "drone") + UP_THERE:
            self.next_state(s)
        if self.state in CALM and not self.hovered and now > self.next_dhikr and self.isVisible():
            self.remember()
        if self.state in CALM:
            self.next_message()
        self.place(); self.update()

    def next_state(self, s: str) -> None:
        if s == "puff_in" and self.delivery and self.delivery.kind == "adhan":
            self.outfit = "herald"
            self.say(self.delivery.text, 40, royal=True); self.set_state("adhan", 40)
        elif s == "puff_in":
            self.outfit = OUTFIT_FOR.get(self.delivery.kind, "herald") if self.delivery else "herald"
            self.say(pick("announce"), 2.6, royal=True); self.set_state("announce", 2.4)
        elif s == "adhan":
            self.set_state("puff_out", 0.6)
        elif s == "adhkar_offer":
            self.set_state("idle", 2)
        elif s == "adhkar":
            self.bubble = ""; self.set_state("idle", 2)
        elif s == "announce":
            text = self.delivery.text if self.delivery else ""
            self.say(text, None, royal=True); self.set_state("give", self.bubble_until - time.time())
        elif s == "give":
            self.set_state("puff_out", 0.6)
        elif s == "puff_out":
            self.outfit = "home"
            done = bool(self.delivery and self.delivery.kind == "done")
            self.delivery = None
            if done:
                self.say(pick("dance"), 3); self.set_state("dance", 2.4)
            else:
                self.set_state("idle", random.uniform(2, 5))
        elif s == "down":
            self.set_state("getup", 0.7)
        elif s == "getup":
            if self.revenge_pending:
                self.say(pick("knocked"), 4.5); self.revenge_until = time.time() + 40; self.hits = []
            else:
                self.say(pick("crash"), 4.5)
            self.revenge_pending = False
            self.set_state("idle", 3)
        elif s == "rpg_say":
            self.fire(); self.set_state("rpg_after", 3.0)
        elif s == "rpg_after":
            self.say(pick("even"), 4); self.revenge_until = 0.0; self.clan_until = time.time() + 60
            self.set_state("idle", 3)
        elif s == "summon":
            self.bubble = ""; self.hide(); self.set_state("raid", 1e9)
            QTimer.singleShot(200, self.start_raid)
        elif s == "drone_off":
            self.set_state("idle", 3)
        elif s == "sleep":
            self.set_state("sleep", 20)                             # keep sleeping until you are back
        elif s == "greet":
            self.set_state("idle", 3)
        elif s == "dhikr":
            self.set_state("idle", random.uniform(3, 6))
        else:
            self.choose_activity()

    def next_dhikr_text(self) -> str:
        """Every dhikr once before any repeats; on Fridays the salawat comes more often."""
        if time.localtime().tm_wday == 4 and random.random() < 0.4:
            return SALAWAT
        if not self.dhikr_bag:
            self.dhikr_bag = random.sample(DHIKR, len(DHIKR))
        return self.dhikr_bag.pop()

    def remember(self) -> None:
        self.next_dhikr = time.time() + 60 * float(self.cfg.get("dhikr_minutes", 20))
        self.say(self.next_dhikr_text(), 12, royal="dhikr"); self.set_state("dhikr", 12)

    def choose_activity(self) -> None:
        r = random.random()
        walls = self.climbable()
        if r < 0.10:
            self.say(pick("tea"), 4); self.set_state("tea", 7)
        elif r < 0.16:
            self.set_state("wave", 1.6)
        elif r < 0.38 and walls:
            w = random.choice(walls)
            side = random.choice(("left", "right"))
            self.plan = (w[0], side)
            self.walk_to(w[1] + 16 if side == "left" else w[1] + w[3] - 16)
        elif r < 0.46 and self.wins:
            self.falcon_lift()
        else:
            self.walk_to(self.random_spot())

    # ------------------------------------------------------------------------------------------ up on the windows
    def falcon_lift(self) -> None:
        w = random.choice(self.wins)
        self.rescuer = "falcon"
        self.fly_to = (w[1] + random.uniform(0.2, 0.8) * w[3], float(w[2]), w[0])
        self.say(pick("falcon_up"), 3); self.set_state("falcon_up", 30)

    def arrive_top(self, wid) -> None:
        """Feet at the window's top edge: stand on it if there is room above, else hang from it."""
        r = self.win(wid)
        if not r:
            self.drop(); return
        self.on, self.on_rect = wid, r
        if r[2] - self.spr_h >= self.screen_top(self.x):
            self.y = float(r[2]); self.target = self.x; self.set_state("ledge", random.uniform(8, 18))
        else:
            self.y = float(r[2] + self.spr_h - 6); self.set_state("hang", random.uniform(5, 10))

    def drop(self, jump: bool = False, falcon_chance: float = 0.5) -> None:
        self.on = None; self.plan = None
        self.vx, self.vy = (random.uniform(-4, 4), -9.0) if jump else (0.0, 0.0)
        self.apex = self.y
        self.drone_plan = "falcon" if random.random() < falcon_chance else ""
        self.set_state("fall", 9999)

    def follow_window(self) -> bool:
        """Move with the window he is on. False if it is gone."""
        r = self.win(self.on)
        if not r:
            self.say(pick("gone"), 3); self.drop(); return False
        if self.on_rect and (r[1], r[2]) != (self.on_rect[1], self.on_rect[2]):
            self.x += r[1] - self.on_rect[1]; self.target += r[1] - self.on_rect[1]
            if time.time() - self.said_at > 5:
                self.say(pick("ride"), 2); self.said_at = time.time()
        self.on_rect = r
        return True

    def up_there(self, now: float) -> None:
        s = self.state
        if s == "climb":
            r = self.win(self.on)
            if not r:
                self.say(pick("gone"), 3); self.drop(); return
            self.x = r[1] + 16 if self.plan and self.plan[1] == "left" else r[1] + r[3] - 16
            self.y -= 1.8
            if self.y - self.spr_h * 0.9 <= r[2]:
                self.arrive_top(self.on)
            return
        if s == "falcon_up":
            tx, ty, wid = self.fly_to
            r = self.win(wid)
            if r:
                ty = float(r[2]); tx = min(max(tx, r[1] + 30), r[1] + r[3] - 30)
            dx, dy = tx - self.x, ty - self.y
            d = math.hypot(dx, dy)
            if d < 6 or not r:
                if r:
                    self.arrive_top(wid)
                else:
                    self.drop()
                return
            self.x += 5 * dx / d; self.y += 5 * dy / d
            return
        if not self.follow_window():
            return
        r = self.on_rect
        if s == "ledge":
            self.y = float(r[2])
            if abs(self.target - self.x) > 2:
                step = 1.6 if self.target > self.x else -1.6
                self.facing = "walk_r" if step > 0 else "walk_l"; self.x += step
            elif random.random() < 0.01:
                self.target = random.uniform(r[1] + 30, r[1] + r[3] - 30)
            if now > self.state_until or not self.q.empty():
                self.say(pick("jump"), 2); self.drop(jump=True, falcon_chance=0.7)
        elif s == "hang":
            self.y = float(r[2] + self.spr_h - 6)
            if now > self.state_until or not self.q.empty():
                self.say(pick("ouch"), 2); self.drop(falcon_chance=0.5)
        c = QCursor.pos()                                          # he feels the mouse near him
        if (c - self.last_cursor).manhattanLength() > 25 and abs(c.x() - self.x) < 70 and abs(c.y() - (self.y - self.spr_h / 2)) < 90:
            if now - self.said_at > 4:
                self.say(pick("touch"), 2); self.said_at = now
            self.frame += 7                                        # wobble
        self.last_cursor = c

    def walking(self) -> None:
        step = self.speed if self.target > self.x else -self.speed
        self.facing = "walk_r" if step > 0 else "walk_l"
        if abs(self.target - self.x) <= abs(step):
            self.x = self.target
            if self.plan and self.win(self.plan[0]):
                self.on = self.plan[0]; self.say(pick("climb"), 2.5); self.set_state("climb", 120)
                return
            self.plan = None
            self.set_state("idle", random.uniform(3, 10))
        else:
            self.x += step
        self.y = self.floor()

    def falling(self) -> None:
        lo, hi, top = self.bounds()
        prev = self.y
        self.vy += GRAVITY; self.x += self.vx; self.y += self.vy
        if self.vy > 0 and self.state == "fall":                   # land on a window top on the way down
            for w in self.wins:
                if prev <= w[2] <= self.y and w[1] + 12 <= self.x <= w[1] + w[3] - 12 and w[2] - self.spr_h >= self.screen_top(self.x):
                    self.vx = self.vy = 0.0; self.arrive_top(w[0])
                    return
        self.vx *= 0.995
        if self.x < lo or self.x > hi:                             # bounce off the outer screen edges
            self.x = min(max(self.x, lo), hi); self.vx = -self.vx * 0.55
        if self.y - self.spr_h < top:
            self.y = top + self.spr_h; self.vy = abs(self.vy) * 0.3
        self.apex = min(self.apex, self.y)
        height = self.floor() - self.apex
        if self.drone_plan and self.vy > 0 and height > 300 and self.floor() - self.y > 160:
            self.rescuer, self.drone_plan = self.drone_plan, ""; self.vx = 0.0
            self.say(pick(self.rescuer), 3); self.set_state("drone", 999)
            return
        if self.y >= self.floor():
            self.y, self.vy, self.vx = self.floor(), 0.0, 0.0
            if height > 300:
                self.revenge_pending = False
                self.set_state("down", 2.0)
            else:
                self.say(pick("landed") if height > 120 else pick("ouch"), 3); self.set_state("hurt", 0.7)

    # ------------------------------------------------------------------------------------------ fights
    def fire(self) -> None:
        pm = self.sprite()
        tip = QPoint(int(self.x - pm.width() / 2 + 39 * self.scale), int(self.y - pm.height() + 22 * self.scale))
        target = QCursor.pos()
        if abs(target.x() - tip.x()) < 150:                        # pointer too close: aim at the middle of the screen
            target = self.screen_for(self.x).center()
        self.fx = effects.Effects(self.sp["fx"]["rocket"], tip, target)

    def hit(self) -> None:
        if self.state in ("adhkar_offer", "adhkar"):
            self.adhkar_next(); return
        if self.state in ("climb", "ledge", "hang"):
            self.say(pick("ouch"), 2); self.drop(falcon_chance=0.6); return
        if self.state == "adhan":
            self.set_state("puff_out", 0.6); self.bubble = ""; return
        now = time.time()
        self.hits = [t for t in self.hits if now - t < 1.6] + [now]
        n = len(self.hits)
        if self.state in ("down", "getup", "rpg_say", "rpg_after", "fall", "drone", "summon", "raid"):
            return
        if now < self.clan_until and n >= 4:
            self.hits = []; self.clan_until = 0.0
            self.say(pick("clan_call"), 1.8); self.set_state("summon", 1.6)
        elif now < self.revenge_until and n >= 4:
            self.hits = []
            self.say(pick("revenge"), 2.2); self.set_state("rpg_say", 1.6)
        elif n >= 7:
            self.hits = []; self.bubble = ""; self.revenge_pending = True
            self.set_state("down", 3.0)
        elif n >= 3:
            self.say(pick("ouch"), 1.6); self.set_state("hurt", 0.8)
        elif n == 1:
            QTimer.singleShot(450, self.single_click)

    # ------------------------------------------------------------------------------------------ prayer & adhkar
    def prayer_line(self) -> str:
        k, t = prayer.next_prayer(dt.datetime.now())
        mins = int((t - dt.datetime.now()).total_seconds() // 60)
        return f"Next prayer: {prayer.name(k, t.date())} {t:%H:%M} (in {mins // 60}h {mins % 60:02d}m)"

    def show_times(self) -> None:
        today = dt.date.today(); t = prayer.times(today)
        rows = [f"{prayer.name(k, today)}  {t[k]:%H:%M}" for k in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")]
        y, mo, d = prayer.hijri(today)
        self.say(f"مواقيت الصلاة اليوم — {prayer.config()['city']}\n" + "\n".join(rows) + f"\n{d}/{mo}/{y} هـ (تقريبي)", 15, royal=True)

    def check_prayer(self) -> None:
        """10 min before each prayer: a reminder. At the time: adhan announcement. Adhkar after Fajr and after Asr."""
        now = dt.datetime.now(); today = now.date(); t = prayer.times(today)
        away = self.state == "camp"
        for k in prayer.PRAYERS:
            name = prayer.name(k, today)
            key = f"{today}:{k}"
            if t[k] - dt.timedelta(minutes=10) <= now < t[k] - dt.timedelta(minutes=8) and key + ":pre" not in self.prayer_done:
                self.prayer_done.add(key + ":pre")
                self.prayer_notice(f"يا مولاي، باقي 10 دقائق على صلاة {name}", "prayer", away)
            if t[k] <= now < t[k] + dt.timedelta(minutes=3) and key + ":adhan" not in self.prayer_done:
                self.prayer_done.add(key + ":adhan")
                self.prayer_notice(f"حان الآن موعد أذان {name}\nالله أكبر، الله أكبر\n(اضغط عليّ لإغلاق التذكير)", "adhan", away)
        if away or not self.isVisible() or self.state not in CALM:
            return
        if t["sunrise"] - dt.timedelta(minutes=40) <= now < now.replace(hour=11, minute=0) and f"{today}:morning" not in self.prayer_done:
            self.prayer_done.add(f"{today}:morning"); self.offer_adhkar("morning")
        elif t["asr"] + dt.timedelta(minutes=15) <= now < t["isha"] and f"{today}:evening" not in self.prayer_done:
            self.prayer_done.add(f"{today}:evening"); self.offer_adhkar("evening")

    def prayer_notice(self, text: str, kind: str, away: bool) -> None:
        if away:
            return                                                  # nobody at the PC
        if not self.isVisible():                                    # a fullscreen app is in front: a quiet notification
            desktop.notify("حسان", text.split("\n")[0])
            return
        self.pending.insert(0, feed.Line(text, URGENT, kind))

    def offer_adhkar(self, which: str) -> None:
        self.adhkar_items = adhkar.MORNING if which == "morning" else adhkar.EVENING
        title = "أذكار الصباح" if which == "morning" else "أذكار المساء"
        self.say(f"{title} يا مولاي؟\nاضغط عليّ لنقرأها معاً", 45, royal="dhikr"); self.set_state("adhkar_offer", 45)

    def start_adhkar(self, which: str) -> None:
        self.adhkar_items = adhkar.MORNING if which == "morning" else adhkar.EVENING
        self.adhkar_i = -1; self.set_state("adhkar", 1); self.adhkar_next()

    def adhkar_next(self) -> None:
        if self.state == "adhkar_offer":
            self.adhkar_i = -1
        self.adhkar_i += 1
        if self.adhkar_i >= len(self.adhkar_items):
            self.say("تقبل الله منا ومنك يا مولاي", 6, royal="dhikr"); self.set_state("idle", 4)
            return
        self.say(adhkar.page(self.adhkar_items, self.adhkar_i), 300, royal="dhikr"); self.set_state("adhkar", 300)

    def start_raid(self) -> None:
        self.raid = clan.Raid({k: v for k, v in self.sp.items() if k != "fx"}, self.raid_done)

    def raid_done(self) -> None:
        self.raid = None
        self.show(); self.say(pick("clan_done"), 5); self.set_state("wave", 2)

    def single_click(self) -> None:
        if len([t for t in self.hits if time.time() - t < 0.6]) == 1 and self.state in CALM + ("greet", "sleep"):
            cmd = click_command(self.cfg)
            if cmd:
                self.say(pick("click"), 3); desktop.open_command(cmd)
            else:
                self.say(pick("hover") + "\n" + self.feed.summary() + "\n" + self.prayer_line(), 10)
            self.set_state("wave", 1.2)

    # ------------------------------------------------------------------------------------------ drawing
    def sprite(self) -> QPixmap:
        S, s, f = self.sp[self.outfit], self.state, self.frame
        if s == "walk" or (s == "ledge" and abs(self.target - self.x) > 2):
            return S[self.facing][(f // 2) % 8]
        if s == "climb":
            return S["climb"][(f // 6) % 2]
        if s == "hang":
            return S["hang"][0]
        if s == "falcon_up":
            return S["shield"][0]
        if s in ("wave", "announce"):
            return S["wave"][(f // 6) % 2]
        if s == "dance":
            return S["wave"][(f // 4) % 2]
        if s == "give":
            return S["scroll"][(f // 10) % 2]
        if s == "greet":
            return S["hand"][(f // 3) % 2]
        if s in ("hurt", "drag", "getup", "drone"):
            return S["shield"][0]
        if s in ("dhikr", "adhkar_offer", "adhkar"):
            return S["misbaha"][(f // 12) % 8]
        if s == "adhan":
            return S["takbir"][0]
        if s == "summon":
            return S["wave"][(f // 2) % 2]
        if s in ("down", "sleep"):
            return S["down"][0]
        if s == "tea":
            return S["tea"][(f // 20) % 2]
        if s in ("rpg_say", "rpg_after"):
            return S["rpg"][0]
        return S["idle"][(f // 15) % 2]

    def place(self) -> None:
        lo, hi, _ = self.bounds()
        wx = int(min(max(self.x - self.win_w / 2, lo - 30), hi + 30 - self.win_w))
        self.move(wx, int(self.y - self.win_h))
        self.raise_()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        pm = self.sprite()
        cx = int(self.x - self.geometry().x())
        dy = -int(abs(math.sin(self.frame * 0.4)) * 8) if self.state == "dance" else 0
        shake = random.choice((-2, 0, 2)) if self.state in ("hurt", "rpg_say") else 0
        if self.state == "hang":
            shake = int(5 * math.sin(self.frame * 0.12))
        sx, sy = cx - pm.width() // 2 + shake, self.win_h - pm.height() + dy
        p.drawPixmap(sx, sy, pm)
        region = QRegion(sx, sy, pm.width(), pm.height())
        region = region.united(self.extras(p, sx, sy, pm))
        region = region.united(self.draw_bubble(p, cx, sy))
        p.end()
        self.setMask(region)                                       # clicks pass through everywhere else

    def extras(self, p: QPainter, sx: int, sy: int, pm: QPixmap) -> QRegion:
        s, f, k = self.state, self.frame, self.scale
        r = QRegion()
        if s == "down":                                            # dizzy stars
            for j in range(3):
                a = f * 0.18 + j * 2.1
                x = sx + int(pm.width() * 0.8 + 16 * k * math.cos(a)); y = sy - 4 * k + int(5 * k * math.sin(a))
                for dx, dy, w, h in ((0, 0, 3, 3), (-2, 1, 7, 1), (1, -2, 1, 7)):
                    p.fillRect(x + dx * k, y + dy * k, w * k, h * k, QColor(255, 220, 60))
            r = QRegion(sx, sy - 14 * k, pm.width() + 20 * k, pm.height() + 14 * k)
        elif s == "sleep":
            p.setPen(QColor(200, 220, 255)); p.setFont(QFont("IBM Plex Mono", 8 + (f // 15) % 3, QFont.Bold))
            p.drawText(sx + pm.width() - 6, sy - 4 - (f // 3) % 12, "z Z z")
        elif s == "tea":                                           # steam over the glass
            for j in range(3):
                y = sy + 14 * k - ((f + j * 9) % 27) * k // 2
                p.fillRect(sx + 35 * k + ((f // 6 + j) % 2) * k, y, k, k, QColor(220, 220, 220, 150))
        elif s in ("puff_in", "puff_out"):                         # smoke while he changes clothes
            t = 1 - max(0.0, self.state_until - time.time()) / 0.6
            rng = random.Random(7)
            for _ in range(26):
                a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.2, 1.0) * (10 + 30 * t) * k
                c = 230 - rng.randint(0, 60)
                size = int((4 + 6 * (1 - t)) * k)
                p.fillRect(int(sx + pm.width() / 2 + d * math.cos(a)), int(sy + pm.height() / 2 + d * math.sin(a)),
                           size, size, QColor(c, c, c, int(230 * (1 - t * 0.7))))
            r = QRegion(sx - 30 * k, sy - 20 * k, pm.width() + 60 * k, pm.height() + 30 * k)
        elif (s in ("drone", "drone_off") and self.rescuer == "falcon") or s == "falcon_up":   # his falcon holding him by the shoulders
            d = self.sp["fx"]["falcon"][(f // 2) % 2]
            dx_ = sx + pm.width() // 2 - d.width() // 2
            dy_ = sy - d.height() + 8 * k - int(self.drone_y)
            p.drawPixmap(dx_, dy_, d)
            r = QRegion(dx_, dy_, d.width(), d.height())
        elif s in ("drone", "drone_off"):                          # the TB drone carrying him on a rope
            d = self.sp["fx"]["drone"][(f // 2) % 2]
            hand_x, hand_y = sx + pm.width() // 2, sy + 2 * k
            dx_, dy_ = hand_x - d.width() // 2, sy - 30 * k - int(self.drone_y)
            if s == "drone":
                p.setPen(QPen(QColor(200, 200, 200), max(1, k // 2))); p.drawLine(hand_x, dy_ + d.height(), hand_x, hand_y)
            p.drawPixmap(dx_, dy_, d)
            r = QRegion(dx_, dy_, d.width(), max(1, hand_y - dy_ + 4))
        return r

    def draw_bubble(self, p: QPainter, cx: int, sprite_top: int) -> QRegion:
        if not self.bubble:
            return QRegion()
        if time.time() > self.bubble_until:
            self.bubble = ""
            QTimer.singleShot(0, self.fit_window)
            return QRegion()
        font = self.dhikr_font if self.bubble_royal == "dhikr" else self.font_
        p.setFont(font); fm = QFontMetrics(font)
        parts = self.bubble.split("\n", 1)                       # Arabic header right-aligned, details left-aligned
        rects = [fm.boundingRect(QRect(0, 0, self.bubble_w - 26, 900), Qt.TextWordWrap, t) for t in parts]
        w = max(r.width() for r in rects) + 26
        h = sum(r.height() for r in rects) + 18
        x = min(max(cx - w // 2, 2), self.win_w - w - 2)
        top = sprite_top - h - 12 - (34 * self.scale if self.state in ("drone", "drone_off") else 0)
        br = QRect(x, max(top, 2), w, h)
        dhikr = self.bubble_royal == "dhikr"
        edge = QColor(120, 200, 140) if dhikr else GOLD if self.bubble_royal else NEON
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(edge, 1.6)); p.setBrush(BG)
        p.drawRoundedRect(br, 8, 8)
        tail_x = min(max(cx, br.left() + 14), br.right() - 14)
        p.drawPolygon(QPoint(tail_x - 7, br.bottom()), QPoint(tail_x + 7, br.bottom()), QPoint(tail_x, br.bottom() + 9))
        p.setPen(QColor(250, 236, 200) if self.bubble_royal else QColor(235, 245, 240))
        if dhikr:
            p.setFont(self.dhikr_font)
        y = br.top() + 9
        for t, r in zip(parts, rects):
            rtl = any("؀" <= ch <= "ۿ" for ch in t)
            align = Qt.AlignHCenter if dhikr else Qt.AlignRight if rtl else Qt.AlignLeft
            p.drawText(QRect(br.left() + 13, y, br.width() - 26, r.height()), Qt.TextWordWrap | align, t)
            y += r.height()
        return QRegion(br.adjusted(0, 0, 0, 10))

    # ------------------------------------------------------------------------------------------ mouse
    def enterEvent(self, _e) -> None:
        self.hovered = True
        if self.state in CALM or self.state == "sleep":
            self.say(pick("hover") + "\n" + self.feed.summary() + "\n" + self.prayer_line(), 30)
            self.set_state("greet", 30)

    def leaveEvent(self, _e) -> None:
        self.hovered = False
        if self.state == "greet":
            self.bubble_until = min(self.bubble_until, time.time() + 2.5)
            self.set_state("idle", random.uniform(2, 4))

    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.LeftButton:
            self.press, self.dragging = e.globalPos(), False
        elif e.button() == Qt.RightButton:
            self.menu(e.globalPos())

    def mouseMoveEvent(self, e) -> None:
        if self.press and not self.dragging and (e.globalPos() - self.press).manhattanLength() > 8:
            if self.state in ("rpg_say", "rpg_after", "drone", "adhkar_offer", "adhkar", "adhan", "dhikr"):
                return
            self.dragging = True; self.trail.clear(); self.on = None; self.plan = None
            self.outfit = "home"; self.delivery = None
            self.say(pick("lifted"), 2.5); self.set_state("drag", 9999)

    def mouseReleaseEvent(self, e) -> None:
        if e.button() != Qt.LeftButton:
            return
        self.press = None
        if self.dragging:
            self.dragging = False
            now = time.time()
            old = next(((t, x, y) for t, x, y in self.trail if now - t < 0.15), None)
            if old and now - old[0] > 0.01:
                dt_ticks = (now - old[0]) * 1000 / TICK_MS
                self.vx, self.vy = (self.x - old[1]) / dt_ticks, (self.y - old[2]) / dt_ticks
            else:
                self.vx = self.vy = 0.0
            self.vx, self.vy = max(-60.0, min(60.0, self.vx)), max(-60.0, min(60.0, self.vy))
            self.apex = self.y
            r = random.random()
            self.drone_plan = "drone" if r < 0.4 else "falcon" if r < 0.75 else ""
            self.set_state("fall", 9999)
            return
        self.hit()

    def menu(self, pos: QPoint) -> None:
        m = QMenu()
        if click_command(self.cfg):
            m.addAction("Open TB Home" if not self.cfg.get("click_command") else "Open", lambda: desktop.open_command(click_command(self.cfg)))
        quiet = QAction("Quiet mode (only important things)", m, checkable=True)
        quiet.setChecked(bool(self.cfg.get("quiet"))); quiet.toggled.connect(self.set_quiet); m.addAction(quiet)
        m.addAction("أذكار الصباح", lambda: self.start_adhkar("morning"))
        m.addAction("أذكار المساء", lambda: self.start_adhkar("evening"))
        m.addAction("مواقيت الصلاة اليوم", self.show_times)
        m.addAction("Hide for 1 hour", self.hide_hour)
        m.addSeparator(); m.addAction("Quit", QApplication.quit)
        m.exec_(pos)

    def set_quiet(self, on: bool) -> None:
        self.cfg["quiet"] = on; save_settings(self.cfg)
        self.say("أمرك يا مولاي، بس المهم." if on else "أمرك يا مولاي، أخبرك بكل شي.", 4)

    def hide_hour(self) -> None:
        self.hidden_until = time.time() + 3600; self.hide()

    def check_fullscreen(self) -> None:
        if self.hidden_until:
            return
        w = active_window()
        full = bool(w and w[4])
        if full and self.isVisible():
            self.hide()
        elif not full and not self.isVisible():
            self.show()

    def check_away(self) -> None:
        """Away 5 min: the screens dim and Hassan rests at his tent in the mountains (camp.py). Back: he reports."""
        if self.state == "camp":
            return
        if idle_seconds() > 60 * float(self.cfg.get("away_minutes", 5)) and (self.state in CALM or self.state == "sleep"):
            w = active_window()
            if w and w[4]:
                return                                              # a fullscreen video is playing: leave it alone
            self.bubble = ""; self.hide()
            self.camp = camp.Camp(self.screen_for(self.x), self.q.qsize)
            self.camp_cursor = QCursor.pos()
            self.set_state("camp", 1e9)

    def check_back(self) -> None:
        """While camping: any mouse move or key press ends the scene."""
        if QCursor.pos() != self.camp_cursor or (self.frame % 25 == 0 and idle_seconds() < 3):
            self.camp.leave(); self.camp = None
            self.show()
            got = []
            while not self.q.empty():
                line = self.q.get_nowait()
                if line.level > CHATTER:
                    got.append("• " + line.text)
            if got:
                text = "وأنت غايب يا مولاي:\n" + "\n".join(got[:6]) + (f"\n…+{len(got) - 6}" if len(got) > 6 else "")
                self.delivery = feed.Line(text, URGENT, "info"); self.set_state("puff_in", 0.6)
            else:
                self.say(pick("back"), 5); self.set_state("wave", 2)


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    lock = QLockFile(os.path.join(tempfile.gettempdir(), "hassan-companion.lock"))
    if not lock.tryLock(0):
        return 0                                                    # already running
    _buddy = Buddy()                                               # greets through the feed (royal entrance)
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
