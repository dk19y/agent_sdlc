"""Export this repository as a native Apogee vault.

Usage: python3 tools/build_apogee.py [NEW_FOLDER]
Requires PyYAML and markdown-it-py. Run again with a fresh folder after registry
changes. An identical export is a no-op. Existing vault edits are never replaced.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

import validate
from apogee_markdown import outline
from server import Store

ROOT = validate.ROOT
READING = ROOT / "Rule Review"
STRUCTURE = "engineering-rules"


def digest(value, length=20):
    return hashlib.sha256(value.encode()).hexdigest()[:length]


def block(key, text, children=(), **fields):
    return dict(id=key, text=text, children=list(children), **fields)


def page(key, title, blocks, **fields):
    return dict(format="apogee-outline/1", id=key, title=title, blocks=blocks, **fields)


def link(title):
    return "[[" + title + "]]"


def fields(values):
    return " ".join(f"[{k}:: {v}]" for k, v in values.items())


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as out:
        out.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def walk(items):
    for item in items:
        yield item
        yield from walk(item["children"])


def read_yaml(path, key):
    return yaml.safe_load(path.read_text())[key]


def rule_block(rule, review, titles):
    rid, check = rule["id"], rule["check"]
    state = validate.review_state(rule, review)
    marker = "[x]" if state == "current" else "[ ]"
    tags = ["rule", *rule.get("tags", [])]
    if review.get("flagged"):
        tags.append("flagged")
    data = dict(rule=rid, tier="T" + str(rule["maturity_level"]), status=rule["status"],
                pillar=rule["dimension"], topic=rule["sub_dimension"], pack=rule["pack"],
                severity=rule["severity"], cadence=rule["cadence"], method=check["method"],
                evidence=check["evidence"], since=rule["since"])
    for key in ("formerly", "revised"):
        if key in rule:
            data[key] = rule[key]
    title = f"{marker} {rule['title']} " + " ".join("#" + tag for tag in tags) + " " + fields(data)
    checks = [block(rid + "-how", check["how"]),
              block(rid + "-method", " · ".join((check["method"], check["evidence"], rule["cadence"])))]
    if check.get("tool_hint"):
        checks.append(block(rid + "-tool", check["tool_hint"]))
    source = rule["source"]
    doc = ROOT / source["doc"]
    origin = link(titles[doc]) if doc in titles else source["doc"]
    citation = f"{origin} {source['section']} · rules/{rule['dimension']}.yaml"
    if rule.get("gap"):
        citation += " · discipline document gap"
    applies = ", ".join(rule["applies_when"]) or "Always within this pack"
    details = [block(rid + "-why", rule["rationale"]),
               block(rid + "-check", "How to check", checks),
               block(rid + "-fix", "Usual fix", [block(rid + "-remedy", rule["remediation"])]),
               block(rid + "-source", citation),
               block(rid + "-scope", f"{applies} · {rule['exception_policy']} exception policy")]
    if review:
        history = [block(rid + "-review-" + k, k.replace("_", " ").capitalize() + " — " + str(v))
                   for k, v in review.items() if k != "rule_id" and v != ""]
        details.append(block(rid + "-history", "Review record at import · " + state, history))
    return block(rid, rule["statement"], [block(rid + "-review", title, details)], type="evidence")


def finding_block(finding, decision):
    key = "finding-" + digest(finding["key"])
    meta = finding["meta_rule"]
    source = finding["source"]
    info = dict(source=source, decision=finding["decision"])
    if finding.get("confidence"):
        info["confidence"] = finding["confidence"]
    children = [block(key + "-source", (f"(({meta}))" if meta.startswith("META_") else meta) + " " + fields(info))]
    if finding.get("suggestion"):
        tier = finding.get("suggested_tier")
        suffix = f" [suggested-tier:: T{tier}]" if tier is not None else ""
        children.append(block(key + "-suggest", finding["suggestion"] + suffix))
    if decision:
        text = f"{decision['decision'].capitalize()} by {decision['by']} · {decision['at']}"
        if decision.get("note"):
            text += "\n" + decision["note"]
        children.append(block(key + "-decision", text, type="decision", upstreamKey=decision["key"]))
    return block(key, finding["message"], children, upstreamKey=finding["key"])


def document_titles():
    docs = sorted(ROOT.glob("*.md")) + sorted((ROOT / "agents").glob("*.md"))
    names = {p: p.stem.replace("_", " ").replace("-", " ").capitalize() for p in docs}
    names.update({ROOT / "AI_ASSISTED_DEVELOPMENT.md": "AI-assisted development",
                  ROOT / "UI_DISCIPLINE.md": "UI discipline", ROOT / "RULES.md": "Rule index",
                  ROOT / "DIMENSIONS.yaml": "Rule index", ROOT / "VERSION": "Start here"})
    return docs, names


def copy_source_files(folder, docs):
    # The standalone browser and its Python tools need the registry at its
    # original relative paths. Keep this portable source snapshot outside the
    # native page tree, where Apogee will not count its records a second time.
    paths = [*docs, ROOT / "VERSION", ROOT / "rules-browser.html", *ROOT.glob("*.yaml"),
             *(ROOT / "reviews").rglob("*.yaml"), *(ROOT / "rules").glob("*.yaml")]
    converter = {Path(__file__).name, "apogee_markdown.py"}
    paths.extend(p for p in (ROOT / "tools").iterdir()
                 if p.is_file() and p.suffix in {".py", ".css", ".js"} and p.name not in converter)
    for path in paths:
        target = folder / "source-files" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)


def build(folder):
    tree, rules = validate.load()
    reviews = validate.load_reviews()
    store = Store()
    found = store.findings(tree, rules)
    decisions = {d["key"]: d for d in read_yaml(store.decisions_path, "decisions")}
    grouped, findings = defaultdict(list), defaultdict(list)
    for r in rules:
        grouped[(r["dimension"], r["sub_dimension"])].append(r)
    for f in found:
        findings[f["target"]].append(finding_block(f, decisions.get(f["key"])))
    docs, titles = document_titles()
    revision = (ROOT / "VERSION").read_text().strip()
    pages = {}
    native_notes = {}
    for path in sorted(READING.glob("*.json")):
        p = json.loads(path.read_text())
        pages[p["id"]] = p
        native_notes.update((b["id"], b["comments"]) for b in walk(p["blocks"]) if b.get("comments"))
    home = pages["rule-review-home"]
    index_path = ROOT / "RULES.md"
    # build_index.py generates the rule rows. Keep its introduction and navigate
    # the same complete hierarchy through the authoritative rule blocks.
    intro = re.split(r"^## 1\. ", index_path.read_text(), maxsplit=1, flags=re.M)[0]
    catalog = page("rule-index", titles[index_path], outline(index_path, intro, titles, "rule-index"))
    pages[catalog["id"]] = catalog
    for dim, pillar in tree.items():
        pillar_block = block("pillar-" + dim, pillar["name"] + " " + fields({"pillar": dim, "scope": pillar.get("scope", "app")}),
                             [block("pillar-definition-" + dim, pillar["definition"])])
        catalog["blocks"].append(pillar_block)
        for sub, topic in pillar["sub_dimensions"].items():
            gid = dim + "_" + sub
            pid = "topic-" + digest(gid, 12)
            title = topic["name"] + " · " + dim
            topic_page = pages.setdefault(pid, page(pid, title, []))
            title = topic_page["title"]
            rows = grouped[(dim, sub)]
            pillar_block["children"].append(block("index-" + gid, f"{link(title)} · {gid} · {topic['rules']} rules"))
            # Retain the reading chapter's backlink from the existing topic.
            old_intro = next((b["text"] for b in topic_page["blocks"] if b["id"] == gid + "-intro"), "")
            _, sep, reading = old_intro.partition(" Read with ")
            intro_text = topic["definition"] + sep + reading
            records = []
            for r in rows:
                rid = r["id"]
                record = rule_block(r, reviews.get(rid, {}), titles)
                if rid in findings:
                    record["children"].append(block(rid + "-findings", "Review findings", findings.pop(rid)))
                records.append(record)
            if gid in findings:
                records.append(block(gid + "-findings", "Findings about this group", findings.pop(gid)))
            topic_page.update(grammar=STRUCTURE, views=["table"], blocks=[
                block(gid + "-intro", intro_text),
                block(pid + "-read", "Read the rules together", [
                    block("read-" + r["id"], "“((" + r["id"] + "))”", type="evidence") for r in rows]),
                block(pid + "-records", "Review each rule and its evidence", records)])
    catalog["views"] = ["rule-catalog"]
    pages["collection-findings"]["blocks"] = [
        block("collection-" + key, tree[key]["name"] if key in tree else key, items)
        for key, items in findings.items()]
    for path in docs:
        if path == index_path:
            continue
        pid = "guide-" + path.stem.lower().replace("_", "-")
        rel = path.relative_to(ROOT).as_posix()
        pages[pid] = page(pid, titles[path], outline(path, path.read_text(), titles, pid),
                          source=rel, revision=revision)

    batches = []
    for path in sorted((ROOT / "reviews").glob("*/*.yaml")):
        review = yaml.safe_load(path.read_text())
        links = []
        for f in found:
            if f["source"] == "review:" + path.parent.name and f["target"].split("_")[0] == review["pillar"]:
                links.append(block("batch-link-" + digest(f["key"]), "((finding-" + digest(f["key"]) + "))"))
        batches.append(block("batch-" + digest(str(path.relative_to(ROOT))), str(path.relative_to(ROOT)) + " " +
                             fields({"pillar": review["pillar"], "rules-reviewed": review["rules_reviewed"]}), links))
    pages["review-reports"] = page("review-reports", "Meta-review reports", batches)
    home["blocks"].insert(0, block("home-library", f"Engineering best practices · {link('Rule index')} · {link('Meta-review reports')}",
                                   [block("home-guide-" + p.stem, link(titles[p])) for p in docs if p != index_path]))
    home["views"] = list(dict.fromkeys([*home.get("views", []), "review-progress", "flagged-rules"]))
    for b in walk(home["blocks"]):
        if b["id"] == "home-act":
            b["text"] = b["text"].replace("the tag #flagged", "the flagged tag")
        elif b["id"] == "home-snapshot":
            b["text"] = (f"Imported from SDE_BEST_PRACTICES, revision {revision}. Each topic uses the Engineering rules "
                         "structure. Each rule has one checkbox with the rule tag on its topic page. The Rule catalog reads "
                         "its rule ID, pillar, tier, status, severity and pack. Keep the statement’s block ID when editing. "
                         "Vault edits and YAML edits are saved independently. The source-files folder contains the "
                         "original documents, registry, rule browser and supporting programs.")
    # The source collection may also carry notes authored directly in Apogee.
    by_id = {b["id"]: b for p in pages.values() for b in walk(p["blocks"])}
    for bid, notes in native_notes.items():
        if bid in by_id:
            by_id[bid]["comments"] = notes
    known_notes = {}
    for b in by_id.values():
        for n in b.get("comments", []):
            known_notes[n["id"]] = n
    for c in store.comments():
        target = ("finding-" + digest(c["finding_key"]) if c.get("finding_key") else c["target"])
        if target not in by_id:
            target += "-intro"  # A sub-dimension comment belongs on its introduction.
        note = known_notes.get(c["id"])
        if note is None:
            note = {}
            by_id[target].setdefault("comments", []).append(note)
        note.update(id=c["id"], author=c["author"], time=c["created"], text=c["text"], resolved=c["status"] == "resolved")
    for decision in sorted(decisions.keys() - {f["key"] for f in found}):
        d = decisions[decision]
        pages["collection-findings"]["blocks"].append(block("decision-" + digest(decision),
            f"{decision}\n{d['decision']} by {d['by']} · {d['at']}\n{d['note']}", type="decision", upstreamKey=decision))

    ids = Counter(b["id"] for p in pages.values() for b in walk(p["blocks"]))
    if any(n != 1 for n in ids.values()) or any(r["id"] not in ids for r in rules):
        raise ValueError("Duplicate block ID or missing rule")
    for p in pages.values():
        filename = re.sub(r'[/\\:\n\r\t]', "-", p["title"]) + ".json"
        save(folder / filename, p)
    shutil.copytree(READING / "views", folder / "views")
    save(folder / "views/rule-index/rule-catalog.json", {
        "format": "apogee-view/1", "title": "Rule catalog",
        "question": {"scope": "vault", "tags": ["rule"], "fields": ["rule"]},
        "layout": {"kind": "table", "columns": ["rule", "pillar", "tier", "status", "severity", "pack"]}})
    save(folder / "grammars" / (STRUCTURE + ".json"), {
        "format": "apogee-grammar/1", "title": "Engineering rules",
        "sections": [{"key": "records", "title": "Review each rule and its evidence", "required": True}],
        "tags": {"rule": {"required": ["rule", "pillar", "topic", "status", "tier", "severity", "pack"]}},
        "values": {"status": sorted(validate.STATUSES), "tier": ["T0", "T1", "T2", "T3"],
                   "severity": sorted(validate.SEVERITIES), "pack": sorted(validate.PACKS)}})
    copy_source_files(folder, docs)
    return len(pages), len(rules), len(found)


def files(path):
    return {p.relative_to(path): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", nargs="?", type=Path, default=ROOT / "Engineering Best Practices")
    dest = parser.parse_args().destination.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "vault"
        stage.mkdir()
        counts = build(stage)
        if dest.exists():
            if not dest.is_dir() or files(dest) != files(stage):
                parser.exit(1, f"{dest} already contains different files. Supply a new destination.\n")
        else:
            os.rename(stage, dest)
    print(f"{dest} — {counts[0]} pages, {counts[1]} rules, {counts[2]} findings")


if __name__ == "__main__":
    main()
