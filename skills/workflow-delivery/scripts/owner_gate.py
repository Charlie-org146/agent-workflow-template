#!/usr/bin/env python3
"""The owner gate dlf runs on a PENDING's text (owner_call, past_act, owner_token; the C947 and C992 safety_named): normalize the text, then ask safety_scan. Moved out of dlf.py unchanged."""
import html
import os
import re
import unicodedata


OWNER = re.compile(r"\b(owners?|you(r(s|self|selves)?)?|user|human)\b", re.I)
PAST = re.compile(r"\bowner (approved|said|decided|confirmed|answered|chose)\b", re.I)
TAIL = {"the", "this", "a", "an", "earlier", "before", "already", "just", "now", "plan", "change", "item", "step", "choice"}


LOOK = {1072: "a", 1077: "e", 1086: "o", 1088: "p", 1089: "c", 1093: "x", 1091: "y", 1110: "i", 1109: "s", 1112: "j", 1231: "l",
        945: "a", 953: "i", 957: "v", 959: "o", 961: "p"}  # Cyrillic and Greek letters that look Latin


def fold(i):
    """The one normalizer (C992): entities, short tags, markdown marks and zero-width characters out, NFKC, lookalikes to Latin."""
    return unicodedata.normalize("NFKC", re.sub(r"</?\w{1,6}>|[*_`\u00ad\u200b-\u200f\u2060\ufeff]", "", html.unescape(i))).translate(LOOK)


FILL = "\u3164\u115f\u1160\u2800\uffa0"  # blank fillers


def has_cf(i):
    """Hold, whatever it hides: any Unicode format character (Cf: zero-width, BOM, bidi, soft hyphen) in the raw text, or, after NFKC, any combining mark (Mn) or blank filler left."""
    return any(unicodedata.category(c) == "Cf" for c in i) or any(unicodedata.category(c) == "Mn" or c in FILL for c in unicodedata.normalize("NFKC", html.unescape(i)))


def past_act(item):
    return bool(PAST.search(item)) and not re.search(r"[;,?]|\b(and|but)\b", item, re.I) and all(w.lower() in TAIL for w in re.findall(r"\w+", PAST.sub(" ", item, count=1)))


def owner_token(g, tok):
    if tok.lower().startswith("--owner"):
        return True
    if re.fullmatch(r"(\w+-)*owners?(-\w+)*-\d+", tok, re.I) and not re.search(r"decid|pick|choos|confirm|call|approve", tok, re.I):
        return any(os.path.isfile(os.path.join(g.root(), ".loop", "goals", n + ".md")) for n in (tok, re.sub(r"^owner-|-\d+$", "", tok, flags=re.I)))
    parts = tok.split("/")
    if len(parts) < 2 or tok.startswith(("/", "./", "../")) or ".." in parts or any(x.lower() in ("owner", "you") for x in parts):
        return False
    try:
        full, base = os.path.realpath(os.path.join(g.root(), *parts)), os.path.realpath(g.root())
        return os.path.isfile(full) and os.path.relpath(full, base).replace(os.sep, "/") == tok
    except (OSError, ValueError):
        return False


def owner_call(g, items):
    for raw in items:
        if has_cf(raw):
            return True
        item = fold(raw)
        if item.rstrip().endswith(":") or re.search(r"\b(below|following)\b", item, re.I):
            return True
        if not past_act(item) and OWNER.search(" ".join(t for t in item.split() if not owner_token(g, t))):
            return True
    return False


def safety_named(items):
    try:
        import safety_scan
        return any(has_cf(r) or safety_scan.text_classes(t) or ".loop" in t.lower() for r, t in ((r, fold(r)) for r in items))
    except Exception:
        return True
