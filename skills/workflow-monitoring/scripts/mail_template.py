"""Email templates: one text file per email under templates/, holding the order, headings and labels; code fills `{{slot}}` bodies in one pass."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SLOT = re.compile(r"\{\{(\w+)\}\}")


class Refused(Exception):
    """The template and the code disagree: the email is held, never sent half-made."""


def folder(test=None):
    return (os.environ.get("LOOP_TEMPLATES") if test else None) or os.path.join(HERE, "..", "templates")


def load(name, test=None):
    try:
        with open(os.path.join(folder(test), name + ".txt"), encoding="utf-8") as handle:
            return handle.read()
    except (OSError, ValueError):
        raise Refused("template %s is missing or unreadable" % name)


def render(name, slots, test=None, text=None):
    """The template with each slot replaced by its body (str). A line that is only a slot with an empty body disappears. Count slots
    (n_*) the template leaves out are fine; a body slot it leaves out would vanish, so that is refused, as is a slot the code never gave."""
    text = load(name, test) if text is None else text
    named = set(SLOT.findall(text))
    unknown = sorted(named - set(slots))
    if unknown:
        raise Refused("template %s names a slot the code does not fill: %s" % (name, unknown[0]))
    lost = sorted(k for k, v in slots.items() if not k.startswith("n_") and v and k not in named)
    if lost:
        raise Refused("template %s leaves out the section %s" % (name, lost[0]))
    out = []
    for line in text.split("\n"):
        only = SLOT.fullmatch(line)
        if only and not slots[only.group(1)]:
            continue
        out.append(SLOT.sub(lambda m: str(slots[m.group(1)]), line))  # one pass, a function: a body is never rescanned and `\` means nothing
    return "\n".join(out)


def label(name, slot, test=None):
    """The template line holding `slot` with its text before the slot (a heading or label), for wrapping to its width."""
    for line in load(name, test).split("\n"):
        if "{{%s}}" % slot in line:
            return line.split("{{")[0]
    raise Refused("template %s has no slot %s" % (name, slot))


def fit(name, slot, text, wrap):
    """`text` wrapped as the template line of `slot` would carry it: the label before the slot sets the hanging indent, the label itself stays in the template."""
    mark = label(name, slot).strip()
    rows = wrap(mark, text)
    rows[0] = rows[0][len(mark):].lstrip(" ")
    return "\n".join(rows)
