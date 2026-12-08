"""Hush: a stern owl librarian who keeps you on task. She perches on top of
the window you're using. Open a distracting site in your browser (the list
is in distractions.txt) and she flies to that tab:

  strict mode  - she lands on its close button, pecks it, and the tab closes
  gentle mode  - she sits on the tab and shakes her head at you

Switch between them from her right-click menu (it's remembered).

How it works, and what it doesn't do:
- Only the tab you're looking at is checked, from the browser window's
  title. The title is only compared with the words in distractions.txt; it
  is never saved, logged or sent anywhere.
- She finds where the tab is with Windows' accessibility interface (UI
  Automation, the same thing screen readers use). If that doesn't work she
  aims for the tab strip.
- The tab is closed with Ctrl+W (Ctrl+Shift+T brings it back). She never
  moves or clicks your mouse, and skips it if you're holding a modifier key.
"""
import ctypes
import json
import random
import re
import subprocess
import sys
import threading
from ctypes import wintypes
from pathlib import Path

engine = sys.modules.get("buddyengine") or __import__("buddyengine")

HERE = Path(__file__).resolve().parent
LIST_FILE = HERE / "distractions.txt"
SETTINGS_FILE = HERE / "hush_settings.json"
BROWSERS = {"chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe",
            "vivaldi.exe", "chromium.exe", "arc.exe", "zen.exe", "librewolf.exe",
            "waterfox.exe", "floorp.exe", "thorium.exe", "yandex.exe"}
SKIP_CLASSES = {"progman", "workerw", "shell_traywnd", "shell_secondarytraywnd",
                "windows.ui.core.corewindow", "xamlexplorerhostislandwindow"}

user32 = ctypes.WinDLL("user32")
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.IsIconic.argtypes = [wintypes.HWND]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsZoomed.argtypes = [wintypes.HWND]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetAsyncKeyState.restype = ctypes.c_short
try:
    dwmapi = ctypes.WinDLL("dwmapi")
except OSError:
    dwmapi = None


# ------------------------------------------------------------- settings --
def load_mode():
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8")).get("mode", "strict")
    except (OSError, ValueError):
        return "strict"


def save_mode(mode):
    try:
        SETTINGS_FILE.write_text(json.dumps({"mode": mode}), encoding="utf-8")
    except OSError:
        pass


MODE = {"now": load_mode()}         # "strict" (closes tabs) or "gentle" (disapproves)


# ------------------------------------------------------- the site list --
_list = {"mtime": None, "words": [], "ends": [], "never": []}


def distraction_list():
    """distractions.txt, re-read whenever it changes."""
    try:
        mtime = LIST_FILE.stat().st_mtime
    except OSError:
        return _list
    if mtime != _list["mtime"]:
        words, ends, never, section = [], [], [], "sites"
        for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip().lower()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip()
            elif section == "never":
                never.append(line)
            elif line.startswith("ends:"):
                ends.append(line[5:].strip())
            else:
                words.append(line)
        _list.update(mtime=mtime, words=words, ends=ends, never=never)
    return _list


_BROWSER_TAIL = re.compile(
    r"\s+[-—]\s+(google chrome|microsoft edge|mozilla firefox|firefox|brave|opera|"
    r"vivaldi|chromium|arc|zen browser|librewolf|waterfox|floorp|thorium|yandex)\s*$")
_MORE_TABS = re.compile(r"\s+and \d+ more pages?$")
_PROFILE_TAIL = re.compile(r"\s+[-—]\s+[^-—]{1,40}$")


def page_titles(title):
    """The page's own title from a browser window title, in lower case:
    'Instagram and 2 more pages - Personal - Microsoft Edge' -> 'instagram'.
    Edge may add a profile name, so for Edge both readings are returned."""
    t = title.replace("​", "").strip().lower()
    m = _BROWSER_TAIL.search(t)
    browser = m.group(1) if m else None
    if m:
        t = t[:m.start()]
    pages = [_MORE_TABS.sub("", t).strip()]
    if browser == "microsoft edge" and _PROFILE_TAIL.search(t):
        pages.append(_MORE_TABS.sub("", _PROFILE_TAIL.sub("", t)).strip())
    return pages


