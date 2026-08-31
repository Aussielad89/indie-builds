"""
DOM extractor: turn pasted component HTML into a compact structural outline
the generator LLM can reason about (tag tree, classes, key text, rough layout).
No browser/headless needed — pure HTMLParser.
"""

from html.parser import HTMLParser


VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}


class _Outline(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = [{"tag": "root", "children": []}]
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            self._add({"tag": tag, "attrs": dict(attrs), "text": "", "children": None})
            return
        node = {"tag": tag, "attrs": dict(attrs), "text": "", "children": []}
        self.stack[-1]["children"].append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        if len(self.stack) > 1 and self.stack[-1]["tag"] == tag:
            self.stack.pop()

    def handle_data(self, data):
        t = data.strip()
        if t and self.stack[-1].get("children") is not None:
            self.stack[-1]["text"] = (self.stack[-1]["text"] + " " + t).strip()

    def _add(self, node):
        self.stack[-1]["children"].append(node)


def _summary(node, depth=0, max_depth=6, max_children=25):
    if depth > max_depth:
        return ""
    tag = node.get("tag", "?")
    if tag == "root":
        out = []
        for c in node["children"][:max_children]:
            out.append(_summary(c, depth, max_depth, max_children))
        return "\n".join(out)
    cls = node.get("attrs", {}).get("class", "")
    id_ = node.get("attrs", {}).get("id", "")
    txt = node.get("text", "")
    txt = (txt[:60] + "…") if len(txt) > 60 else txt
    label = tag
    if id_:
        label += f"#{id_}"
    if cls:
        label += "." + ".".join(cls.split())
    line = "  " * depth + f"<{label}>"
    if txt:
        line += f"  «{txt}»"
    children = node.get("children") or []
    if children:
        line += "\n" + "\n".join(_summary(c, depth + 1, max_depth, max_children) for c in children[:max_children])
    return line


def extract_outline(html: str) -> str:
    """Return a compact DOM outline string from pasted HTML."""
    if not html or not html.strip():
        return ""
    p = _Outline()
    try:
        p.feed(html)
    except Exception:
        pass
    return _summary(p.stack[0]).strip()
