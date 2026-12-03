"""What the companion says. Reads the same data TB Home uses and turns *changes* into short speech-bubble lines.

Each poll compares with the last snapshot, so he only speaks when something happened: a Claude session finished,
training finished, a robot appeared or left, a new open model, a hardware warning. Every few minutes, when nothing
else happened, a one-line hardware summary. Read-only: never changes anything on the PC.

Never mentions anything from the advisor's private folders; process names from the stats file are not used.
"""
from __future__ import annotations

import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

TB = Path(os.environ.get("TB_OS_DIR", Path.home() / "tb-os"))      # optional: the TB OS desktop, if installed
for sub in ("home", "claude", "news"):
    if str(TB / sub) not in sys.path:
        sys.path.insert(0, str(TB / sub))

URGENT, NORMAL, CHATTER = 2, 1, 0            # URGENT: walk to your window first
HARDWARE_EVERY = 4 * 60
NEWS_EVERY = 30 * 60
REPEAT_WARNING = 60 * 60


@dataclass(frozen=True)
class Line:
    text: str
    level: int = NORMAL
    kind: str = "info"                       # info | done | warn | robot | news | hardware


def _default_sources() -> dict[str, Callable]:
    """Inside TB OS: everything TB Home knows. Anywhere else: built-in hardware + Claude Code sessions."""
    try:
        return _tb_os_sources()
    except ImportError:
        return _standalone_sources()


def _standalone_sources() -> dict[str, Callable]:
    import json as _json
    import shutil
    import subprocess

    import psutil

    def gpu() -> dict:
        if not shutil.which("nvidia-smi"):
            return {}
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,utilization.gpu,memory.used,memory.total",
                                  "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3).stdout
            t, u, used, total = (float(x) for x in out.splitlines()[0].split(","))
            return {"temp": t, "util": u, "mem_used": used / 1024, "mem_total": total / 1024}
        except (OSError, ValueError, IndexError, subprocess.SubprocessError):
            return {}

    def stats() -> dict:
        m = psutil.virtual_memory()
        return {"cpu": {"util": psutil.cpu_percent()}, "mem": {"used": m.used / 2**30, "total": m.total / 2**30}, "gpu": gpu()}

    def warnings() -> list[str]:
        out = []
        d = psutil.disk_usage(str(Path.home()))
        if d.free / d.total < 0.08:
            out.append(f"Your disk is {d.percent:.0f}% full ({d.free / 2**30:.0f} GB free).")
        if psutil.virtual_memory().percent > 92:
            out.append("Memory is almost full.")
        g = gpu()
        if g.get("temp", 0) >= 85:
            out.append(f"The graphics card is hot ({g['temp']:.0f} °C).")
        return out

    def sessions() -> dict:
        """Claude Code sessions that are running (from Claude Code's own session files)."""
        out = {}
        dirs = {Path(os.environ["CLAUDE_CONFIG_DIR"])} if os.environ.get("CLAUDE_CONFIG_DIR") else set()
        dirs |= {Path.home() / ".claude"}
        for folder in dirs:
            for f in (folder / "sessions").glob("*.json"):
                try:
                    d = _json.loads(f.read_text())
                except (OSError, ValueError):
                    continue
                if isinstance(d.get("pid"), int) and d.get("sessionId") and psutil.pid_exists(d["pid"]):
                    out[d["sessionId"]] = {"name": d.get("name") or Path(d.get("cwd", "?")).name, "status": d.get("status", "idle")}
        return out

    return {"stats": stats, "warnings": warnings, "sessions": sessions}


def _tb_os_sources() -> dict[str, Callable]:
    import health
    import news
    import robots
    import ros_scan
    import tokens
    import training
    import watch

    def ros_machines():
        rows = ros_scan.read_seen()
        nick = robots.nicknames()
        out = {}
        for m in rows or []:
            if m.get("local"):
                continue
            name = nick.get(f"ros:{m['ip']}:{m['domain']}") or ("Jetson (USB)" if m["ip"] == "192.168.55.1" else m["ip"])
            out[f"{m['ip']}:{m['domain']}"] = {"name": name, "domain": m["domain"], "network": m.get("network", "")}
        return out

    def news_with_briefs():
        items = news.load().get("items", [])
        try:
            import brief
            briefs = brief.load()
        except ImportError:
            briefs = {}
        return [dict(i, why=briefs.get(i["url"], {}).get("why", ""), fit=briefs.get(i["url"], {}).get("fit", "")) for i in items]

    return {
        "stats": health.stats,
        "warnings": lambda: health.warnings(health.disks(), health.stats()) + watch.claude_not_saving(),
        "sessions": tokens.running_sessions,
        "jobs": lambda: training.gym_runs() + training.studio_jobs(),
        "robots": ros_machines,
        "news": news_with_briefs,
    }


def hardware_line(s: dict) -> str:
    g, c, m = s.get("gpu", {}), s.get("cpu", {}), s.get("mem", {})
    parts = []
    if g:
        parts.append(f"GPU {g.get('temp', 0):.0f}°C · {g.get('util', 0):.0f}% · {g.get('mem_used', 0):.1f}/{g.get('mem_total', 0):.0f} GB")
    if c:
        parts.append(f"CPU {c.get('util', 0):.0f}%")
    if m:
        parts.append(f"RAM {m.get('used', 0):.0f}/{m.get('total', 0):.0f} GB")
    return " · ".join(parts) or "All quiet."