def is_distraction(title):
    """Does this browser tab title belong to a distracting site? The title is
    only compared here; it isn't kept."""
    lst = distraction_list()
    pages = page_titles(title)
    if any(n in p for p in pages for n in lst["never"]):
        return False
    if any(p.endswith(e) for p in pages for e in lst["ends"]):
        return True
    return any(site_named(p, lst["words"]) for p in pages)


_SEGMENTS = re.compile(r"\s+[-|•·/:]\s+")


def site_named(page, words):
    """Sites put their own name at the start or the end of the title
    ("(3) Facebook", "r/funny - Reddit"), so only look there: an article
    about Facebook on a news site doesn't count."""
    parts = [p for p in _SEGMENTS.split(page) if p]
    if not parts:
        return False
    first = re.sub(r"^\(\d+\+?\)\s*", "", parts[0])       # "(3) " unread count
    return (engine._title_has(parts[-1], words)
            or any(first == w or first.startswith(w + " ") for w in words))


def browser_tab(hwnd):
    """True if hwnd is a browser window showing a distracting tab."""
    try:
        name, _, cls = engine._window_facts(hwnd)
        if name not in BROWSERS:
            return False
        return is_distraction(engine._window_title(hwnd))
    except Exception:
        return False


# ------------------------------------------------------------- windows --
def window_rect(hwnd):
    """The visible bounds of a window (without Windows' invisible borders)."""
    r = wintypes.RECT()
    if dwmapi is not None and dwmapi.DwmGetWindowAttribute(
            hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) == 0:      # extended frame bounds
        return r.left, r.top, r.right, r.bottom
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def front_window():
    """The window you're using, or None (desktop, minimized...), or
    engine.OURS if it's one of the buddies' own windows."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd or user32.IsIconic(hwnd) or not user32.IsWindowVisible(hwnd):
        return None
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == engine.os.getpid():
        return engine.OURS
    try:
        _, _, cls = engine._window_facts(hwnd)
    except Exception:
        return None
    if cls in SKIP_CLASSES:
        return None
    cloaked = ctypes.c_int(0)
    if dwmapi is not None:
        dwmapi.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
        if cloaked.value:
            return None
    return hwnd


def dpi(buddy):
    return buddy.app.dpi.get(buddy.floor(), 96) / 96


def perch_spot(buddy, hwnd):
    """Where she stands on a window: on its top edge, or (when it's maximized
    and there's no room above) on its title bar. None if she can't."""
    if hwnd is None or engine.fullscreen_monitor(hwnd):
        return None
    l, t, r, b = window_rect(hwnd)
    if r - l < buddy.sw + 80 or b - t < 120:
        return None
    mon = buddy.app.floor_at((l + r) / 2, t)
    if t - buddy.sh >= mon[1]:
        y = t - buddy.sh                                  # on top of the window
    else:                                                 # maximized: on its title bar,
        y = mon[1]                                        # keeping her head on screen
    off = buddy.mem.setdefault("perch_off", random.uniform(0.35, 0.8))
    x = l + off * (r - l - buddy.sw)
    return x, y


def ceiling_spot(buddy):
    """No window to sit on: along the top of the screen (not one that's
    covered by a fullscreen app)."""
    app = buddy.app
    mon = buddy.floor()
    if app.fullscreen is not None and mon == app.fullscreen             and any(m != app.fullscreen for m in app.monitors):
        mon = app.watch_home(app.fullscreen, buddy)
    x = max(mon[0], min(mon[2] - buddy.sw, buddy.x))
    return x, mon[1]


def top_spot(buddy, hwnd):
    """Where she perches: on the window you're using, else the top of the screen."""
    return (perch_spot(buddy, hwnd) if hwnd else None) or ceiling_spot(buddy)


def perch_target(hwnd):
    """The window she should sit on (None = the top of the screen)."""
    return hwnd if hwnd and hwnd is not engine.OURS and not engine.fullscreen_monitor(hwnd) else None


# --------------------------------------------------- finding the tab --
FIND_TAB = r"""
Add-Type -Namespace W -Name D -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);'
[W.D]::SetProcessDpiAwarenessContext([IntPtr](-4)) | Out-Null
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]
$T = [System.Windows.Automation.ControlType]
$walk = [System.Windows.Automation.TreeWalker]::ControlViewWalker
$queue = New-Object System.Collections.Queue
$queue.Enqueue(@($A::FromHandle([IntPtr]HWND), 0))
$seen = 0
while ($queue.Count -gt 0 -and $seen -lt 600) {
  $item = $queue.Dequeue(); $el = $item[0]; $depth = $item[1]; $seen++
  $ct = $el.Current.ControlType
  if ($ct -eq $T::Document) { continue }            # skip the web page itself
  if ($ct -eq $T::TabItem) {
    $sel = $false
    try { $sel = $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Current.IsSelected } catch {}
    if ($sel) { $r = $el.Current.BoundingRectangle; "{0} {1} {2} {3}" -f [int]$r.Left, [int]$r.Top, [int]$r.Right, [int]$r.Bottom; exit }
    continue
  }
  if ($depth -lt 14) {
    $c = $walk.GetFirstChild($el)
    while ($c -ne $null) { $queue.Enqueue(@($c, $depth + 1)); $c = $walk.GetNextSibling($c) }
  }
}
"""


def find_tab(hwnd, out):
    """(left, top, right, bottom) of the selected tab, on screen, into out.
    Runs in the background: it can take a moment."""
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-Command", FIND_TAB.replace("HWND", str(int(hwnd)))],
            capture_output=True, text=True, timeout=6, creationflags=0x08000000)
        nums = [int(v) for v in res.stdout.split()[:4]]
        if len(nums) == 4 and nums[2] > nums[0]:
            out["rect"] = tuple(nums)
    except Exception:
        pass
    out["done"] = True


