"""MACHINE-5: the memory start line and the swap stop. Free percent decides whether new work starts (memory_start_line, default
25% free); swap percent decides whether a running lane stops (memory_swap_stop, default 95, 95 is inside). A reading is the
lower number of two taken a gap apart (60 s, LOOP_MEMLINE_GAP in a toy), so one swing never holds or stops work. Fakes:
LOOP_FREE_PCT, LOOP_SWAP_PCT. An unreadable number never holds or stops; every failure here fails open."""
import json
import math
import os
import re
import subprocess
import sys
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)
import time

START, STOP = 25, 95
WHY = ""  # the held text of the last room() call
_told = set()


def _say(code, text):
    if (code, text) not in _told:
        _told.add((code, text))
        sys.stderr.write("%s: %s\n" % (code, text))


def gap():
    try:
        return max(float(os.environ.get("LOOP_MEMLINE_GAP", 60)), 0)
    except ValueError:
        return 60.0


def _num(value, low=0, high=100):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if not isinstance(value, bool) and math.isfinite(number) and low <= number <= high else None


def line(cfg):
    """(free minimum, swap stop). memory_start_line is '25% free' (case-free); memory_swap_stop a whole percent."""
    start, stop = START, STOP
    if "memory_start_line" in cfg:
        found = re.match(r"^\s*(\d{1,3})\s*%\s*free\s*$", str(cfg["memory_start_line"]), re.I)
        if found and int(found.group(1)) <= 100:
            start = int(found.group(1))
        else:
            _say("MEMLINE_SETTING", "memory_start_line %r is not like '25%% free'; using %d%% free. Fix: edit it in .loop/config.json" % (cfg["memory_start_line"], START))
    if "memory_swap_stop" in cfg:
        got = _num(str(cfg["memory_swap_stop"]).strip().rstrip("%"))
        if got is not None and got == int(got):
            stop = int(got)
        else:
            _say("MEMLINE_SETTING", "memory_swap_stop %r is not a whole percent 0 to 100; using %d. Fix: edit it in .loop/config.json" % (cfg["memory_swap_stop"], STOP))
    return start, stop


def _run(argv):
    return subprocess.run(argv, capture_output=True, text=True, timeout=5).stdout


def _mb(number, unit):
    return float(number) * (1024 if unit.upper() == "G" else 1)


def parse_mac(pressure, swap):
    """(free percent, swap percent) from `memory_pressure | tail -1` and `sysctl vm.swapusage` text; None for a number that is unreadable."""
    free = re.search(r"free percentage:\s*(\d+)%", pressure)
    used = re.search(r"total = ([\d.]+)([MG]).*?used = ([\d.]+)([MG])", swap)
    total = _mb(used.group(1), used.group(2)) if used else 0
    return (_num(free.group(1)) if free else None,
            _num(100 * _mb(used.group(3), used.group(4)) / total) if used and total > 0 else (0.0 if used else None))


def parse_linux(text):
    info = {k: int(v.split()[0]) for k, v in (l.split(":", 1) for l in text.splitlines() if ":" in l)}
    free = 100.0 * info["MemAvailable"] / info["MemTotal"] if info.get("MemTotal") else None
    swap = 100.0 * (info["SwapTotal"] - info["SwapFree"]) / info["SwapTotal"] if info.get("SwapTotal") else 0.0
    return _num(free), _num(swap)


def read():
    """(free percent, swap percent) now, or (None, None). LOOP_FREE_GB or LOOP_MACHINE (a toy faking memory) means no reading."""
    free, swap = os.environ.get("LOOP_FREE_PCT"), os.environ.get("LOOP_SWAP_PCT")
    if free is not None or swap is not None:
        return _num(free), _num(swap)
    if os.environ.get("LOOP_FREE_GB") or os.environ.get("LOOP_MACHINE"):
        return None, None
    try:
        if sys.platform == "darwin":
            return parse_mac(_run(["memory_pressure"]).strip().splitlines()[-1], _run(["sysctl", "vm.swapusage"]))
        if os.path.exists("/proc/meminfo"):
            return parse_linux(open("/proc/meminfo").read())
        _say("MEMLINE_NO_READING", "no memory reading on this platform; the memory start line and the swap stop are off here")
    except Exception as error:
        _say("MEMLINE_NO_READING", "memory could not be read (%s); nothing is held or stopped. Fix: run memory_pressure and sysctl vm.swapusage by hand" % str(error)[:80])
    return None, None


def _store_path(root):
    try:
        out = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=root, capture_output=True, text=True, timeout=5).stdout.strip()
        return os.path.join(os.path.abspath(os.path.join(root, out)), "loop", "memline.json") if out else None
    except Exception:
        return None


def _load(path):
    try:
        data = json.load(open(path))
        free, swap, at = _num(data.get("free")), _num(data.get("swap")), _num(data.get("at"), 0, 1e12)
        return (free, swap, at) if at is not None and (free is not None or swap is not None) else None
    except Exception:
        return None


