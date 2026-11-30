#!/usr/bin/env python3
"""The system maps (task 18): .loop/system-map.tsv names systems, boxes (a spec page each) and flows; one SVG per system and
a block on Home are generated from it. python3 sysmap.py write|check [root]. Marks (open goals) are added by sysmarks.py."""
import importlib
import os
import re
import sys
import textwrap

MAP = ".loop/system-map.tsv"
MARK = "<!-- workflow-docs sysmap -->"
LEGACY = ("system-design-by-principle.svg", "system-design-by-feature.svg")
NAME = re.compile(r"[a-z0-9-]+$")
OUT = re.compile(r"[a-z0-9-]+\.svg$")
# colours and font copied from dev/system-design.py (deleted by this goal)
LIGHT = ["#3b6fd6", "#d9822b", "#2f8f4a", "#c5483f", "#8a5cd6", "#0f8f9c", "#a8791a", "#cc3f7c"]
DARK = ["#6d9bf0", "#f0a050", "#4fb56c", "#e0736a", "#b08cf0", "#3fc4d2", "#e0b84a", "#f07aa8"]
NS = "http://" + ".".join(("www", "w3", "org")) + "/2000/svg"  # the SVG namespace, built so the package scan reads no host
FONT = "system-ui,-apple-system,Segoe UI,sans-serif"
W, BW, GAP, X0, LH = 920, 196, 14, 70, 14
TEXT = ("Marks show the open pull requests that change a feature and update at the next docs publish after a merge (a merge made by hand "
        "on GitHub publishes later). Goals without a pull request yet are not shown. They depend on the publishing machine's gh login, "
        "private-name list and clock, so two machines can differ with no repository change. A later goal that adds a feature page "
        "or spec page must also edit `.loop/system-map.tsv`. A spec page's box may rest on its own page file alone.")


def norm(text):
    return (text or "").replace("\r\n", "\n").replace("\r", "\n")


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return norm(fh.read())
    except OSError:
        return None


def folder(root):
    try:
        return importlib.import_module("criteria").folder_of(root)
    except SystemExit:
        return "docs/wiki"


def parse(root):
    """The map file as a dict, or None when there is no file; errors list the bad rows."""
    text = read(os.path.join(root, MAP))
    if text is None:
        return None
    m = dict(systems=[], boxes=[], flows=[], paths={}, set={}, errors=[])
    for n, line in enumerate(text.split("\n"), 1):
        f = [c.strip() for c in line.split("\t")]
        if not line.strip() or line.startswith("#"):
            continue
        k, a = f[0], f[1:]
        if k == "system" and len(a) >= 3:
            m["systems"].append((a[0], a[1], a[2], a[3] if len(a) > 3 else ""))
        elif k == "box" and len(a) >= 2:
            m["boxes"].append((a[0], a[1], a[2] if len(a) > 2 else ""))
        elif k == "flow" and len(a) >= 3:
            m["flows"].append((a[0], a[1], a[2], a[3] if len(a) > 3 else ""))
        elif k == "path" and len(a) >= 2:
            m["paths"].setdefault(a[0], []).append(a[1])
        elif k == "setting" and len(a) >= 2:
            m["set"][a[0]] = a[1]
        else:
            m["errors"].append("row %d is not a system, box, flow, path or setting row" % n)
    return m


def pages(root):
    """Every feature page and spec page, each once."""
    out = set()
    try:
        out |= set(importlib.import_module("docs").feature_pages(root))
    except ImportError:
        pass
    d = os.path.join(root, folder(root))
    out |= {n[:-3] for n in os.listdir(d) if n.startswith("spec-") and n.endswith(".md")} if os.path.isdir(d) else set()
    return sorted(out)


def info(root, page):
    text = read(os.path.join(root, folder(root), page + ".md")) or ""
    head = re.match(r"# ([^:\n]+)", text)
    pr = re.search(r"^Principle: (\d+) (.+)$", text, re.M)
    return dict(prefix=page[5:] if page.startswith("spec-") else page, title=head[1].strip() if head else page,
                principle=(int(pr[1]), pr[2].strip()) if pr else None)


