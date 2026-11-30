#!/usr/bin/env python3
"""Break one rule of the system map goal (v110-system-map-2) in the current checkout, so
`regression.py red ID --break "python3 dev/toy/breaks.py NAME"` can show the row fails without it. usage: breaks.py NAME
One break per test script: render-writes-in-check (sysmap-render), check-page-twice (sysmap-check), marks-read-failure-publishes and
marks-time-counts (sysmap-marks), publish-marks-any-picture (sysmap-publish), marks-start-pr-view (sysmap-noai), prints-scan-result (sysmap-logs)."""
import sys

SM = "skills/workflow-docs/scripts/sysmap.py"
MK = "skills/workflow-docs/scripts/sysmarks.py"
CT = "skills/workflow-docs/scripts/counting.py"
BREAKS = {
    "render-writes-in-check": (SM, "            if not check:\n                _put(os.path.join(root, rel), text)", "            if True:\n                _put(os.path.join(root, rel), text)"),
    "check-page-twice": (SM, "for p, c in seen.items() if c > 1]", "for p, c in seen.items() if c > 99]"),
    "marks-read-failure-publishes": (MK, "    except Down:\n        texts = build(root, m, home, None, [])", "    except Down:\n        texts = build(root, m, home, {}, [])"),
    "marks-time-counts": (MK, "return old if stable(new) == stable(old) else new", "return new"),
    "publish-marks-any-picture": (CT, "        if img in over:", "        if over:"),
    "marks-start-pr-view": (MK, 'tool() + ["pr", "list", "--state", "open",', 'tool() + ["pr", "view", "--state", "open",'),
    "prints-scan-result": (MK, 'seconds(m, "scan_timeout"), top, None, json.dumps(texts))\n', 'seconds(m, "scan_timeout"), top, None, json.dumps(texts))\n    print(done.stdout)\n'),
}


def main(argv):
    if len(argv) != 2 or argv[1] not in BREAKS:
        print(__doc__)
        return 2
    path, old, new = BREAKS[argv[1]]
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read().replace("\r\n", "\n")
    if text.count(old) != 1:
        print("the code to break is not in %s exactly once" % path)
        return 1
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text.replace(old, new))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