def _save(path, fresh, now):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temp = "%s.%d.tmp" % (path, os.getpid())
        with open(temp, "w") as handle:
            json.dump({"free": fresh[0], "swap": fresh[1], "at": now}, handle)
        os.replace(temp, path)
    except Exception:
        _say("MEMLINE_STORE", "the reading could not be stored; each call takes its own readings. Fix: make the git common dir's loop folder writable")


def _lower(one, two):
    """The lower number of two readings, ignoring an unreadable one."""
    got = [x for x in (one, two) if x is not None]
    return min(got) if got else None


def steady(root, wait):
    """(free, swap, paired): the lower numbers of a pair. A stored reading 1 to 3 gaps old is paired with a fresh one. With none:
    wait True sleeps one gap and takes a second; wait False never sleeps, answers the single reading and paired False."""
    fresh = read()
    if fresh == (None, None):
        return None, None, False
    path, now, step = _store_path(root), time.time(), gap()
    old = _load(path) if path else None
    age = now - old[2] if old else None
    if old and age >= step and age <= 3 * step + 1e-9:
        path and _save(path, fresh, now)
        return _lower(old[0], fresh[0]), _lower(old[1], fresh[1]), True
    if wait:
        time.sleep(step)
        second = read()
        path and _save(path, second, time.time())
        return _lower(fresh[0], second[0]), _lower(fresh[1], second[1]), True
    if path and (not old or age >= step):
        _save(path, fresh, now)
    return fresh[0], fresh[1], False


def text(free, start, kind=""):
    return "memory start line: %d%% free (%s; starts at %d%% free; setting memory_start_line)" % (free, kind or "held", start)


def hold(root, cfg, wait=False):
    """'' or why no new work starts: the paired free percent is under the start line. Swap never holds a start."""
    try:
        free, _, paired = steady(root, wait)
        start = line(cfg)[0]
        return text(free, start) if paired and free is not None and free < start else ""
    except Exception:
        return ""


def show(root, cfg):
    """The board's text: the held text, or '(one reading; the watch round decides)' for one reading that breaches, else ''."""
    try:
        free, _, paired = steady(root, False)
        start = line(cfg)[0]
        if free is None or free >= start:
            return ""
        return text(free, start) if paired else "memory start line: %d%% free (one reading; the watch round decides)" % free
    except Exception:
        return ""


def room(root, cfg, fallback, wait=False):
    """Goals memory lets start: 0 when held, None (any number) when the line is on and a reading exists, else the GB count."""
    global WHY
    WHY = ""
    try:
        free, _, paired = steady(root, wait)
        if free is None:
            return fallback()
        WHY = text(free, line(cfg)[0]) if paired and free < line(cfg)[0] else ""
        return 0 if WHY else None
    except Exception:
        return fallback()


def swap_stop(root, cfg):
    """'' or the stop text: swap is over memory_swap_stop on one fresh reading AND on a second after one gap (the lower of two)."""
    try:
        stop = line(cfg)[1]
        first = read()[1]
        if first is None or first <= stop:
            return ""
        time.sleep(gap())
        second = read()[1]
        lowest = _lower(first, second)
        return "swap at %d%% (stop at %d%%)" % (math.ceil(lowest), stop) if second is not None and lowest > stop else ""
    except Exception:
        return ""


def lane_gate(root, cfg):
    """Why a lane about to run rows waits: the held start line, or swap over the stop."""
    return hold(root, cfg, True) or swap_stop(root, cfg)


def wait_memory(root, free_gb, slots, lanes):
    """A lane about to run rows waits while free memory is under min_free_memory_gb (default 3, 0 is off) or the memory start
    line or swap stop hold it; a running lane is stopped only by lanestop. Waits are logged in <git common dir>/loop/
    memory-waits.log; past 4x the limit it exits 6 (EXIT_ENV)."""
    cfg = {}
    try:
        cfg = json.load(open(os.path.join(root, ".loop", "config.json")))
        need = cfg.get("min_free_memory_gb", 3)
    except (OSError, ValueError, AttributeError):
        need = 3
    need = need if isinstance(need, (int, float)) and not isinstance(need, bool) and need > 0 else 0
    began, told = time.time(), 0.0
    cap = float(os.environ.get("LOOP_MEMORY_WAIT_SECONDS") or 4 * slots.time_limit(root)[0])
    while True:
        free = free_gb()
        why = lane_gate(root, cfg)
        gb = need and free is not None and free < need
        if not gb and not why:
            return
        if time.time() - told > 300:
            told = time.time()
            said = "LANE_MEMORY: %s; waiting" % (why or "%.1f GB free, min_free_memory_gb is %g" % (free, need))
            print(said, flush=True)
            try:
                with open(os.path.join(os.path.abspath(os.path.join(root, (lanes.git(root, "rev-parse", "--git-common-dir") or "").strip())), "loop", "memory-waits.log"), "a") as log:
                    log.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), said))
            except OSError:
                pass
        if time.time() - began > cap:
            slots.note("MEMORY_WAIT: waited %ds for memory (%s); nothing ran, no try used. Fix: run it again when memory frees" % (
                time.time() - began, why or "%.1f GB free, min_free_memory_gb %g" % (free, need)))
            sys.exit(slots.EXIT_ENV)
        time.sleep(min(slots.POLL * 5, max(cap / 4, 0.05)))
