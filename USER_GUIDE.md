# دليل حسان — Hassan user guide

Hassan (حسان) is the pixel man who lives at the bottom of your screens. This guide covers everything he does
and how to control it.

---

## 1. Everyday

- He **walks** anywhere along the bottom of both screens. Where the dock is, he walks on top of its icons.
- Now and then he stops, breathes, **waves**, or has a **tea break** with steam rising from his glass
  («شاهي عدني.. أحلى شي»).
- When a Claude session or a training job finishes, he **dances**: «خلصت المهمة يا مولاي!».
- When a **fullscreen** app is in front (a video, a game, a simulator), he hides until it's gone.

### Climbing windows

- Sometimes he walks to a window and **climbs its side** («خليني أطلع أشوف!»).
- On a window with room above it, he **stands on the top edge** and walks along it. **Move the window and he
  rides it** («هوووه!»).
- On a maximized window (no room above) he **hangs from the title bar** and swings.
- After a while he jumps down («هووووب!»), and his falcon often catches him. Click him while he's up there and he
  lets go.
- If the window is closed or minimized under him, he falls: «وين راح الشباك؟!».
- Wave the mouse near him while he's up there and he wobbles: «لا تهزني!».
- If he falls past another window, he can land on top of it.
- Sometimes his **falcon flies him up** to a window top: «يا صقري، طيرني فوق!».
- When news arrives while he's up there, he comes down first to deliver it.

## 2. Updates: royal deliveries

When something changes, he delivers it like a court herald:

1. A puff of smoke, and he changes clothes:
   - **Herald**: white thobe with a black-and-gold bisht. Used for finished work, news and general updates.
   - **Commander**: khaki and olive with gold. Used for robots and warnings.
2. He announces «مولاي، هناك تحديث جديد!» (or «يا طويل العمر، عندي لك خبر!»).
3. He holds out a **sealed scroll**, and the update appears in a gold bubble.
4. Another puff, and he's back in his own clothes.

![Delivery](docs/images/delivery.png)

**Important** updates make him walk over to the window you're using first. These are: Claude finished, training
finished, a robot arrived, and warnings.

What he tells you about:

| Kind | Examples |
|---|---|
| Claude | New session, session closed, «Claude finished in my-robot.» |
| Training | Training started, training finished (TB Gym and Fine-Tune Studio) |
| Robots | «Robot here: Jetson (USB) on ROS domain 61», and when it leaves |
| News | One new open model or project, at most every 30 minutes |
| Warnings | Disk almost full, hot graphics card, memory full, a Claude session not saving history (repeated at most once an hour) |
| Hardware | When nothing else happened for 4 minutes: «GPU 33°C · 16% · 14.4/16 GB · CPU 7% · RAM 53/125 GB» (plain bubble, no costume) |

## 3. Mouse

| You do | He does |
|---|---|
| **Hover** over him | «أمرك يا مولاي», then everything at a glance (hardware, Claude, training, robots, latest news, next prayer). He holds out his hand. |
| **One click** | Opens the app you set in `click_command` («حاضر يا مولاي!»); inside TB OS, TB Home. Otherwise he shows the status. |
| **Drag** him | «نزلني! نزلني!». He's lifted with his arms up. |
| **Throw** him (drag and let go while moving) | He flies, bounces off the screen edges and falls. From high up, the **TB drone** (rope) or his **falcon** (by the shoulders) often catches him and lands him gently; otherwise he crashes on his back with stars. Either way: «كبيرة عليك ياغالي!» |
| **Right-click** | A menu: Open TB Home, Quiet mode, أذكار الصباح, أذكار المساء, مواقيت الصلاة اليوم, Hide for 1 hour, Quit |

![Hover](docs/images/hover.png)

## 4. If you hit him (the fun part)

Each stage only happens if you keep clicking him fast:

1. **3 fast clicks**: he shakes and covers his head: «آخ!», «يا ساتر!», «يا مولاي ليش؟!».
2. **7 fast clicks**: knocked flat with dizzy stars. He gets up: **«ماتعدي لك ياغاااالي.. أوريك!»**
3. **Hit him again within 40 s**: **«والله لارجع حقي!»**. He shoulders an **RPG**, fires a rocket at your mouse
   pointer, there's an explosion, and your screen **cracks**. The cracks fade after about 5 seconds.
   Afterwards: «خالصين يا غالي.» or «هاه؟ مين اللي بدأ؟».
4. **Hit him again within 60 s**: **«الفزعة يا قبيلة!!»**. His clan of seven drops in:
   - When the first one lands, they all shout **«نحنا اصل العرب وللاااااك»**.
   - They leap from spot to spot all over your screens like it's a real place, and kick pieces of the screen
     (icons, chats, windows, the dock) flying. The pieces pile up at the bottom, leaving scorched holes.
   - After 18 seconds, or **as soon as you click anywhere**, every piece flies back and the clan leaves:
     «رجعناها لك يا مولاي.. بس لا تعيدها!».

> **Nothing is real.** The cracks, the explosion and the raid are pictures drawn over your screen; the raid uses
> a screenshot. No window, icon, file or chat is touched. While a raid runs a line at the top says so, and one
> click puts it all back.

## 5. When you're away: خيمة حسان

After **5 minutes** with no mouse or keyboard:

