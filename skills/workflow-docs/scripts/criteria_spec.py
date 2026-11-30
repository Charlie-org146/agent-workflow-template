"""criteria.py revise and add on the spec-page shape (v110-tool-gaps, C362): '- **ID** (tags) text' under '### Functional requirements' or '### Non-functional requirements', no Revisions table and no Reviewed mark. The owner record is checked the same way as on the old shape. Moved out of milestones.py to keep it under package.py's cap."""
import os
import re

ROW = re.compile(r"^- \*\*([A-Z]{2,5}-\d+)\*\*( \([^)]*\))? (\S.*)$")
HEAD = {"functional": "### Functional requirements", "non-functional": "### Non-functional requirements"}


def pages(cr, root):
    folder = cr.folder_of(root)
    return [os.path.join(folder, n) for n in sorted(os.listdir(os.path.join(root, folder))) if re.match(r"spec-[A-Za-z]+\.md$", n)] if os.path.isdir(os.path.join(root, folder)) else []


def refuse(msg):
    import sys
    sys.exit("REFUSED: " + msg)


def said(cr, record, args, key, rel):
    words = record(args.owner_record, args.goal or cr.git("branch", "--show-current").replace("loop/", "", 1), key, os.path.basename(rel)[:-3])
    words or refuse("[REV-RECORD] need an owner record naming the goal and %s or the page" % key)


def revise(args, cr, record):
    """The revise path for a spec page; None when no spec page holds the ID."""
    root = cr.git("rev-parse", "--show-toplevel")
    for rel in pages(cr, root):
        lines = open(os.path.join(root, rel), encoding="utf-8").read().split("\n")
        for n, line in enumerate(lines):
            m = ROW.match(line)
            if m and m.group(1) == args.id:
                said(cr, record, args, args.id, rel)
                if args.command == "retire" or not args.text.strip() or "\n" in args.text:
                    refuse("[REV-NOOP] a spec page row is revised with --text on one line; retire is not for spec pages")
                new = "- **%s**%s %s" % (args.id, m.group(2) or "", args.text.strip())
                new == line and refuse("[REV-NOOP] %s already reads so" % args.id)
                lines[n] = new
                open(os.path.join(root, rel), "w", encoding="utf-8").write("\n".join(lines))
                print("REVISED %s on %s (spec page)" % (args.id, rel))
                return 0
    return None


def add(args, cr, record):
    """A new requirement row at the end of a spec page's Functional or Non-functional section."""
    root = cr.git("rev-parse", "--show-toplevel")
    rel = os.path.join(cr.folder_of(root), "spec-%s.md" % args.page)
    path = os.path.join(root, rel)
    os.path.exists(path) or refuse("[REV-ROW] no spec page " + rel)
    for other in pages(cr, root):
        re.search(r"^- \*\*%s\*\*" % re.escape(args.id), open(os.path.join(root, other), encoding="utf-8").read(), re.M) and refuse("[IDS-REUSE] %s already exists" % args.id)
    said(cr, record, args, args.id, rel)
    lines = open(path, encoding="utf-8").read().split("\n")
    head = HEAD[args.section]
    start = lines.index(head) if head in lines else refuse("[REV-ROW] %s has no '%s'" % (rel, head))
    end = start + 1
    for k in range(start + 1, len(lines)):
        if lines[k].startswith("#"):
            break
        end = k + 1 if ROW.match(lines[k]) else end
    lines.insert(end, "- **%s** (%s) %s" % (args.id, args.tags, args.text.strip()))
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    print("ADDED %s to %s (%s)" % (args.id, rel, args.section))
    return 0


def parser(sub, func):
    item = sub.add_parser("add")
    item.set_defaults(func=func)
    for flag in ("--owner-record", "--page", "--text"):
        item.add_argument(flag, required=True)
    item.add_argument("--goal", default="")
    item.add_argument("--tags", default="New")
    item.add_argument("--section", choices=sorted(HEAD), default="functional")
    item.add_argument("id")
