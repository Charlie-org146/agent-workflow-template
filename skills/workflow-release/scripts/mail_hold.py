#!/usr/bin/env python3
"""The report mail of review.py goes through the same private-name scan as the page and hourly mail: held(subject, text) is "" when it may
go, else the one fixed line to print. It fails closed: a hit, a scan that cannot run, a gate that does not load and an odd answer all hold.
The line names the units (subject, body) and never the matched word, a path, a variable or an exception text."""
import importlib.util
import os
import re

GATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, "workflow-monitoring", "scripts", "notify_gate.py")
PLACE = re.compile(r"\b(subject|body|page):\d+ matches list line")
TAIL = ("Nothing was mailed. The report file (its path is on the PROMOTED line above) holds the same text, and any release created from it is "
        "already public unless the gh step failed (see the PROMOTED line): check the report file and the release notes")
HIT = "EMAIL held, not mailed: the private-name scan refused the report at %s. " + TAIL + ", and edit the release notes if the report holds a private name."
COULD = "EMAIL held, not mailed: the private-name scan could not run (check the private-names list first). " + TAIL + "."


def held(subject, text):
    try:
        spec = importlib.util.spec_from_file_location("mail_hold_gate", GATE)
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        answer = gate.outgoing_refusal({"subject": subject, "body": text, "page": "<pre>%s</pre>" % text.replace("<", "&lt;")})
    except Exception:  # noqa: BLE001 - any failure holds; no exception text is kept
        return COULD
    if answer == "":
        return ""
    if not isinstance(answer, str):
        return COULD
    places = {"body" if p == "page" else p for p in PLACE.findall(answer)}
    return HIT % ", ".join(p for p in ("subject", "body") if p in places) if places else COULD


if __name__ == "__main__":
    print(__doc__)
