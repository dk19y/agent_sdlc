"""Translate the collection's Markdown into native headings, paragraphs, lists and table rows."""
import hashlib
import re
from collections import Counter

from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode

# A vault link: [[NOTE]] or [[NOTE|words]]. A note with a page of its own stays a link; any other becomes its words.
WIKILINK = re.compile(r"\[\[([^\]|\\]+)(?:\\?\|([^\]]*))?\]\]")


def outline(path, source, titles, page_id):
    """Keep literal examples intact. Give a section and its descendants independent identities."""
    tree = SyntaxTreeNode(MarkdownIt("commonmark").enable("table").parse(source))
    roots = []
    sections = [(0, {"children": roots, "id": page_id})]
    occurrences = Counter()
    pages = {p.stem: title for p, title in titles.items() if p.suffix == ".md"}

    def words(node):
        if node.type == "link":
            href = node.attrs["href"]
            target = (path.parent / href).resolve()
            if target in titles:
                return "[[" + titles[target] + "]]"
            label = "".join(words(c) for c in node.children)
            return href if label == href else f"{label} ({href})"
        if node.type in ("softbreak", "hardbreak"):
            return "\n"
        if node.children:
            return "".join(words(c) for c in node.children)
        if node.type == "text":
            return WIKILINK.sub(lambda m: "[[" + pages[m[1]] + "]]" if m[1] in pages else m[2] or m[1], node.content)
        return node.content

    def inline(node):
        return words(node.children[0])

    def add(parent, text, key=None):
        identity = parent["id"] + "\0" + (key or text)
        occurrences[identity] += 1
        digest = hashlib.sha256(f"{identity}\0{occurrences[identity]}".encode()).hexdigest()[:20]
        item = {"id": "doc-" + digest, "text": text, "children": []}
        parent["children"].append(item)
        return item

    def body(node, parent):
        if node.type == "paragraph":
            add(parent, inline(node))
        elif node.type == "blockquote":
            for child in node.children:
                body(child, parent)
        elif node.type == "fence":
            start, end = node.map
            add(parent, "\n".join(lines[start:end]))
        elif node.type in ("bullet_list", "ordered_list"):
            start = int(node.attrs.get("start", 1))
            for number, item in enumerate(node.children, start):
                first, *rest = item.children
                prefix = f"{number}. " if node.type == "ordered_list" else ""
                entry = add(parent, prefix + inline(first))
                for child in rest:
                    body(child, entry)
        elif node.type == "table":
            header, rows = node.children
            columns = [inline(cell) for cell in header.children[0].children]
            table = add(parent, " · ".join(filter(None, columns)))
            for row in rows.children:
                values = [inline(cell) for cell in row.children]
                name, *details = values
                record = add(table, name)
                for column, value in zip(columns[1:], details):
                    add(record, f"{column} — {value}", key=column)
        elif node.type != "hr":
            raise ValueError(f"{path.name}: unsupported Markdown element {node.type}")

    lines = source.splitlines()
    for node in tree.children:
        if node.type != "heading":
            body(node, sections[-1][1])
            continue
        level = int(node.tag[1:])
        if level == 1 and node.map[0] == 0:
            continue  # The document title lives on the page.
        while sections[-1][0] >= level:
            sections.pop()
        sections.append((level, add(sections[-1][1], inline(node))))
    return roots
