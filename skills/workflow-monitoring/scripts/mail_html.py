"""The attached HTML page of each email: real tables whose section headings and columns come from templates/structure.txt; every value is escaped, no script, no link."""
import html
import html.parser
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STRUCTURE = os.path.join(HERE, "..", "templates", "structure.txt")
STYLE = "body{font-family:sans-serif;max-width:900px;margin:1em auto}table{border-collapse:collapse;margin:.5em 0}td,th{border:1px solid #bbb;padding:2px 6px;text-align:left;font-size:14px}pre{white-space:pre-wrap}"
MAX_BYTES = 262144
esc = lambda v: html.escape(str(v), quote=True)


def structure(path=None):
    """{email: {"head": str, "subject": str, "parts": [(heading, columns or None)], "fields": [...]}} from structure.txt; the marks block under "marks"."""
    out, cur = {}, None
    with open(path or STRUCTURE, encoding="utf-8") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            if line.startswith("["):
                cur = out.setdefault(line.strip("[]"), {"parts": []})
                continue
            key, _, value = line.partition(": ")
            if key in ("section", "extra"):
                cur["parts"].append((value, None))
                key == "extra" and cur.setdefault("extras", []).append(value)
            elif key == "columns":
                cur["parts"][-1] = (cur["parts"][-1][0], [c.strip() for c in value.split("|")])
            else:
                cur[key] = [c.strip() for c in value.split("|")] if "|" in value else value
    return out


def table(cols, rows):
    head = "".join("<th>%s</th>" % esc(c) for c in cols)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(v) for v in row) for row in rows) or "<tr><td colspan=\"%d\">—</td></tr>" % len(cols)
    return "<table><tr>%s</tr>%s</table>" % (head, body)


def hourly(model, parts):
    out = ["<h1>%s %s</h1><p>Mac: %s</p>" % (esc(parts["head"]), esc(model["head"]), esc(model["mach"]))]
    for heading, cols in parts["parts"]:
        out.append("<h2>%s</h2>" % esc(heading))
        key = heading.split(" ", 1)[1]
        out += ["<p>%s</p>" % esc(e) for e in (model.get("errs") or {}).get(key, [])]  # a source that did not read, by name
        if key == "CRITICAL PATH":
            out.append("<pre>%s</pre>" % esc("\n".join(model["critical"])))
        elif key == "WHAT BLOCKS WHAT":
            out.append("<pre>%s</pre>" % esc("\n".join(model["tree"])))
        elif key == "NEEDS YOU":
            out.append(table(cols, [(n["rank"], n["decision"], n["repo"], n["blocks"], "⏱️ " + n["waited"]) for n in model["needs"]]) + ("<p>... %d more in the owner items</p>" % model.get("needs_more") if model.get("needs_more") else ""))
        elif key == "TASKS":
            for rel in model["releases"]:
                out.append("<h3>%s · %s</h3>" % (esc(rel["rel"]), esc(rel["bar"])))
                out.append(table(cols, [(t["rank"], t["name"], t["what"], t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"]) for t in rel["rows"]]) + ("<p>... %d more</p>" % rel.get("more") if rel.get("more") else ""))
                out.append("<p>✅ %d done: %s</p>" % (len(rel["done"]), esc(", ".join(rel["done"]))) if rel["done"] else "")
        elif key == "GOALS":
            out.append(table(cols, [(g["st"], g["goal"], g["repo"], g["mw"], g["step"], g["bar"], g["eta"], g["by"]) for g in model["goals"]]) + ("<p>... %d more</p>" % model.get("n_more") if model.get("n_more") else ""))
            out += ["<p>%s</p>" % esc(x) for x in (["not running: " + ", ".join(model["idle"])] if model.get("idle") else []) + [model.get("note") or ""] if x]
        elif key == "MERGED TODAY":
            out.append(table(cols, [(m["pr"], m["goal"], m["repo"]) for m in model["merged"]]) + ("<p>... %d more</p>" % model.get("merged_more") if model.get("merged_more") else ""))
        elif key == "UNKNOWN RIGHT NOW":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(u) for u in model["unknown"]))
        elif key == "TODAY YOU ASKED FOR":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(u) for u in model["asked"]))
        elif key == "MISSED AND SLIPPED":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(u) for u in (["No email went for %d hour(s)." % model["missed"]] if model.get("missed") else []) + model["slipped"]))
        elif key == "LATER (v1.2.0)":
            out.append(table(cols, [(t["rank"], t["name"], t["what"], t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"]) for t in model["later"]]) + ("<p>... %d more</p>" % model.get("later_more") if model.get("later_more") else ""))
        elif key == "NO TASK NUMBER YET":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(u) for u in model["untasked"]))
        elif key == "RELEASES AND COMING UP":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(u) for u in model["rel_lines"] + model["coming"]))
    out.append("<p>— %s operation · next hourly at %s</p>" % (esc(model["repo"]), esc(model["next"])))
    return out


def page(model, parts):
    out = ["<h1>%s %s needs a decision</h1>" % (esc(parts["head"]), esc(model["repo"]))]
    out.append(table(["Field", "Value"], list(zip(parts["fields"], model["fields"]))))
    for heading, cols in parts["parts"]:
        text = {"📝": model["background"], "❓": model["question"], "👉": "Type in the operation session: " + model["type"]}.get(heading, "")
        out.append("<h2>%s</h2><p>%s</p>" % (esc(heading), esc(text)))
        out.append(table(cols, [(n, t, r) for n, t, r in model["options"]]) if cols else "")
    out.append("<p>— reply to this mail, or answer in the session<br>Question id: %s</p>" % esc(model["qid"]))
    return out


def render(kind, model, path=None):
    """The full HTML page of the `hourly` or `page` email from its model."""
    parts = structure(path)[kind]
    body = (hourly if kind == "hourly" else page)(model, parts)
    page_html = "<!doctype html><html><head><meta charset=\"utf-8\"><title>%s</title><style>%s</style></head><body>%s</body></html>" % (esc(parts["head"]), STYLE, "".join(body))
    if len(page_html.encode("utf-8")) <= MAX_BYTES:
        return page_html
    cut = page_html.encode("utf-8")[:MAX_BYTES - 200].decode("utf-8", "ignore")
    end = max(cut.rfind(c) + len(c) for c in ("</tr>", "</li>", "</p>", "</pre>", "</h2>", "</h3>"))
    tail = []

    class Open(html.parser.HTMLParser):
        def handle_starttag(self, tag, attrs):
            tag in ("meta", "br") or tail.append(tag)

        def handle_endtag(self, tag):
            tag in tail and tail.__delitem__(len(tail) - 1 - tail[::-1].index(tag))
    Open().feed(cut[:end])
    dropped = page_html.count("</tr>") + page_html.count("</li>") - cut[:end].count("</tr>") - cut[:end].count("</li>")
    return cut[:end] + "".join("</%s>" % t for t in reversed(tail) if t not in ("html", "body")) + "<p>... %d more rows are cut at 256 KB</p></body></html>" % dropped
