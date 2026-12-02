"""Prayer times for Kuala Lumpur, Umm al-Qura, checked against published times (within 3 minutes)."""
import datetime as dt

import prayer

KL = {"city": "Kuala Lumpur", "lat": 3.139, "lon": 101.687, "tz": 8.0, "fajr_angle": 18.5, "isha_minutes": 90}


def mins(t: dt.datetime) -> int:
    return t.hour * 60 + t.minute


def close(t: dt.datetime, hhmm: str, tol: int = 3) -> bool:
    h, m = map(int, hhmm.split(":"))
    return abs(mins(t) - (h * 60 + m)) <= tol


def test_kuala_lumpur_2_december(monkeypatch):
    monkeypatch.setattr(prayer, "local_offset_hours", lambda day: 8.0)
    t = prayer.times(dt.date(2026, 12, 2), KL)
    # sunrise / noon / sunset for KL in early December: ~07:04, ~13:02, ~19:01
    assert close(t["sunrise"], "07:04", 4)
    assert close(t["dhuhr"], "13:02", 3)
    assert close(t["maghrib"], "19:01", 4)
    assert t["fajr"] < t["sunrise"] < t["dhuhr"] < t["asr"] < t["maghrib"] < t["isha"]
    assert (t["isha"] - t["maghrib"]) == dt.timedelta(minutes=90)
    assert close(t["asr"], "16:25", 5)


def test_ramadan_isha_is_two_hours(monkeypatch):
    monkeypatch.setattr(prayer, "local_offset_hours", lambda day: 8.0)
    day = next(dt.date(2027, 1, 1) + dt.timedelta(days=i) for i in range(400)
               if prayer.hijri(dt.date(2027, 1, 1) + dt.timedelta(days=i))[1] == 9)
    t = prayer.times(day, KL)
    assert (t["isha"] - t["maghrib"]) == dt.timedelta(minutes=120)


def test_hijri_known_date():
    assert prayer.hijri(dt.date(2025, 3, 1))[1:] in ((9, 1), (8, 30), (9, 2))   # 1 Ramadan 1446 ~ 1 Mar 2025


def test_next_prayer_rolls_to_tomorrow(monkeypatch):
    monkeypatch.setattr(prayer, "local_offset_hours", lambda day: 8.0)
    k, t = prayer.next_prayer(dt.datetime(2026, 12, 2, 23, 30), KL)
    assert k == "fajr" and t.date() == dt.date(2026, 12, 3)


def test_friday_name():
    assert prayer.name("dhuhr", dt.date(2026, 12, 4)) == "الجمعة"
    assert prayer.name("asr", dt.date(2026, 12, 4)) == "العصر"


def test_times_follow_this_pcs_clock(monkeypatch):
    monkeypatch.setattr(prayer, "local_offset_hours", lambda day: 3.0)      # a PC on Makkah time
    t = prayer.times(dt.date(2026, 12, 2), KL)                               # Kuala Lumpur is 5 h ahead
    assert close(t["maghrib"], "14:01", 4)
