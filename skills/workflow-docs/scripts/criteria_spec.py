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
    """The owner record check of the old shape: words naming the goal and the ID or page, or a start answer. True when a start answer carries it."""
    words = record(args.owner_record, args.goal or cr.git("branch", "--show-current").replace("loop/", "", 1), key, os.path.basename(rel)[:-3])
    started = not words and cr.deployments.started(cr.git("rev-parse", "--git-common-dir"), args.owner_record)
    words or started or refuse("[REV-RECORD] need an owner record naming the goal and %s or the page" % key)
    return started


def slug_of(cr, args):
    return args.goal or cr.git("branch", "--show-current").replace("loop/", "", 1)


def revise(args, cr, record):
    """The revise path for a spec page; None when no spec page holds the ID."""
    root = cr.git("rev-parse", "--show-toplevel")
    for rel in pages(cr, root):
        lines = open(os.path.join(root, rel), encoding="utf-8").read().split("\n")
        for n, line in enumerate(lines):
            m = ROW.match(line)
            if m and m.group(1) == args.id:
                started = said(cr, record, args, args.id, rel)
                if args.command == "retire":
                    refuse("[REV-NOOP] retire is not for spec pages")
                body = open(args.text_file, encoding="utf-8").read().splitlines() if args.text_file else [args.text]
                if not (body and body[0].strip()) or "\n" in (args.text or ""):
                    refuse("[REV-NOOP] empty text or a line break (use --text-file)")
                if cr.delegated(root, args.owner_record, " ".join(body)) is False:
                    refuse("[REV-RECORD] a delegated record can't revise this: its text or the asking words are in a safety class. Fix: the owner's own words")
                subs = ["  - " + re.sub(r"^\s*-\s*", "", x).strip() for x in body[1:] if x.strip()] if args.text_file else []
                new = "- **%s**%s %s" % (args.id, m.group(2) or "", body[0].strip())
                end = n + 1
                while end < len(lines) and lines[end].startswith("  - "):
                    end += 1
                old = lines[n:end]
                new == line and not subs and len(old) == 1 and refuse("[REV-NOOP] %s already reads so" % args.id)
                started and cr.deployments.start_use(args.owner_record, "revise", args.id, rel, "\n".join([body[0].strip()] + subs), slug_of(cr, args))
                lines[n:end] = [new] + (subs if args.text_file else old[1:])
                started and cr.deployments.log_use(cr.git("rev-parse", "--git-common-dir"), "revise", args.id, args.owner_record)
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
    re.fullmatch(r"[A-Z]{2,5}-\d+", args.id) or refuse("[IDS-SHAPE] %s is not an ID such as ADOPT-9" % args.id)
    if not args.text.strip() or "\n" in args.text:
        refuse("[REV-NOOP] empty text or a line break")
    folder = os.path.join(root, cr.folder_of(root))
    for name in sorted(os.listdir(folder)):  # every page, old shape and spec shape, and a Retired ID
        if name.endswith(".md") and re.search(r"^- (?:\*\*%s\*\*|%s:)" % ((re.escape(args.id),) * 2), open(os.path.join(folder, name), encoding="utf-8").read(), re.M):
            refuse("[IDS-REUSE] %s already exists on %s" % (args.id, name))
    lines = open(path, encoding="utf-8").read().split("\n")
    mine = {ROW.match(x).group(1).rsplit("-", 1)[0] for x in lines if ROW.match(x)}
    args.id.rsplit("-", 1)[0] in mine or refuse("[IDS-PAGE] %s does not belong on %s (its IDs are %s-N)" % (args.id, rel, ", ".join(sorted(mine))))
    started = said(cr, record, args, args.id, rel)
    if cr.delegated(root, args.owner_record, args.text) is False:
        refuse("[REV-RECORD] a delegated record can't add this: its text or the asking words are in a safety class. Fix: the owner's own words")
    head = HEAD[args.section]
    start = lines.index(head) if head in lines else refuse("[REV-ROW] %s has no '%s'" % (rel, head))
    end = start + 1
    for k in range(start + 1, len(lines)):
        if lines[k].startswith("#"):
            break
        end = k + 1 if ROW.match(lines[k]) or (lines[k].startswith("  - ") and end == k) else end  # a row and its sub-bullets
    started and cr.deployments.start_use(args.owner_record, "add", args.id, rel, args.text.strip(), slug_of(cr, args))
    lines.insert(end, "- **%s** (%s) %s" % (args.id, args.tags, args.text.strip()))
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    started and cr.deployments.log_use(cr.git("rev-parse", "--git-common-dir"), "add", args.id, args.owner_record)
    print("ADDED %s to %s (%s)" % (args.id, rel, args.section))
    return 0


def parser(sub, func):
    item = sub.add_parser("add", aliases=["append"])
    item.set_defaults(func=func)
    for flag in ("--owner-record", "--page", "--text"):
        item.add_argument(flag, required=True)
    item.add_argument("--goal", default="")
    item.add_argument("--tags", default="New")
    item.add_argument("--section", choices=sorted(HEAD), default="functional")
    item.add_argument("id")
