"""Build site/engineering: the rule set with plain names, one file per subject.

Usage: python3 tools/build_catalog.py   (run from the repository root)

Reads standard/rules/*.yaml, standard/rules/dimensions.yaml, VERSION, and maturity-matrix.md, rule-schema.md and foundations.md under docs/. Writes
site/engineering/rules/<discipline>.yaml, site/engineering/facets.yaml and a README. The source
files are never changed. Every word of every rule is the source's own; this script only renames
fields and a few values, takes each rule's identifier from its title, and derives one field (determinism)
from two others.

What it changes, and nothing else (names follow NASA's requirements vocabulary):
  id                  -> identifier, taken from the title; the old id is kept under former_identifiers
  dimension           -> discipline            sub_dimension   -> area
  maturity_level      -> maturity_tier         pack            -> applicability
  applies_when        -> conditions            tags            -> concerns
  statement           -> requirement           remediation     -> corrective_action
  check.method        -> verification_method   tool | agent | attestation -> test | inspection | attestation
  check.evidence      -> evidence_source       cadence         -> verification_frequency
  check.how           -> verification.procedure, check.tool_hint -> verification.tooling
  exception_policy    -> waiver_policy         none | allowlist -> not_waivable | waivable
  since               -> introduced_in
  (new) determinism   deterministic | partially_judged | judged
"""
import re
from pathlib import Path

import yaml

from build_browser import table, tiers

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "engineering"


def doc(name, words=True):
    """A document under docs/ as plain Markdown: each [[link]] reduced to the words it shows, or to the note it names."""
    text = next((ROOT / "docs").rglob(name)).read_text()
    return re.sub(r"\[\[([^\]|\\]+)(?:\\?\|([^\]]*))?\]\]", lambda m: m[2] if words and m[2] else m[1], text)

# How judgement is derived. It is a first pass from fields the source already has, to be corrected by hand.
DETERMINISM = [
    ("deterministic", "the verification method is test"),
    ("partially_judged", "the verification method is inspection, and the rule names tooling that helps"),
    ("judged", "the verification method is inspection with no tooling named, or attestation"),
]
METHOD = {"tool": "test", "agent": "inspection", "attestation": "attestation"}
WAIVER = {"none": "not_waivable", "allowlist": "waivable"}


def foundations(text):
    """The ideas foundations.md records: the work each comes from, and the discipline document and section it lands in."""
    ideas, work, author = [], None, None
    for line in text.split("\n"):
        if line.startswith("## 5."):
            break
        if line.startswith("### "):
            work, _, author = line[4:].partition(" — ")
        elif line.startswith("| **") and work:
            idea, meaning, lands = [cell.strip() for cell in line.split("|")[1:4]]
            places = []
            for part in lands.split(","):
                found = re.match(r"\s*([a-z][a-z-]+)(?:\s+(§\d+))?", part)
                if found:
                    places.append((found.group(1) + ".md", found.group(2)))
            ideas.append({"work": work.strip(), "author": author.strip(), "idea": idea.strip("*"), "meaning": meaning, "places": places})
    return ideas


def references(rule, ideas):
    """The recorded ideas that land on the rule's own source: the same section first, else the same document."""
    doc, section = rule["source"]["doc"], rule["source"]["section"]
    cite = lambda idea, basis: {"work": idea["work"], "author": idea["author"], "idea": idea["idea"], "basis": basis}
    exact = [cite(i, "same section") for i in ideas if (doc, section) in i["places"]]
    return exact or [cite(i, "same document") for i in ideas if (doc, None) in i["places"]]


def observable(matrix):
    """Section 4 of the maturity matrix: what you would see in an app, per discipline code and tier."""
    out, code = {}, None
    for line in matrix.split("## 4.")[1].split("\n## ")[0].split("\n"):
        if line.startswith("### "):
            code = line[4:].split(":")[0].strip()
            out[code] = {}
        elif line.startswith("| **T") and code:
            tier, text = [cell.strip() for cell in line.split("|")[1:3]]
            out[code][tier.strip("*")] = text
    return out


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def determinism(rule):
    method = rule["check"]["method"]
    if method == "tool":
        return "deterministic"
    if method == "agent" and rule["check"].get("tool_hint"):
        return "partially_judged"
    return "judged"


