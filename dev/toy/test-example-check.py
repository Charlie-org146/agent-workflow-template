#!/usr/bin/env python3
# windows: skip
# reads: dev/local/check-example-structure.py skills/workflow-monitoring/templates/structure.txt skills/workflow-monitoring/scripts/mail_html.py
"""hourly-email-match-example: the local structure check (dev/local/check-example-structure.py, never run in CI against the owner's private example) on FIXTURE examples only:
a fixture built from structure.txt passes; a renamed heading, a dropped column and a missing mark each fail; a corrupt or missing fixture fails with a class name; and no output
ever holds a heading or cell of the fixture, nor the path given."""
import os
import re
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, os.path.join(top, "skills", "workflow-monitoring", "scripts"))
import mail_html  # noqa: E402

SCRIPT = os.path.join(top, "dev", "local", "check-example-structure.py")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def fixture(rename=None, drop=None, marks=True):
    st = mail_html.structure()
    h = ["Subject: %s {x}" % st["hourly"]["subject"], "", "%s {headline}" % st["hourly"]["head"], ""]
    for head, cols in [x for x in st["hourly"]["parts"] if x[0] not in st["hourly"].get("extras", [])]:
        h.append((rename if rename and head == rename[0] else head) if not (rename and head == rename[0]) else rename[1])
        h[-1] += "  (note)"
        if cols:
            h += ["| " + " | ".join(c for c in cols if c != drop) + " |", "{each}| {a} |{end}"]
        h.append("")
    p = ["Subject: %s {x}" % st["page"]["subject"], "", "%s {repo} needs a decision" % st["page"]["head"], ""]
    p += ["| %-8s | {%s} |" % (f, f.lower()) for f in st["page"]["fields"]] + [""]
    for head, cols in st["page"]["parts"]:
        p.append(head + " {x}")
        cols and p.append("| " + " | ".join(cols) + " |")
    glyphs = " ".join(st["marks"]["status"]) + " ▓ ░ 🔥 ≈ ❓" if marks else "none"
    return "Header\n\n```text\n" + "\n".join(h) + "\n```\n\n```text\n" + "\n".join(p) + "\n```\n\n" + glyphs + "\n"


with tempfile.TemporaryDirectory() as tmp:
    secret_dir = os.path.join(tmp, "private-folder-name")
    os.makedirs(secret_dir)
    path = os.path.join(secret_dir, "example-zz.txt")

    def run(text=None, raw=None, arg=None, env=None):
        if raw is not None:
            open(path, "wb").write(raw)
        elif text is not None:
            open(path, "w", encoding="utf-8").write(text)
        done = subprocess.run([sys.executable, SCRIPT] + ([arg] if arg is not None else [path]), capture_output=True, text=True, env=dict(os.environ, **(env or {})))
        return done.returncode, done.stdout + done.stderr
    st = mail_html.structure()
    code, out = run(fixture())
    check(code == 0 and out.startswith("OK"), "a fixture example built from structure.txt matches (the five ruled extra sections follow the example's and are not compared)")
    check([h for h, _ in st["hourly"]["parts"]][-5:] == st["hourly"]["extras"] and len(st["hourly"]["extras"]) == 5, "structure.txt lists the five ruled extra sections last, in the ruled order")
    head0 = st["hourly"]["parts"][2][0]
    code, out = run(fixture(rename=(head0, head0.split(" ")[0] + " ZEBRA WORD")))
    check(code == 1 and "heading" in out and "ZEBRA" not in out and head0.split(" ", 1)[1] not in out, "a renamed heading is a difference, reported by position, never by its words")
    drop = st["hourly"]["parts"][1][1][2]
    code, out = run(fixture(drop=drop))
    check(code == 1 and "columns" in out and drop not in out, "a dropped column is a difference, reported by counts, never by its name")
    code, out = run(fixture(marks=False))
    check(code == 1 and "marks" in out, "missing marks are a difference")
    code, out = run(raw=b"\xff\xfe\x00 not utf8")
    check(code == 2 and out.strip().startswith("could not check (") and "utf" not in out.lower().replace("unicodedecodeerror", "") and "example-zz" not in out and "private-folder-name" not in out, "a corrupt example fails with the class name only, no snippet and no path")
    code, out = run(text="one draft only\n```text\nSubject: x\n```\n")
    check(code == 2 and "could not check" in out and "one draft" not in out, "an example with too few drafts fails with the class name only")
    code, out = run(arg=os.path.join(secret_dir, "missing-file.txt"))
    check(code == 2 and "missing-file" not in out and "private-folder-name" not in out, "a missing file never echoes its path")
    code, out = run(arg="--bogus-flag")
    check(code == 2 and "bogus" not in out, "an odd argument never echoes itself")
    code, out = run(text=fixture(), arg="", env={"EXAMPLE_COPY": path})
    check(code == 0, "the path may come from EXAMPLE_COPY, and is stored nowhere")
    src = open(SCRIPT, encoding="utf-8").read()
    check(not re.search(r"[\"'](?:/|~)[A-Za-z]", src) and "expanduser" not in src, "the script holds no absolute or home path literal, so none to the private example")
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
