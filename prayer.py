"""Prayer times, calculated on this PC (no internet): the standard astronomical method (as in praytimes.org).

Method: Umm al-Qura (Makkah) - Fajr 18.5 deg, Isha 90 min after Maghrib (120 min in Ramadan), Asr standard
(shadow = 1x), Maghrib at sunset. Place: Makkah unless prayer.json (in the settings folder) says otherwise, e.g. Kuala Lumpur:
  {"city": "Kuala Lumpur", "lat": 3.139, "lon": 101.687, "tz": 8, "fajr_angle": 18.5, "isha_minutes": 90}
"""
from __future__ import annotations

import datetime as dt
import json
import math

import desktop  # noqa: E402

CONFIG = desktop.config_dir() / "prayer.json"
DEFAULT = {"city": "مكة المكرمة", "lat": 21.4225, "lon": 39.8262, "tz": 3.0, "fajr_angle": 18.5, "isha_minutes": 90}
NAMES = {"fajr": "الفجر", "sunrise": "الشروق", "dhuhr": "الظهر", "asr": "العصر", "maghrib": "المغرب", "isha": "العشاء"}
PRAYERS = ("fajr", "dhuhr", "asr", "maghrib", "isha")


def config() -> dict:
    try:
        return {**DEFAULT, **json.loads(CONFIG.read_text())}
    except (OSError, ValueError):
        return dict(DEFAULT)


def _d(x):  # degree trig helpers
    return math.radians(x)


def _fix(a: float, b: float) -> float:
    a = a - b * math.floor(a / b)
    return a + b if a < 0 else a


def julian(y: int, m: int, d: int) -> float:
    if m <= 2:
        y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def sun(jd: float) -> tuple[float, float]:
    """(declination in degrees, equation of time in hours)."""
    D = jd - 2451545.0
    g = _fix(357.529 + 0.98560028 * D, 360); q = _fix(280.459 + 0.98564736 * D, 360)
    L = _fix(q + 1.915 * math.sin(_d(g)) + 0.020 * math.sin(_d(2 * g)), 360)
    e = 23.439 - 0.00000036 * D
    ra = math.degrees(math.atan2(math.cos(_d(e)) * math.sin(_d(L)), math.cos(_d(L)))) / 15
    decl = math.degrees(math.asin(math.sin(_d(e)) * math.sin(_d(L))))
    return decl, q / 15 - _fix(ra, 24)


def times(day: dt.date, cfg: dict | None = None) -> dict[str, dt.datetime]:
    """Local clock times for one day."""
    c = cfg or config()
    lat, lon, tz = c["lat"], c["lon"], c["tz"]
    jd = julian(day.year, day.month, day.day) - lon / (15 * 24)

    def mid(t):
        return _fix(12 - sun(jd + t)[1], 24)

    def angle_time(angle, t, before):
        decl = sun(jd + t)[0]
        x = (-math.sin(_d(angle)) - math.sin(_d(decl)) * math.sin(_d(lat))) / (math.cos(_d(decl)) * math.cos(_d(lat)))
        T = math.degrees(math.acos(max(-1.0, min(1.0, x)))) / 15
        return mid(t) + (-T if before else T)

    def asr_time(t):
        decl = sun(jd + t)[0]
        a = -math.degrees(math.atan(1 / (1 + math.tan(_d(abs(lat - decl))))))
        return angle_time(a, t, False)

    h = {"fajr": 5, "sunrise": 6, "dhuhr": 12, "asr": 13, "maghrib": 18}
    for _ in range(2):                                            # refine with the day fraction of each time
        p = {k: v / 24 for k, v in h.items()}
        h = {"fajr": angle_time(c["fajr_angle"], p["fajr"], True), "sunrise": angle_time(0.833, p["sunrise"], True),
             "dhuhr": mid(p["dhuhr"]), "asr": asr_time(p["asr"]), "maghrib": angle_time(0.833, p["maghrib"], False)}
    out = {k: v + tz - lon / 15 for k, v in h.items()}
    out["dhuhr"] += 1 / 60                                        # a minute after the sun's highest point
    isha = c["isha_minutes"] + (30 if hijri(day)[1] == 9 else 0)  # 120 min in Ramadan
    out["isha"] = out["maghrib"] + isha / 60
    base = dt.datetime.combine(day, dt.time())
    shift = local_offset_hours(day) - tz                          # show the city's times on this PC's clock
    return {k: base + dt.timedelta(minutes=round((v + shift) * 60)) for k, v in out.items()}


def local_offset_hours(day: dt.date) -> float:
    noon = dt.datetime.combine(day, dt.time(12)).astimezone()
    return noon.utcoffset().total_seconds() / 3600


def hijri(day: dt.date) -> tuple[int, int, int]:
    """Tabular Islamic calendar (can be a day off from the sighted calendar). (year, month, day)."""
    jd = int(julian(day.year, day.month, day.day) + 0.5)
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    m = (24 * l) // 709
    return 30 * n + j - 30, m, l - (709 * m) // 24


def next_prayer(now: dt.datetime, cfg: dict | None = None) -> tuple[str, dt.datetime]:
    for day in (now.date(), now.date() + dt.timedelta(days=1)):
        t = times(day, cfg)
        for k in PRAYERS:
            if t[k] > now:
                return k, t[k]
    raise RuntimeError("no prayer found")


def name(key: str, day: dt.date) -> str:
    return "الجمعة" if key == "dhuhr" and day.weekday() == 4 else NAMES[key]