- All screens dim a little, and a pixel scene rises along the bottom of the screen he's on: Yemeni terraced
  coffee mountains at dusk, a tower house on a far peak, a crescent moon, twinkling stars and shooting stars.
- Hassan sits **big** on a rug in front of his **black goat-hair tent** (red-and-white sadu band). He sips coffee
  from his finjan next to a crackling **fire** and a brass **dallah**.
- His **camel** sits by him, chewing and blinking. His hooded **falcon** sits on its perch and sometimes flies a
  loop over the mountains.
- Now and then he speaks: «الجمل يسأل: متى يرجع الملك؟», «هذي القهوة الخامسة.. لا تقول لأحد», or a dhikr. If
  news comes in, he says «وصلت 3 أخبار وأنت غايب يا مولاي».
- **When you come back**, any mouse move or key fades the scene out. He hands you a scroll: «وأنت غايب يا مولاي:»,
  listing everything that came in.

![Camp](docs/images/camp.png)

Clicks always go to your windows while the camp shows. It doesn't start while a fullscreen video plays.
To change the time, set `"away_minutes"` (see section 9).

## 6. Prayer times

Calculated on this PC, with nothing sent online. Default: **Kuala Lumpur, Umm al-Qura** (Fajr 18.5°, Isha 90 min
after Maghrib, 120 min in Ramadan, standard Asr). On Fridays the noon prayer is called **الجمعة**.

| When | What he does |
|---|---|
| 10 minutes before | Walks to your window: «يا مولاي، باقي 10 دقائق على صلاة العصر» |
| At the time | Changes into the white thobe, raises his hands (takbir): «حان الآن موعد أذان العصر — الله أكبر، الله أكبر». Click him to close it. |
| Fullscreen app open | A quiet desktop notification instead |
| You're away | Nothing (nobody to tell) |

![Adhan](docs/images/adhan.png)

- **Hover** shows the next prayer.
- **Right-click → مواقيت الصلاة اليوم** shows today's times and the Hijri date. The Hijri date is calculated, so
  it can be a day off from the sighted moon.

## 7. Adhkar and dhikr

**Morning and evening adhkar.** After Fajr (until 11:00) he offers **أذكار الصباح**. After Asr (until Isha) he
offers **أذكار المساء**. Click him to read them together, one per click:

- Ayat al-Kursi, the three Quls (×3), أصبحنا/أمسينا, sayyid al-istighfar, حسبي الله (×7), سبحان الله وبحمده
  (×100), the salawat (×10) and more. Each one shows how many times to say it.
- At the end: «تقبل الله منا ومنك يا مولاي».
- While reading, clicks only turn the page. He won't react as if hit, and he can't be dragged.
- You can open them any time from the right-click menu.

![Adhkar](docs/images/adhkar.png)

**Dhikr.** Every 20 minutes, when he's calm, he holds his **misbaha** (the beads move) and says a dhikr in a
green bubble. He goes through the whole list before repeating any. On Fridays the salawat comes more often.
Dhikr never appears during the funny moments, and nothing funny is ever mixed with it.

![Dhikr](docs/images/dhikr.png)

## 8. Quiet and hiding

- **Quiet mode** (right-click): only important things (Claude or training finished, robots, warnings, prayer).
- **Hide for 1 hour** (right-click): he disappears and comes back by himself.
- **Quit** (right-click): he stops until the next login. Start him again with `python companion.py`
  (`pythonw companion.py` on Windows).
- **Not at login**: `python install.py --remove`.

## 9. Settings

Settings folder: `%APPDATA%\hassan\` on Windows, `~/.config/hassan/` on Linux (`~/.config/tb-os/` inside TB OS).

`companion.json`

| Key | Default | Meaning |
|---|---|---|
| `scale` | 2 | His size (3 = bigger, 1 = tiny) |
| `quiet` | false | Quiet mode (also in the right-click menu) |
| `away_minutes` | 5 | Minutes without input before the camp |
| `dhikr_minutes` | 20 | Minutes between dhikr reminders |
| `click_command` | (none) | Program to open on one click, e.g. `"notepad.exe"` or `["firefox", "https://example.com"]` |

`prayer.json` (default: Makkah): `city`, `lat`, `lon`, `tz` (hours from UTC), `fajr_angle`, `isha_minutes`.
Examples: Sana'a `{"city":"صنعاء","lat":15.369,"lon":44.191,"tz":3}`,
Aden `{"city":"عدن","lat":12.785,"lon":45.018,"tz":3}`.

Restart him after changing these (right-click → Quit, then start him again).

## 10. Problems

| Problem | Fix |
|---|---|
| He doesn't appear | Start him from his folder: `python companion.py`. Errors show in that terminal. |
| Two Hassans | Impossible by design (a lock file). If one looks frozen, quit it (right-click → Quit, or Task Manager / `pkill -f companion.py`) and start again. |
| He never climbs (Linux) | Install `wmctrl` and `xdotool`; Wayland isn't supported (use an X11 session). |
| He walks over the dock icons | The dock is re-checked every 30 s; wait, or restart him after moving the dock. |
| Prayer times are a few minutes off from your mosque | Your mosque may use another method or add a safety margin. Adjust `fajr_angle` / `isha_minutes`, or switch city coordinates. |
| Arabic shows as boxes | Linux: `sudo apt install fonts-noto-core`. Windows has Arabic fonts built in. |