def close_button_spot(buddy, hwnd, tab):
    """Where she stands to peck the close button: feet on the bottom of the
    tab, beak over its x. Without the tab's position: the tab strip."""
    s = dpi(buddy)
    if tab:
        l, t, r, b = tab
        x, y = r - 16 * s - buddy.sw * 0.5, b - buddy.sh  # the x is at the tab's right end
    else:
        l, t, r, b = window_rect(hwnd)
        x, y = l + 220 * s - buddy.sw / 2, t + 40 * s - buddy.sh
    top = buddy.app.floor_at(x + buddy.sw / 2, y + buddy.sh)[1]
    return x, max(top, y)                                 # (all of her on screen)


def modifiers_held():
    return any(user32.GetAsyncKeyState(k) & 0x8000 for k in (0x10, 0x11, 0x12, 0x5B, 0x5C))


def press_ctrl_w():
    user32.keybd_event(0x11, 0, 0, 0)          # Ctrl down
    user32.keybd_event(0x57, 0, 0, 0)          # W
    user32.keybd_event(0x57, 0, 2, 0)
    user32.keybd_event(0x11, 0, 2, 0)          # Ctrl up


# ------------------------------------------------------------- flying --
def fly_to(buddy, x, y, then, speed=20):
    buddy.drop_social()
    buddy.mem["fly"] = {"x": x, "y": y, "then": then, "speed": speed}
    buddy.set_state("fly", 9999)


def tick_fly(buddy, world):
    f = buddy.mem.get("fly")
    if not f:
        land(buddy)
        return
    dx, dy = f["x"] - buddy.x, f["y"] - buddy.y
    d = (dx * dx + dy * dy) ** 0.5
    if abs(dx) > 2:
        buddy.facing = 1 if dx > 0 else -1
    speed = max(f["speed"], d * 0.2)                # swoops: fast over long distances
    if d <= speed:
        buddy.x, buddy.y = f["x"], f["y"]
        buddy.mem["fly"] = None
        f["then"](buddy)
        return
    buddy.x += dx / d * speed
    buddy.y += dy / d * speed + (0.8 if buddy.tick % 6 < 3 else -0.8)   # flap


