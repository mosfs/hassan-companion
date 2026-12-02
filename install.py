"""Start Hassan automatically when you log in (Linux or Windows), or stop doing that.

    python install.py            add Hassan to startup and start him now
    python install.py --remove   remove him from startup
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE / "companion.py"


def windows_startup() -> Path:
    return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup/Hassan.vbs"


def linux_startup() -> Path:
    return Path.home() / ".config/autostart/hassan.desktop"


def pythonw() -> str:
    """On Windows use pythonw.exe so no black console window appears."""
    exe = Path(sys.executable)
    w = exe.with_name("pythonw.exe")
    return str(w if w.exists() else exe)


def add() -> Path:
    if sys.platform.startswith("win"):
        f = windows_startup()
        f.write_text(f'CreateObject("WScript.Shell").Run """{pythonw()}"" ""{APP}""", 0, False\n', encoding="utf-8")
        subprocess.Popen([pythonw(), str(APP)], creationflags=0x00000008)
    else:
        f = linux_startup(); f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("[Desktop Entry]\nType=Application\nName=Hassan\nComment=Desktop companion\n"
                     f"Exec={sys.executable} {APP}\nX-GNOME-Autostart-Delay=20\n")
        subprocess.Popen([sys.executable, str(APP)], start_new_session=True)
    return f


def remove() -> None:
    f = windows_startup() if sys.platform.startswith("win") else linux_startup()
    if f.exists():
        f.unlink()
        print("Removed", f)
    else:
        print("Hassan was not in startup.")


if __name__ == "__main__":
    if "--remove" in sys.argv:
        remove()
    else:
        print("Hassan will start at login:", add())