def clean(rule, names, tree, ideas):
    """One rule under its new names. Field order is the order a reader wants them in."""
    cite = lambda text: re.sub(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+_\d+\b", lambda m: names.get(m.group(0), m.group(0)), text)
    subject, topic = tree[rule["dimension"]], tree[rule["dimension"]]["sub_dimensions"][rule["sub_dimension"]]
    former = rule.get("formerly", [])
    out = {
        "identifier": names[rule["id"]],
        "title": rule["title"],
        "former_identifiers": [rule["id"], *(former if isinstance(former, list) else [former])],
        "discipline": slug(subject["name"]),
        "area": slug(topic["name"]),
        "maturity_tier": f"T{rule['maturity_level']}",
        "severity": rule["severity"],
        "applicability": rule["pack"],
        "conditions": rule["applies_when"],
        "verification_method": METHOD[rule["check"]["method"]],
        "determinism": determinism(rule),
        "evidence_source": rule["check"]["evidence"],
        "verification_frequency": rule["cadence"],
        "status": rule["status"],
        "introduced_in": rule["since"],
    }
    for key in ("revised", "effective_from", "retired_reason", "superseded_by", "gap"):
        if key in rule:
            out[key] = rule[key]
    if rule.get("tags"):
        out["concerns"] = rule["tags"]
    out["requirement"] = cite(rule["statement"])
    out["rationale"] = cite(rule["rationale"])
    out["verification"] = {"procedure": cite(rule["check"]["how"])}
    if rule["check"].get("tool_hint"):
        out["verification"]["tooling"] = rule["check"]["tool_hint"]
    out["corrective_action"] = cite(rule["remediation"])
    out["waiver_policy"] = WAIVER[rule["exception_policy"]]
    out["source"] = rule["source"]
    out["references"] = references(rule, ideas)
    return out


def facets(tree, matrix, schema, rules):
    seen = observable(matrix)
    """Every field a rule can be looked at by: the question it answers, its shape, and its values with meanings."""
    used = lambda key: sorted({v for r in rules for v in (r[key] if isinstance(r[key], list) else [r[key]])})
    meanings = lambda rows: {row[0]: row[1] for row in rows}
    status = re.search(r"\| `status` \| yes \| (.+?) A proposed rule", schema).group(1)
    status_meaning = dict(re.findall(r"`(\w+)` \(([^)]+)\)", status))
    packs = meanings(table(schema, "## 3.")[1:])
    methods = meanings(table(schema, "## 6.", 0)[1:])
    return {
        "discipline": {
            "label": "Discipline", "asks": "What is the requirement about?", "shape": "tree", "was": "dimension, sub_dimension",
            "values": {slug(d["name"]): {"name": d["name"], "means": d["definition"], "observable": seen.get(code, {}),
                                         "areas": {slug(s["name"]): {"name": s["name"], "means": s["definition"]} for s in d["sub_dimensions"].values()}}
                       for code, d in tree.items()},
        },
        "maturity_tier": {
            "label": "Maturity Tier", "asks": "From which tier is it required?", "shape": "chain", "was": "maturity_level",
            "values": {t["code"]: {"name": t["name"], "means": t["facets"][0][1], "profile": {k: v for k, v in t["facets"][1:]},
                                   "placement_criterion": t["test"], "classification_questions": dict(t["answers"])} for t in tiers(matrix)},
        },
        "severity": {"label": "Severity", "asks": "How serious is a violation?", "shape": "chain, most severe first", "was": "severity",
                     "values": {row[0]: {"means": row[1], "examples": row[2]} for row in table(schema, "## 4.")[1:]}},
        "applicability": {
            "label": "Applicability", "asks": "To which class of application does it apply?", "shape": "tree", "was": "pack",
            "tree": {"base": {"service": {}, "ui": {"web": {}}, "ai": {}}, "meta": {}},
            "values": {name: {"means": f"Assessed when the app {text}" if text[0].islower() else f"Assessed: {text}"} for name, text in packs.items()},
        },
        "conditions": {"label": "Conditions", "asks": "Under which conditions does it apply?", "shape": "flat; a rule may have several; none means always", "was": "applies_when",
                       "values": {row[0]: {"means": f"True when the app {row[1]}"} for row in table(schema, "## 5.")[1:]}, "in_use": used("conditions")},
        "verification_method": {"label": "Verification Method", "asks": "How is compliance verified?", "shape": "flat", "was": "check.method",
                                "values": {METHOD[name]: {"means": text, "was": name} for name, text in methods.items()}},
        "determinism": {
            "label": "Determinism", "asks": "How much judgement does verification require?", "shape": "chain", "was": "new",
            "values": {name: {"means": None, "assigned_when": how} for name, how in DETERMINISM},
            "note": "No meaning is written yet. The values were assigned by this script from the verification method and tooling, as a first pass to correct by hand.",
        },
        "evidence_source": {"label": "Evidence Source", "asks": "Where is the objective evidence found?", "shape": "flat", "was": "check.evidence",
                            "values": {row[0]: {"means": row[1]} for row in table(schema, "## 6.", 1)[1:]}},
        "verification_frequency": {"label": "Verification Frequency", "asks": "How often is it verified?", "shape": "chain, most frequent first", "was": "cadence",
                                   "values": {row[0]: {"means": f"The rule is checked {row[1]}", "typical_verifier": row[2]} for row in table(schema, "## 6.", 2)[1:]}},
        "status": {"label": "Status", "asks": "Is the requirement in force?", "shape": "flat", "was": "status",
                   "values": {name: {"means": status_meaning.get(name)} for name in ("proposed", "active", "deprecated", "retired")}},
        "concerns": {"label": "Cross-Cutting Concerns", "asks": "What else does it bear on?", "shape": "flat; a rule may have several", "was": "tags",
                     "values": {name: {"means": None} for name in sorted({t for r in rules for t in r.get("concerns", [])})}},
    }


def main():
    tree = yaml.safe_load((ROOT / "standard" / "rules" / "dimensions.yaml").read_text())["dimensions"]
    source = [rule for code in tree for rule in yaml.safe_load((ROOT / "standard" / "rules" / f"{code.lower()}.yaml").read_text())["rules"]]
    names = {rule["id"]: slug(rule["title"]) for rule in source}
    clashes = {name for name in names.values() if list(names.values()).count(name) > 1}
    if clashes:
        raise SystemExit(f"two rules would share a name; retitle one: {sorted(clashes)}")

    ideas = foundations(doc("foundations.md", words=False))
    rules = [clean(rule, names, tree, ideas) for rule in source]
    version = (ROOT / "standard" / "VERSION").read_text().strip()
    (OUT / "rules").mkdir(parents=True, exist_ok=True)
    dump = lambda data: yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110)
    for d in tree.values():
        subject = slug(d["name"])
        mine = [rule for rule in rules if rule["discipline"] == subject]
        (OUT / "rules" / f"{subject}.yaml").write_text(dump({"discipline": subject, "name": d["name"], "means": d["definition"], "rules": mine}))
    (OUT / "facets.yaml").write_text(dump({"version": version, "facets": facets(tree, doc("maturity-matrix.md"), doc("rule-schema.md"), rules)}))

    counts = {name: sum(rule["determinism"] == name for rule in rules) for name, _ in DETERMINISM}
    (OUT / "README.md").write_text(f"""# Engineering standards, rule set {version}

{len(rules)} rules. Generated by `tools/build_catalog.py` from `standard/rules/*.yaml`; do not edit by hand.

- `rules/<discipline>.yaml`: the rules, one file per discipline.
- `facets.yaml`: every field a rule can be looked at by, with its values and their meanings.
- `index.html`: the catalog browser. One file, nothing to install. Built by `tools/build_browser.py`.

A rule's `identifier` is taken from its title. Its old id is under `former_identifiers`.

`determinism` is new and was assigned by the script as a first pass: {", ".join(f"{n} {name}" for name, n in counts.items())}.
It has no written meaning yet.
""")
    cited = sum(bool(rule["references"]) for rule in rules)
    print(f"wrote {OUT} with {len(rules)} rules; determinism: {counts}; {cited} rules have a reference from foundations.md, {len(rules) - cited} have none")


if __name__ == "__main__":
    main()