class Feed:
    def __init__(self, sources: dict[str, Callable] | None = None, now: Callable[[], float] = time.time) -> None:
        self.src = sources or _default_sources()
        self.now = now
        self.first = True
        self.sessions: dict[str, dict] = {}
        self.jobs: dict[str, str] = {}
        self.robots: dict[str, dict] = {}
        self.news_seen = 0.0
        self.warned: dict[str, float] = {}
        self.last_spoke = now()
        self.last_hw = now()
        self.last_news = 0.0
        self.stats: dict = {}
        self.latest_news = ""

    def _get(self, key, default):
        try:
            return self.src[key]()
        except Exception:                                   # one broken source must not silence the rest
            return default

    def poll(self) -> list[Line]:
        t = self.now()
        self.stats = self._get("stats", {}) or {}
        out: list[Line] = []
        out += self._sessions(self._get("sessions", None))
        out += self._jobs(self._get("jobs", None))
        out += self._robots(self._get("robots", None))
        out += self._warnings(self._get("warnings", []), t)
        out += self._news(self._get("news", []), t)
        if self.first:
            self.first = False
            out = [Line("السلام عليكم يا مولاي! حسان حاضر.\nHover me for news, right-click for more.", NORMAL, "info")]
        if out:
            self.last_spoke = t
        elif t - self.last_hw > HARDWARE_EVERY and t - self.last_spoke > 60:
            out = [Line(hardware_line(self._get("stats", {})), CHATTER, "hardware")]
        if any(l.kind == "hardware" for l in out):
            self.last_hw = t
        return out

    # ------------------------------------------------------------------------------------------------ changes
    def _sessions(self, live: dict | None) -> list[Line]:
        if live is None:
            return []
        out = []
        if not self.first:
            for sid, s in live.items():
                old = self.sessions.get(sid)
                if old is None:
                    out.append(Line(f"New Claude session: {s['name']}", NORMAL, "info"))
                elif old["status"] == "busy" and s["status"] != "busy":
                    out.append(Line(f"Claude finished in {s['name']}.", URGENT, "done"))
            for sid, s in self.sessions.items():
                if sid not in live:
                    out.append(Line(f"Claude session closed: {s['name']}", NORMAL, "info"))
        self.sessions = {k: dict(v) for k, v in live.items()}
        return out

    def _jobs(self, jobs: list | None) -> list[Line]:
        if jobs is None:
            return []
        out = []
        now = {j["id"]: j["state"] for j in jobs}
        if not self.first:
            for j in jobs:
                was = self.jobs.get(j["id"])
                what = j.get("robot") or j.get("name", "job")
                if was == "training" and j["state"] != "training":
                    out.append(Line(f"Training {j['state']}: {what}.", URGENT, "done"))
                elif was != "training" and j["state"] == "training":
                    out.append(Line(f"Training started: {what}.", NORMAL, "info"))
        self.jobs = now
        return out

    def _robots(self, seen: dict | None) -> list[Line]:
        if seen is None:
            return []
        out = []
        if not self.first:
            for k, r in seen.items():
                if k not in self.robots:
                    where = f" over {r['network']}" if r.get("network") else ""
                    out.append(Line(f"Robot here: {r['name']} on ROS domain {r['domain']}{where}.", URGENT, "robot"))
            for k, r in self.robots.items():
                if k not in seen:
                    out.append(Line(f"{r['name']} left (domain {r['domain']}).", NORMAL, "robot"))
        self.robots = dict(seen)
        return out

    def _warnings(self, warns: list[str], t: float) -> list[Line]:
        out = []
        for w in warns:
            if t - self.warned.get(w, -1e9) > REPEAT_WARNING:
                self.warned[w] = t
                out.append(Line(w, URGENT, "warn"))
        return out

    def _news(self, items: list[dict], t: float) -> list[Line]:
        if items:
            self.latest_news = items[0].get("title", "")
        fresh = [i for i in items if i.get("first_seen", 0) > self.news_seen]
        newest = max((i.get("first_seen", 0) for i in items), default=self.news_seen)
        if self.first:
            self.news_seen = newest
            return []
        if not fresh or t - self.last_news < NEWS_EVERY:
            return []
        self.news_seen = newest
        self.last_news = t
        best = next((i for i in fresh if i.get("fit") == "high"), fresh[0])   # a great fit for your work first
        more = f" (+{len(fresh) - 1} more on the News page)" if len(fresh) > 1 else ""
        why = f"\nFor you: {best['why']}" if best.get("why") else ""
        return [Line(f"{best.get('kind', 'News')}: {best['title']}{more}{why}", NORMAL, "news")]


    # ------------------------------------------------------------------------------------------------ hover
    def summary(self) -> str:
        """Everything at a glance, for when you hover over him."""
        busy = sum(1 for x in self.sessions.values() if x.get("status") == "busy")
        lines = [hardware_line(self.stats)]
        if self.sessions:
            lines.append(f"Claude: {busy} working, {len(self.sessions) - busy} waiting")
        if "jobs" in self.src:
            training = [j for j, st in self.jobs.items() if st == "training"]
            lines.append(f"Training: {len(training)} running" if training else "Training: nothing running")
        if "robots" in self.src:
            lines.append("Robots: " + (", ".join(f"{r['name']} (d{r['domain']})" for r in self.robots.values())
                                       if self.robots else "none seen"))
        if self.latest_news:
            lines.append("News: " + self.latest_news[:70])
        return "\n".join(lines)
