# حسان · Hassan — a pixel desktop companion

**Hassan is a little man from the south of Yemen who lives on your desktop.**
You are the king (مولاي); he is your herald, soldier, friend and army leader.

He walks along your screens and climbs your windows. He tells you what your PC is doing, reminds you of prayer
times and dhikr, and rests in his mountain camp with his camel and falcon when you're away. Hit him too much
and he takes revenge, but everything he "destroys" is only a picture.

Works on **Linux (X11)** and **Windows 10/11**. Written in Python with PyQt5. Light: about 1–2 % of one CPU core.

<p align="center"><img src="docs/images/walk.gif" alt="Hassan walking" width="760"></p>

---

## What he does

### Royal deliveries
When something happens (a Claude Code session finishes, the disk is almost full, the GPU is hot), he disappears
in a puff of smoke. He comes back in his court bisht, announces **«مولاي، هناك تحديث جديد!»**, and hands you a
sealed scroll.

<p align="center"><img src="docs/images/delivery.gif" alt="Royal delivery" width="560"></p>

### Hover over him
**«أمرك يا مولاي»**, then everything at a glance: GPU, CPU, RAM, Claude sessions, next prayer. He holds out his
hand to shake yours.

<p align="center"><img src="docs/images/hover.gif" alt="Hover" width="420"></p>

### Climb windows and ride them
He walks to a window, **climbs** its side, and walks along the top. Move the window and he rides it:
«هوووه!». On a maximized window he **hangs from the title bar** and swings. Close the window under him:
«وين راح الشباك؟!». Wave your mouse near him up there: «لا تهزني!».

### Throw him
Drag him up and let go: real physics, bounces off the screen edges. From high up the **TB drone** or his
**falcon** often catches him. Otherwise he crashes on his back. Either way: **«كبيرة عليك ياغالي!»**

<p align="center"><img src="docs/images/throw.gif" alt="Throw and drone rescue" width="560"></p>

### Hit him (please don't… or do)
| Clicks | Result |
|---|---|
| 3 fast | He covers his head: «آخ!» «يا ساتر!» |
| 7 fast | Knocked down with stars: **«ماتعدي لك ياغاااالي.. أوريك!»** |
| again | **«والله لارجع حقي!»**: an RPG, a rocket at your pointer, a cracked screen |
| again | **«الفزعة يا قبيلة!!»**: his clan raids your desktop shouting **«نحنا اصل العرب وللاااااك»** |

<p align="center">
  <img src="docs/images/hit.gif" alt="Knocked down" width="380">
  <img src="docs/images/rpg.gif" alt="RPG" width="380">
</p>
<p align="center"><img src="docs/images/raid.gif" alt="Clan raid" width="560"></p>

> **Nothing is real.** The crack, the explosion and the raid are drawn over your screen; the raid uses a
> screenshot. No window, icon or file is touched. One click puts everything back.

### When you're away: خيمة حسان
After 5 minutes with no mouse or keyboard, the screen dims. Hassan sits in front of his black tent in the Yemeni
terraced mountains, sipping coffee by the fire, with his camel and his hooded falcon. When you come back he tells
you what happened while you were gone.

<p align="center"><img src="docs/images/camp.gif" alt="Hassan's camp" width="760"></p>

### Prayer, adhkar and dhikr
- **Prayer times** are calculated on your PC; nothing is sent online. You get a reminder 10 minutes before, then
  the adhan announcement in his white thobe.
- **أذكار الصباح والمساء:** after Fajr and after Asr he offers the adhkar. Click him to read them one by one
  (Ayat al-Kursi, the Quls, sayyid al-istighfar, …).
- **Dhikr:** every 20 minutes he holds his misbaha: سبحان الله وبحمده، سبحان الله العظيم …

<p align="center">
  <img src="docs/images/adhan.png" alt="Adhan" width="300">
  <img src="docs/images/dhikr.png" alt="Dhikr" width="300">
</p>
<p align="center"><img src="docs/images/adhkar.png" alt="Adhkar" width="420"></p>

His clothes and poses:

<p align="center"><img src="docs/images/outfits.png" alt="Outfits"></p>
<p align="center"><img src="docs/images/poses.png" alt="Poses"></p>

---

## Install

You need **Python 3.10+**.

### Windows 10 / 11

1. Install Python from [python.org](https://www.python.org/downloads/). Tick **"Add python.exe to PATH"**.
2. Download this repo: **Code → Download ZIP**, and unzip it (or use `git clone`).
3. Open **PowerShell** in the folder and run:
   ```powershell
   pip install -r requirements.txt
   python install.py
   ```
   Hassan appears and will start by himself every time you log in.
   To stop that: `python install.py --remove`.

To just try him without autostart: `pythonw companion.py`.

### Linux (X11: KDE, GNOME on Xorg, XFCE, …)

```bash
git clone https://github.com/mosfs/hassan-companion.git
cd hassan-companion
sudo apt install python3-pyqt5 python3-pil python3-psutil xdotool x11-utils wmctrl   # Debian/Ubuntu
python3 install.py            # starts him now and at every login
```

Or with pip: `pip install -r requirements.txt`. To stop autostart: `python3 install.py --remove`.

> Wayland isn't supported yet: he needs X11 to see your windows. On Ubuntu choose "Ubuntu on Xorg" at the login
> screen.

---

## How to use him

| You do | He does |
|---|---|
| Hover over him | Status at a glance, handshake |
| Click once | Opens your chosen app (`click_command`), otherwise shows the status |
| Drag | Picks him up. Throw him! |
| Click fast many times | See "Hit him" above |
| Right-click | Menu: quiet mode, morning/evening adhkar, today's prayer times, hide for 1 hour, quit |
| Leave the PC 5 min | The camp |

Full guide: **[USER_GUIDE.md](USER_GUIDE.md)**.

## Settings

The settings folder is `%APPDATA%\hassan\` on Windows and `~/.config/hassan/` on Linux.

`companion.json`:
```json
{"scale": 2, "quiet": false, "away_minutes": 5, "dhikr_minutes": 20, "click_command": "notepad.exe"}
```

`prayer.json`. The default is Makkah; set your city. Times always show on your PC's clock.
```json
{"city": "Kuala Lumpur", "lat": 3.139, "lon": 101.687, "tz": 8, "fajr_angle": 18.5, "isha_minutes": 90}
```
More examples: Sana'a `{"city":"صنعاء","lat":15.369,"lon":44.191,"tz":3}`,
Aden `{"city":"عدن","lat":12.785,"lon":45.018,"tz":3}`,
Riyadh `{"city":"الرياض","lat":24.713,"lon":46.675,"tz":3}`.

## What he can see

He only **reads** a few things:
- your CPU, RAM, disk and NVIDIA GPU (if `nvidia-smi` is installed);
- the list of Claude Code sessions (`~/.claude/sessions`);
- your open windows' positions (to climb them);
- how long since you last touched the mouse or keyboard.

Nothing is sent anywhere, and he never changes, closes or deletes anything.

## Files

| File | |
|---|---|
| `companion.py` | The app: behaviour, mouse, bubbles, prayer and adhkar flow |
| `desktop.py` | Linux and Windows specifics (active window, idle time, window list) |
| `pixel2d.py` | All pixel art, drawn in code: walk cycle, poses, outfits, drone, rocket |
| `feed.py` | What he tells you about (hardware, Claude sessions; more inside TB OS) |
| `camp.py` / `clan.py` / `effects.py` | Away camp / clan raid / RPG and cracked glass |
| `prayer.py` / `adhkar.py` | Offline prayer times and Hijri date / adhkar texts |
| `install.py` | Autostart on Linux and Windows |
| `docs/make_images.py`, `docs/make_gifs.py` | Rebuild the pictures in this README |
| `experiments/` | Early 3D and voxel versions (not used) |

Tests: `pip install pytest && python -m pytest -q`

## Notes

- Windows support is new. If something looks wrong (for example window positions on high-DPI screens), please open
  an issue with a screenshot.
- Part of the TB OS desktop. Inside TB OS he also reports training jobs, ROS 2 robots and news.

## Licence

MIT. See [LICENSE](LICENSE).
