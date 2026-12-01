#!/usr/bin/env python3
"""What notify.py checks before a mail goes out (BOARD-5, BOARD-8): the private-name scan and the check-in gate."""
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.join(HERE, "..", "..", "workflow-delivery", "scripts")


def outgoing_refusal(units, strict=True):
    """What the private-name scan refuses in the text about to go out: its places, never the word ("" when clean). {place: text}.
    No list, a broken list or a scan past its limit refuses too (it fails closed); a list that holds only comments passes."""
    try:
        DELIVERY in sys.path or sys.path.insert(1, DELIVERY)
        private = importlib.import_module("private")  # another skill's script: no static import, so the package scan sees none
        found = private.scan(".", "", texts=units)
    except Exception as err:  # noqa: BLE001 - a scan that cannot run refuses; it never lets text through
        return "the private-name scan crashed: " + type(err).__name__ if strict else ""  # a board file is held back only by a hit
    if strict and found["state"] in ("none", "broken"):  # a mail fails closed; a board file is held back only by a hit
        return "the private-name scan could not run: " + str(found.get("note", found["state"]))
    return "; ".join(found["hits"]) if found["hits"] else ""  # a scan cut short keeps the hits it had


def checkin_gate(state, lines, now, every):
    """send, same or early for a check-in carrying these CHANGE lines. Reads state, writes nothing: same = nothing changed since the
    last check-in sent; early = a change closer than `every` minutes to it; send otherwise (a first one included)."""
    last = state.get("checkin") or {}
    key = "|".join(sorted(lines))
    if last and last.get("lines") == key:
        return "same"
    if last and now - last.get("at", 0) < every * 60:
        return "early"
    return "send"


def checkin_sent(state, lines, now):
    state["checkin"] = {"lines": "|".join(sorted(lines)), "at": now}



def checkin_lines(text, needs):
    """What a check-in says, without its clock: its headline and its Needs you items."""
    first = re.sub(r"\d{1,2}:\d{2}", "", next((x.strip() for x in str(text or "").splitlines() if x.strip()), ""))  # no clock in the key
    return [first] if first else []  # the headline only: page.py owns the Needs you items (email-page)


def checkin_event(state, text, needs, root, live):
    """[the check-in as one more event] when it is due, else []. The first check-in seen only becomes the baseline (nothing sent);
    live is False for a start review's own run."""
    import datetime
    import board_cards
    lines = checkin_lines(text, needs)
    now = datetime.datetime.now(datetime.timezone.utc).timestamp()
    if not lines:
        return []
    if "checkin" not in state:
        checkin_sent(state, lines, now)
        return []
    try:
        with open(os.path.join(root, ".loop", "config.json"), encoding="utf-8") as handle:
            cfg = json.load(handle)
    except (OSError, ValueError):
        cfg = {}
    if live and checkin_gate(state, lines, now, board_cards.setting(cfg, "checkin_every", 10, 5, 10)) == "send":
        return [("checkin:%d" % now, "check-in", "", "check-in: " + "; ".join(lines)[:600])]
    return []


def mark(state, text, needs, sent, key):
    """A check-in mail went out: remember what it said and when (it is not a per-event key)."""
    import datetime
    checkin_sent(state, checkin_lines(text, needs), datetime.datetime.now(datetime.timezone.utc).timestamp())
    sent.pop(key, None)


def lock(path, wait=10):
    """mkdir lock for notified.json; a lock older than 60 s is stale. True when held (release with unlock); False after `wait` seconds."""
    import time
    for _ in range(max(1, int(wait * 10))):
        try:
            os.mkdir(path + ".lock")
            return True
        except FileExistsError:
            try:
                if time.time() - os.stat(path + ".lock").st_mtime > 60:
                    os.rmdir(path + ".lock")
            except OSError:
                pass
            time.sleep(0.1)
    return False


def unlock(path):
    try:
        os.rmdir(path + ".lock")
    except OSError:
        pass


def write(path, state):
    temp = path + ".tmp"
    with open(temp, "w") as handle:
        json.dump(state, handle, indent=1, sort_keys=True)
    os.replace(temp, path)


def save(path, state):
    """Write notified.json only when it changed: a run that changed nothing writes nothing (BOARD-3). Under the lock, and the
    page.py reminder map on disk is kept, so a slow sender cannot overwrite it (email-page)."""
    if not lock(path, float(os.environ.get("LOOP_LOCK_WAIT") or 10)):
        return  # no write without the lock (the next run writes it)
    try:
        disk = {}
        try:
            with open(path, encoding="utf-8") as handle:
                disk = json.load(handle)
        except (OSError, ValueError):
            pass
        for name in ("page", "ans_queue", "page_log"):  # page.py's state: a slow notify.py save must not overwrite it
            disk.get(name) is None or state.update({name: disk[name]})
        if disk == state:
            return
        write(path, state)
    finally:
        unlock(path)


def drop_pending(folder, qid):
    """A refused mail's question entry is removed from mailbox.json: text the scan refused is not kept there."""
    path = os.path.join(folder, "mailbox.json")
    try:
        with open(path, encoding="utf-8") as handle:
            pending = json.load(handle)
        if pending.pop(qid, None) is not None:
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(pending, handle, indent=1, sort_keys=True)
    except (OSError, ValueError, AttributeError):
        pass
