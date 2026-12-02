"""The console-timer health rule (CNSL-10) and its negative control: a unit of its own, imported by rules.py (TD2487). Read-only."""
import datetime
import json
import os
import re

from defects import row


def console_timer(root):
    """CNSL-10: with a console set (.loop/config.json console.file), FAIL when the timer log's newest gate-check line is older than gate_stale (30) minutes."""
    mine = {}
    try:
        mine = json.load(open(os.path.join(root, ".loop", "config.json"))).get("console") or {}
        mine = mine if isinstance(mine, dict) else {}
        name = str(mine.get("file") or "")
        inside = os.path.realpath(os.path.join(root, name)).startswith(os.path.realpath(root) + os.sep)
        lists = json.load(open(os.path.join(root, name))) if name and inside and ".." not in name.split("/") and not os.path.isabs(name) else None
        lists = lists if isinstance(lists, dict) or lists is None else {}
    except (OSError, ValueError, AttributeError):
        return [row("FAIL", "hygiene", "console", "console-timer", "the console's lists file named by console.file cannot be read", "restore it or clear console.file")] if mine.get("file") and isinstance(mine, dict) else []
    try:
        limit = int(mine.get("gate_stale"))
        limit = limit if limit > 0 else 30
    except (TypeError, ValueError, OverflowError):
        limit = 30
    if lists is None:
        return [row("FAIL", "hygiene", "console", "console-timer", "console.file %s is refused: it must be a path inside this repo" % name, "fix console.file or clear it")] if name else []
    try:
        log = os.path.realpath(os.path.join(root, str(lists.get("timer_log") or "-")))
        if os.path.isabs(str(lists.get("timer_log"))) or not log.startswith(os.path.realpath(root) + os.sep):
            raise OSError("timer log outside the repo")
        lines = open(log, errors="replace").read().splitlines()
    except OSError:
        lines = []
    stamps = []
    for m in map(re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d) gate check:").match, lines):
        try:
            if m:
                stamps.append(datetime.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M"))
        except ValueError:
            pass
    secs = (datetime.datetime.now() - max(stamps)).total_seconds() if stamps else None
    age = int(secs // 60) if stamps else None
    if secs is not None and 0 <= secs <= limit * 60:
        return []
    why = "the console's timer log has no gate-check line" if age is None else "the console's newest gate-check stamp is in the future" if age < 0 else "the console's gate check last ran %d min ago (limit %d)" % (age, limit)
    return [row("FAIL", "hygiene", "console", "console-timer", why, "run the console's gate-check routine; see the console's timer log")]


def f_console_timer(root):
    os.makedirs(os.path.join(root, ".loop"), exist_ok=True)
    open(os.path.join(root, ".loop", "config.json"), "w").write('{"console": {"file": ".loop/console.json"}}')
    open(os.path.join(root, ".loop", "console.json"), "w").write('{"timer_log": ".loop/timer-log.txt"}')
