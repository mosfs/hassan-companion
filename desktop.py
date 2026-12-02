"""Everything Hassan needs from the operating system, for Linux (X11) and Windows.

  active_window() -> (x, y, w, h, fullscreen) | None   the window you are using
  idle_seconds()  -> float                              time since your last mouse/keyboard input
  dock_tops()     -> [(x0, x1, top)]                    a dock he should stand on top of (Linux Latte dock)
  windows()       -> [(id, x, y, w, h)]                 visible normal windows, topmost first (he climbs them)
  notify(title, text)                                   a small desktop notification
  config_dir()    -> Path                               where settings live
  open_command(cmd)                                     start a program without waiting
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

WINDOWS = sys.platform.startswith("win")


def config_dir() -> Path:
    """%APPDATA%\\hassan on Windows; ~/.config/hassan on Linux (~/.config/tb-os inside TB OS)."""
    if WINDOWS:
        return Path(os.environ.get("APPDATA", Path.home())) / "hassan"
    tb = Path.home() / ".config/tb-os"
    return tb if (tb / "companion.json").exists() or (Path.home() / "tb-os").is_dir() else Path.home() / ".config/hassan"


def run(argv: list[str], timeout: float = 1.0) -> str:
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def open_command(cmd: str | list[str]) -> None:
    try:
        if WINDOWS:
            subprocess.Popen(cmd, shell=isinstance(cmd, str), creationflags=0x00000008)   # DETACHED_PROCESS
        else:
            subprocess.Popen(cmd, shell=isinstance(cmd, str), start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


# ------------------------------------------------------------------------------------------ Windows
if WINDOWS:
    import ctypes
    from ctypes import wintypes as wt

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32

    class _MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wt.DWORD), ("rcMonitor", wt.RECT), ("rcWork", wt.RECT), ("dwFlags", wt.DWORD)]

    class _LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wt.UINT), ("dwTime", wt.DWORD)]

    def active_window():
        h = _user32.GetForegroundWindow()
        if not h:
            return None
        cls = ctypes.create_unicode_buffer(256)
        _user32.GetClassNameW(h, cls, 256)
        r = wt.RECT()
        if not _user32.GetWindowRect(h, ctypes.byref(r)):
            return None
        mi = _MONITORINFO(); mi.cbSize = ctypes.sizeof(mi)
        _user32.GetMonitorInfoW(_user32.MonitorFromWindow(h, 2), ctypes.byref(mi))
        m = mi.rcMonitor
        desktop = cls.value in ("Progman", "WorkerW", "Shell_TrayWnd")       # the desktop itself is not "fullscreen"
        full = not desktop and r.left <= m.left and r.top <= m.top and r.right >= m.right and r.bottom >= m.bottom
        return r.left, r.top, r.right - r.left, r.bottom - r.top, full

    def idle_seconds() -> float:
        li = _LASTINPUTINFO(); li.cbSize = ctypes.sizeof(li)
        if not _user32.GetLastInputInfo(ctypes.byref(li)):
            return 0.0
        return max(0.0, (_kernel32.GetTickCount() - li.dwTime) / 1000)

    def dock_tops() -> list[tuple[int, int, int]]:
        return []                                   # the Windows taskbar is already outside the usable screen area

    _dwm = ctypes.windll.dwmapi

    def windows() -> list[tuple[int, int, int, int, int]]:
        """Visible, normal, not minimized windows of other programs, topmost first (EnumWindows is in Z order)."""
        me, out = os.getpid(), []

        @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
        def each(h, _):
            if not _user32.IsWindowVisible(h) or _user32.IsIconic(h) or not _user32.GetWindowTextLengthW(h):
                return True
            if _user32.GetWindowLongW(h, -20) & 0x80:                     # WS_EX_TOOLWINDOW
                return True
            cloaked = wt.DWORD()
            _dwm.DwmGetWindowAttribute(h, 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked))   # DWMWA_CLOAKED
            if cloaked.value:
                return True
            pid = wt.DWORD(); _user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == me:
                return True
            r = wt.RECT()
            if _dwm.DwmGetWindowAttribute(h, 9, ctypes.byref(r), ctypes.sizeof(r)):            # DWMWA_EXTENDED_FRAME_BOUNDS
                _user32.GetWindowRect(h, ctypes.byref(r))
            if r.right - r.left > 150 and r.bottom - r.top > 100:
                out.append((int(h), r.left, r.top, r.right - r.left, r.bottom - r.top))
            return True

        _user32.EnumWindows(each, 0)
        return out

    def notify(title: str, text: str) -> None:
        pass                                        # Hassan himself is the notification on Windows

# ------------------------------------------------------------------------------------------ Linux (X11)
else:
    def active_window():
        if not shutil.which("xdotool"):
            return None
        wid = run(["xdotool", "getactivewindow"]).strip()
        if not wid:
            return None
        g = dict(l.split("=", 1) for l in run(["xdotool", "getwindowgeometry", "--shell", wid]).split() if "=" in l)
        full = "_NET_WM_STATE_FULLSCREEN" in run(["xprop", "-id", wid, "_NET_WM_STATE"])
        try:
            return int(g["X"]), int(g["Y"]), int(g["WIDTH"]), int(g["HEIGHT"]), full
        except (KeyError, ValueError):
            return None

    def idle_seconds() -> float:
        out = run(["qdbus", "org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver.GetSessionIdleTime"])
        if out.strip().isdigit():
            return int(out.strip()) / 1000                                  # KDE: milliseconds
        out = run(["xprintidle"])
        return int(out.strip()) / 1000 if out.strip().isdigit() else 0.0

    def dock_tops() -> list[tuple[int, int, int]]:
        """Latte dock draws a thin strip under its icons: stand on top of the icons across its width."""
        out = []
        for pid in run(["pgrep", "-x", "latte-dock"]).split():
            for wid in run(["xdotool", "search", "--pid", pid], 2).split():
                g = dict(l.split("=", 1) for l in run(["xdotool", "getwindowgeometry", "--shell", wid]).split() if "=" in l)
                try:
                    x, y, w, h = int(g["X"]), int(g["Y"]), int(g["WIDTH"]), int(g["HEIGHT"])
                except (KeyError, ValueError):
                    continue
                if h <= 10 and w > 150 and y > 300:
                    out.append((x - 10, x + w + 10, y - 58))
        return out

    def windows() -> list[tuple[int, int, int, int, int]]:
        """Visible normal windows on this desktop (outer frame incl. title bar), topmost first."""
        if not shutil.which("wmctrl"):
            return []
        cur = next((l.split()[0] for l in run(["wmctrl", "-d"]).splitlines() if " * " in l), "0")
        stack = run(["xprop", "-root", "_NET_CLIENT_LIST_STACKING"]).split("#")[-1].replace(",", " ").split()
        order = {int(w, 16): i for i, w in enumerate(stack)}
        shown = {int(w) for w in run(["xdotool", "search", "--onlyvisible", "--name", "."], 2).split()}
        me, out = os.getpid(), []
        for line in run(["wmctrl", "-lGp"]).splitlines():
            f = line.split(None, 8)
            if len(f) < 8 or f[1] != cur:                                   # other desktop, or sticky (panels)
                continue
            wid, pid, x, y, w, h = int(f[0], 16), int(f[2]), *map(int, f[3:7])
            if pid == me or wid not in shown or w < 150 or h < 100:
                continue
            out.append((wid, x, y, w, h))
        return sorted(out, key=lambda r: -order.get(r[0], -1))

    def notify(title: str, text: str) -> None:
        if shutil.which("notify-send"):
            open_command(["notify-send", "-a", title, "-i", "appointment-soon", text])