def sprite_fly(buddy):
    return "fly1" if (buddy.tick // 3) % 2 == 0 else "fly2"


def land(buddy):
    """She doesn't do floors: back up top."""
    buddy.mem["fly"] = None
    go_perch(buddy, None)


# ------------------------------------------------------------ perching --
def go_perch(buddy, hwnd):
    """Fly up to the window (or, with hwnd None, the top of the screen)."""
    buddy.mem["perch_off"] = random.uniform(0.35, 0.8)
    if hwnd and perch_spot(buddy, hwnd) is None:
        hwnd = None
    buddy.mem["hwnd"] = hwnd
    x, y = top_spot(buddy, hwnd)
    fly_to(buddy, x, y, lambda b: b.set_state("perch", 99999))
    return True


def tick_perch(buddy, world):
    front = front_window()
    if front is engine.OURS:
        return                                      # (our menu is open)
    target = perch_target(front)
    if target and perch_spot(buddy, target) is None:
        target = None
    if target != buddy.mem.get("hwnd"):             # you switched windows: follow
        go_perch(buddy, target)
        return
    buddy.x, buddy.y = top_spot(buddy, target)      # rides along if you move it
    if buddy.tick % 10 == 0 and target and not buddy.mem.get("target")             and not buddy.app.hidden and browser_tab(target):
        notice(buddy, target)                       # (checked twice a second)
        return
    if random.random() < 0.006:                     # looks around the room
        buddy.facing = -buddy.facing
    if random.random() < 0.002:
        buddy.mem["glint"] = 30
        buddy.say("perch", 50)


def sprite_perch(buddy):
    if buddy.mem.get("glint", 0) > 0:
        buddy.mem["glint"] -= 1
        return "stand_b"
    return "blink" if buddy.blinking() else "stand"


# ------------------------------------------------------ distractions --
def notice(buddy, hwnd):
    """A distracting tab in front of you: off she goes."""
    buddy.mem["target"] = hwnd
    buddy.mem["tab"] = tab = {"done": False}
    threading.Thread(target=find_tab, args=(hwnd, tab), daemon=True).start()
    buddy.say("spotted" if MODE["now"] == "strict" else "spotted_gentle", 45)
    buddy.mem["hwnd"] = hwnd
    x, y = close_button_spot(buddy, hwnd, None)
    fly_to(buddy, x, y, wait_for_tab, speed=26)


def wait_for_tab(buddy):
    """Hover by the tab strip until we know exactly where the tab is."""
    buddy.set_state("seek", 30)


def tick_seek(buddy, world):
    tab = buddy.mem.get("tab") or {}
    hwnd = buddy.mem.get("target")
    if not still_distracting(hwnd):
        return stand_down(buddy)
    if tab.get("done") or buddy.timer <= 1:
        x, y = close_button_spot(buddy, hwnd, tab.get("rect"))
        then = start_peck if MODE["now"] == "strict" else start_tsk
        fly_to(buddy, x, y, then, speed=22)


def still_distracting(hwnd):
    return hwnd is not None and user32.GetForegroundWindow() == hwnd and browser_tab(hwnd)


def start_peck(buddy):
    buddy.set_state("peck", 12)


def tick_peck(buddy, world):
    hwnd = buddy.mem.get("target")
    if buddy.timer == 6:                        # beak meets button
        if still_distracting(hwnd) and not modifiers_held() and MODE["now"] == "strict":
            press_ctrl_w()
            buddy.mem["closed"] = buddy.mem.get("closed", 0) + 1
            buddy.spawn("shh")
            buddy.say("closed", 60)
        elif not still_distracting(hwnd):
            buddy.say("good", 45)
    if buddy.timer <= 1:
        stand_down(buddy)


def sprite_peck(buddy):
    return "peck" if 3 <= buddy.timer <= 8 else "stern"


def start_tsk(buddy):
    buddy.set_state("tsk", 9999)
    buddy.say("tsk", 60)


def tick_tsk(buddy, world):
    """Gentle mode: sits on the tab and shakes her head until you leave it."""
    hwnd = buddy.mem.get("target")
    if not still_distracting(hwnd):
        buddy.say("good", 45)
        return stand_down(buddy)
    l, t, r, b = window_rect(hwnd)
    tab = (buddy.mem.get("tab") or {}).get("rect")
    if tab is None or not (l - 5 <= tab[0] <= r + 5 and t - 5 <= tab[1] <= b + 5):
        tab = None                                  # the window moved: fall back
    buddy.x, buddy.y = close_button_spot(buddy, hwnd, tab)
    if random.random() < 0.003:                     # still here? tsk.
        buddy.say("tsk", 60)


def sprite_tsk(buddy):
    t = buddy.tick % 60
    if t < 24:                                      # shake, shake, shake... pause
        return "tsk1" if (t // 4) % 2 == 0 else "tsk2"
    return "shh" if t < 40 else "stern"


def stand_down(buddy):
    buddy.mem["target"] = buddy.mem["tab"] = None
    go_perch(buddy, perch_target(front_window()))


# ------------------------------------------------------------ states --
STATES = {
    "fly": {"weight": 0, "tick": tick_fly, "sprite": sprite_fly, "floats": True},
    "perch": {"weight": 0, "tick": tick_perch, "sprite": sprite_perch, "floats": True},
    "seek": {"weight": 0, "tick": tick_seek, "sprite": lambda b: "stern", "floats": True},
    "peck": {"weight": 0, "tick": tick_peck, "sprite": sprite_peck, "floats": True},
    "tsk": {"weight": 0, "tick": tick_tsk, "sprite": sprite_tsk, "floats": True},
    # petting and tea don't knock her off her perch
    "happy": {"weight": 0, "tick": lambda b, w: back_up(b),
              "sprite": lambda b: "happy_b" if (b.tick // 4) % 2 else "happy", "floats": True},
    "eat": {"weight": 0, "floats": True},          # (she hops down when she's done)
}


def back_up(buddy):
    """After being petted or fed up there, carry on perching."""
    if buddy.timer <= 1 and buddy.mem.get("hwnd") and buddy.y < buddy.floor()[3] - buddy.sh - 4:
        stand_down(buddy)


def setup(buddy):
    buddy.mem.update(hwnd=None, target=None, tab=None, fly=None, closed=0, glint=0)


def on_tick(buddy, world):
    """Never on the floor for long: straight back up top."""
    if world.busy or buddy.state not in ("idle", "walk", "loaf", "watch", "goto", "happy"):
        return False
    if buddy.state == "happy" and buddy.timer > 1:
        return False
    go_perch(buddy, perch_target(front_window()))
    if random.random() < 0.3:
        buddy.say("up", 40)
    return True


def on_event(buddy, event, other=None):
    if event == "fs_flee":                      # a fullscreen app: plans are off
        buddy.mem.update(hwnd=None, target=None, fly=None)
    return False


def on_app_tick(app, ch):
    """Every 2 seconds: is a distracting tab in front?"""
    hush = next((b for b in app.buddies if b.ch is ch and not b.leaving), None)
    if hush is None or app.hidden or hush.state in ("held", "fall", "seek", "peck", "tsk", "perch"):
        return
    if hush.mem.get("target"):
        if hush.state in ("fly", "seek", "peck", "tsk"):
            return
        hush.mem["target"] = None                   # (you grabbed her mid-mission)
    hwnd = front_window()
    if hwnd and hwnd is not engine.OURS and browser_tab(hwnd):
        notice(hush, hwnd)


# --------------------------------------------------------------- menu --
def mode_label(buddy):
    return ("Strict mode: closes tabs (switch to gentle)" if MODE["now"] == "strict"
            else "Gentle mode: just disapproves (switch to strict)")


def toggle_mode(buddy):
    MODE["now"] = "gentle" if MODE["now"] == "strict" else "strict"
    save_mode(MODE["now"])
    buddy.say("mode_" + MODE["now"], 70)


def tally(buddy):
    n = buddy.mem.get("closed", 0)
    buddy.say(f"Tabs closed today: {n}. " + ("Splendid focus." if n == 0 else "Shh. Keep going."), 80)


MENU = [(mode_label, toggle_mode), ("How many tabs did you close?", tally)]