def code_paths(root, m, page):
    out = list(m["paths"].get(page, []))
    try:
        out += importlib.import_module("docs").read_map(root).get(page) or []
    except Exception:
        pass
    return out


def lanes(root, m, system):
    """[(lane name, [page])] in order; the principle system reads the lane from each page's Principle line."""
    by_p = next((s[3] == "principle" for s in m["systems"] if s[0] == system), False)
    got = {}
    for s, page, lane in m["boxes"]:
        if s == system:
            key = info(root, page)["principle"] if by_p else lane
            got.setdefault(key, [])
            if page not in got[key]:
                got[key].append(page)
    keys = sorted(got, key=lambda k: (k is None, k)) if by_p else list(got)
    return [("%d %s" % k if by_p and k else (k or "No principle" if by_p else k), got[k]) for k in keys]


def label(root, page, marks):
    i = info(root, page)
    body = textwrap.wrap("%s %s" % (i["prefix"], i["title"]), 26) + [l for t in (marks or {}).get(page, []) for l in textwrap.wrap(t, 26)]
    return body


def md(s):
    return "".join(chr(92) + c if c in "[]()<>&*_`" else c for c in s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def draw(root, m, system, title, marks=None, stamp=""):
    """One system's SVG text: a grid of lanes, at most 4 boxes per row, arrows only through the gutters."""
    where, y, cap = {}, 58, []
    items = []
    for lane, ps in lanes(root, m, system):
        items.append(("h", lane, y))
        y += 30
        for r in range(0, len(ps), 4):
            row = ps[r:r + 4]
            texts = [label(root, p, marks) for p in row]
            h = max(len(t) for t in texts) * LH + 14
            for c, (p, t) in enumerate(zip(row, texts)):
                where[p] = (X0 + c * (BW + GAP), y, h)
                items.append(("b", p, t, X0 + c * (BW + GAP), y, h))
            y += h + 24
    body, k = [], 0
    for it in items:
        if it[0] == "h":
            body.append('<text x="%d" y="%d" class="h">%s</text>' % (X0, it[2] - 6, esc(it[1])))
        else:
            _, p, t, x, yy, h = it
            body.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" class="box"/>' % (x, yy, BW, h))
            body += ['<text x="%d" y="%d" class="s">%s</text>' % (x + 8, yy + 14 + i * LH, esc(l)) for i, l in enumerate(t)]
    for s, a, b, lab in m["flows"]:
        if s != system or a not in where or b not in where:
            continue
        k += 1
        (ax, ay, ah), (bx, by, bh) = where[a], where[b]
        sx, tx, cx = ax + BW // 2, bx + BW // 2, 6 + 5 * (k % 10)
        gy = ay + ah + 8 if by >= ay else ay - 8
        ty = by - 8 if by > ay else (by + bh + 8 if by < ay else ay + ah + 8)
        pts = [(sx, ay + ah if by >= ay else ay), (sx, gy), (cx, gy), (cx, ty), (tx, ty), (tx, by if by > ay else by + bh)]
        if by == ay:
            pts = [(sx, ay + ah), (sx, gy), (tx, gy), (tx, by + bh)]
        body.append('<path d="M%s" class="a" marker-end="url(#ah)"%s/>' % (" L".join("%d %d" % p for p in pts), ' data-flow="%s"' % esc(lab) if lab else ""))
    cap = "Generated from %s. %s" % (MAP, stamp or "Marks are added at the docs publish.")
    h = y + 24
    c = "".join(".c%d{fill:%s}" % (i + 1, v) for i, v in enumerate(LIGHT))
    d = "".join(".c%d{fill:%s}" % (i + 1, v) for i, v in enumerate(DARK))
    head = ('%s\n<svg xmlns="%s" viewBox="0 0 %d %d" width="%d" role="img" aria-label="%s"><title>%s</title>'
            '<style>.t{font:600 15px %s;fill:#1b2430}.h{font:600 11px %s;fill:#566173;letter-spacing:.04em}.s{font:400 11px %s;fill:#27303c}'
            '.x{font:400 10.5px %s;fill:#566173}.bg{fill:#fff}.box{fill:#f3f5f8;stroke:#8a94a3;stroke-width:1.2}.a{stroke:#566173;fill:none;'
            'stroke-width:1.2}%s@media (prefers-color-scheme: dark){.t{fill:#eef2f6}.h,.x{fill:#a3afbf}.s{fill:#e1e7ee}.bg{fill:#12171d}'
            '.box{fill:#1a212a;stroke:#566173}.a{stroke:#a3afbf}%s}</style><defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" '
            'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 z" fill="#566173"/></marker></defs>'
            '<rect class="bg" width="%d" height="%d"/><text x="12" y="22" class="t">%s</text>'
            % (MARK, NS, W, h, W, esc(title), esc(title), FONT, FONT, FONT, FONT, c, d, W, h, esc(title)))
    return head + "".join(body) + '<text x="12" y="%d" class="x">%s</text></svg>\n' % (h - 8, esc(cap))


def home_block(root, m, marks=None, stamp=""):
    out = ["<!-- sysmap:begin -->"]
    for s, f, t, _ in m["systems"]:
        out.append("![%s](%s)\n" % (md(t), f))
    out.append("**Features by system**\n")
    for s, f, t, _ in m["systems"]:
        for lane, ps in lanes(root, m, s):
            out.append("**%s, %s:** %s\n" % (md(s), md(lane), ", ".join("[%s](%s)%s" % (p[5:] if p.startswith("spec-") else p, p, "".join(" (%s)" % md(x) for x in (marks or {}).get(p, []))) for p in ps)))
    out.append(TEXT + "\n" + (stamp + "\n" if stamp else "") + "<!-- sysmap:end -->\n")
    return "\n".join(out)


BLOCK = re.compile(r"<!-- sysmap:begin -->\n.*?<!-- sysmap:end -->\n", re.S)
LEG = re.compile(r"!\[System design, by (?:principle|feature)[^\n]*\n\n?")


def home_text(root, m, text, marks=None, stamp=""):
    block = home_block(root, m, marks, stamp)
    if BLOCK.search(text):
        return BLOCK.sub(lambda _: block, text, 1)
    if LEG.search(text):
        return _swap(text, block)
    head = re.search(r"^## System design\n\n[^\n]*\n\n?", text, re.M)
    return text[:head.end()] + ("\n" if not head[0].endswith("\n\n") else "") + block + "\n" + text[head.end():] if head else text


def _swap(text, block):
    first = LEG.search(text)
    text = LEG.sub("", text)
    return text[:first.start()] + block + "\n" + text[first.start():].lstrip("\n")


def own_files(root, m):
    return [(os.path.join(folder(root), f), draw(root, m, s, t)) for s, f, t, _ in m["systems"]]


def write_home(root, check=False):
    """Write the SVGs and the Home block; returns the stale file names. A repo with no map file is untouched."""
    m = parse(root)
    if m is None or problems_rows(root, m):
        return []
    stale = []
    for rel, text in own_files(root, m):
        if read(os.path.join(root, rel)) != text:
            stale.append(rel)
            if not check:
                _put(os.path.join(root, rel), text)
    home = os.path.join(root, folder(root), "Home.md")
    held = read(home)
    if held is not None:
        fresh = home_text(root, m, held)
        if fresh != held:
            stale.append(os.path.join(folder(root), "Home.md"))
            if not check:
                _put(home, fresh)
    return stale


def _put(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def shipped(root):
    home = read(os.path.join(root, folder(root), "Home.md")) or ""
    if "<!-- sysmap:begin -->" in home:
        return True
    return any(MARK in (read(os.path.join(root, folder(root), f)) or "") for f in LEGACY)


def problems_rows(root, m):
    """Findings about the map file itself and the coverage of the pages (each a plain string)."""
    bad = list(m["errors"])
    for k in ("gh_timeout", "scan_timeout"):
        v = m["set"].get(k, "")
        if not (re.match(r"\d+$", v) and 1 <= int(v) <= 600):
            bad.append("setting %s must be a number from 1 to 600" % k)
    names, outs, known = set(), set(), pages(root)
    for s, f, t, _ in m["systems"]:
        if not NAME.match(s) or s in names:
            bad.append("system %s is not a unique name of [a-z0-9-]" % s)
        if not OUT.match(f) or f in outs:
            bad.append("system %s output %s is not a unique bare name ending .svg" % (s, f))
        held = read(os.path.join(root, folder(root), f))
        if held is not None and MARK not in held and f not in LEGACY:
            bad.append("system %s output %s exists and is not generated" % (s, f))
        names.add(s)
        outs.add(f)
    for s, *_ in m["systems"]:
        seen = {}
        for bs, page, lane in m["boxes"]:
            if bs != s:
                continue
            seen[page] = seen.get(page, 0) + 1
            if page not in known:
                bad.append("system %s has a box for %s, which is not a page" % (s, page))
            elif not page.startswith("spec-") and not code_paths(root, m, page):
                bad.append("%s in system %s has no code path" % (page, s))
            elif any(x.startswith(":") and not x.startswith(":(exclude)") for x in code_paths(root, m, page)):
                bad.append("%s has a path with pathspec magic other than :(exclude)" % page)
            elif next(x for x in m["systems"] if x[0] == s)[3] == "principle" and not info(root, page)["principle"]:
                bad.append("%s has no Principle line" % page)
        bad += ["%s is listed %d times in system %s" % (p, c, s) for p, c in seen.items() if c > 1]
        bad += ["%s is in no box of system %s" % (p, s) for p in known if p not in seen]
    for s, a, b, _ in m["flows"]:
        ends = {x[1] for x in m["boxes"] if x[0] == s}
        if s not in names:
            bad.append("a flow names the system %s, which is not a system" % s)
        elif a == b or a not in ends or b not in ends:
            bad.append("a flow in system %s from %s to %s needs two different boxes of that system" % (s, a, b))
    for page, ps in m["paths"].items():
        bad += ["path row for %s: %s must be a plain forward-slash path" % (page, x) for x in ps if re.search(r"[\\*?\[]|^\./", x)]
    return bad


def problems(root):
    """[(kind, page, detail)] for docs.py check and publish."""
    m = parse(root)
    fix = "Fix: python3 skills/workflow-docs/scripts/sysmap.py write"
    if m is None:
        if shipped(root):
            return [("STALE", MAP, "no map file, but Home or a picture carries one. Fix: restore %s" % MAP)]
        return [("NOTE", MAP, "no map file")] if pages(root) else []
    rows = problems_rows(root, m)
    if rows:
        return [("STALE", MAP, r) for r in rows]
    home = read(os.path.join(root, folder(root), "Home.md"))
    if home is not None and not BLOCK.search(home_text(root, m, home)):
        return [("STALE", "Home.md", "has no System design section to hold the map block")]
    return [("STALE", f, "differs from a fresh render. " + fix) for f in write_home(root, True)]


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help") or argv[1] not in ("write", "check"):
        print(__doc__)
        return 0 if len(argv) > 1 and argv[1] in ("-h", "--help") else 2
    root = os.path.abspath(argv[2]) if len(argv) > 2 else os.getcwd()
    if argv[1] == "check":
        found = problems(root)
        for kind, page, detail in found:
            print("%s %s: %s" % (kind, page, detail))
        return 1 if any(k != "NOTE" for k, *_ in found) else 0
    m = parse(root)
    bad = problems_rows(root, m) if m else ["no %s" % MAP]
    for b in bad:
        print("REFUSED: " + b)
    for rel in [] if bad else write_home(root):
        print("WROTE " + rel)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
