"""Validate the rule set against its own constitution (the META rules).

Usage: python3 tools/validate.py

Exits non-zero only on structural errors (a malformed record, a broken tree).
META findings are printed as a report: they describe the health of the rule set.
The Rule Manager (tools/server.py) shows the same findings through all_findings().
"""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REQUIRED = ["id", "title", "dimension", "sub_dimension", "maturity_level", "severity", "statement", "rationale",
            "source", "applies_when", "check", "cadence", "remediation", "exception_policy", "pack", "status", "since"]
SEVERITIES = {"critical", "high", "medium", "low"}
METHODS = {"tool", "agent", "attestation"}
EVIDENCE = {"repo", "platform", "human"}
CADENCES = ["commit", "pr", "nightly", "release", "weekly", "quarterly"]
PACKS = {"base", "service", "ui", "web", "ai", "meta"}
STATUSES = {"proposed", "active", "deprecated", "retired"}
STRUCTURAL = {"META_RULE_FORM_003", "META_TREE_001", "META_CHANGE_001", "META_CHECKING_001"}

# Field standards, rule-schema.md "Field standards".
OBLIGATION = re.compile(r"\b(should|shall|must|ought to|needs? to|ha(?:s|ve) to)\b", re.I)
TASTE = re.compile(r"\b(clean|appropriate(?:ly)?|proper(?:ly)?|good|reasonabl[ey]|adequate(?:ly)?|sufficient(?:ly)?|usable|"
                   r"graceful(?:ly)?|significant|meaningful|clear(?:ly)?|enough|trivial|complex|nice(?:ly)?)\b", re.I)
EMPTY_RATIONALE = re.compile(r"\b(important|best practice|good practice|is required|is needed)\b", re.I)
NOT_IMPERATIVE = {"The", "A", "An", "It", "This", "That", "There", "These", "Those", "Teams", "Developers", "Engineers",
                  "You", "We", "All", "Each", "Every", "Any", "No", "If", "When"}
MAX_SENTENCE_WORDS = 40
RULESET = "RULESET"

# Recurring review, rule-schema.md §12. A review blesses a rule's current text; changing any of these fields makes it stale.
REVIEW_INTERVAL_DAYS = 90
REVIEWED_FIELDS = ["title", "dimension", "sub_dimension", "maturity_level", "severity", "statement", "rationale",
                   "applies_when", "check", "cadence", "remediation", "exception_policy", "pack", "status"]


def fingerprint(rule):
    body = json.dumps({k: rule.get(k) for k in REVIEWED_FIELDS}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(body.encode()).hexdigest()[:12]


def load_reviews(path=None):
    path = path or ROOT / "standard" / "reviews" / "rule-reviews.yaml"
    items = ((yaml.safe_load(path.read_text()) or {}).get("reviews") or []) if path.exists() else []
    return {item["rule_id"]: item for item in items}


def review_state(rule, review, today=None):
    """never | changed (text changed since it was blessed) | due (older than the interval) | current."""
    if not review or not review.get("reviewed_on"):
        return "never"
    if review.get("fingerprint") != fingerprint(rule):
        return "changed"
    age = ((today or date.today()) - date.fromisoformat(str(review["reviewed_on"]))).days
    return "due" if age > REVIEW_INTERVAL_DAYS else "current"


def doc(name):
    """A document in the vault under docs/, found by its file name."""
    return next(DOCS.rglob(name))


def load():
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    tree = yaml.load((ROOT / "standard" / "rules" / "dimensions.yaml").read_text(), Loader=loader)["dimensions"]
    rules = []
    for dim in tree:
        rules += yaml.load((ROOT / "standard" / "rules" / f"{dim.lower()}.yaml").read_text(), Loader=loader)["rules"]
    return tree, rules


def fact_vocabulary():
    schema = doc("rule-schema.md").read_text()
    section = schema.split("`applies_when` vocabulary")[1].split("\n## ")[0]
    return set(re.findall(r"^\| `([a-z_]+)` \|", section, re.M))


def structural_errors(tree, rules, facts):
    """Return (target, message) pairs for records the tools cannot safely read."""
    errors, seen = [], set()
    for r in rules:
        rid = r.get("id", "<no id>")
        for field in REQUIRED:
            if field not in r:
                errors.append((rid, f"missing field {field}"))
        if rid in seen:
            errors.append((rid, "duplicate id"))
        seen.add(rid)
        dim, sub = r.get("dimension"), r.get("sub_dimension")
        if dim not in tree or sub not in tree[dim]["sub_dimensions"]:
            errors.append((rid, f"not in the tree ({dim}/{sub})"))
        elif not rid.startswith(f"{dim}_{sub}_"):
            errors.append((rid, f"id does not match its place in the tree ({dim}_{sub})"))
        check = r.get("check", {})
        for name, value, allowed in [
            ("severity", r.get("severity"), SEVERITIES), ("check.method", check.get("method"), METHODS),
            ("check.evidence", check.get("evidence"), EVIDENCE), ("cadence", r.get("cadence"), set(CADENCES)),
            ("pack", r.get("pack"), PACKS), ("status", r.get("status"), STATUSES),
            ("exception_policy", r.get("exception_policy"), {"allowlist", "none"}),
            ("maturity_level", r.get("maturity_level"), {0, 1, 2, 3}),
        ]:
            if value not in allowed:
                errors.append((rid, f"{name} is {value!r}"))
        unknown = set(r.get("applies_when") or []) - facts
        if unknown:
            errors.append((rid, f"unknown applies_when facts {sorted(unknown)}"))
        if len(str(r.get("title", "")).split()) > 8:
            errors.append((rid, "title longer than 8 words"))
    return errors


def meta_findings(tree, rules):
    """Return {meta rule id: (passed, summary, offenders)}; offenders are (target, message) pairs."""
    app_rules = [r for r in rules if r["dimension"] != "META"]
    app_dims = [d for d in tree if tree[d].get("scope") != "ruleset"]
    out = {}

    def record(rule_id, offenders, summary_ok, summary_bad):
        out[rule_id] = (not offenders, summary_ok if not offenders else summary_bad.format(n=len(offenders)), offenders)

    unsourced = [(r["id"], "active rule with no source document") for r in rules
                 if r["status"] == "active" and r["source"].get("doc") in (None, "", "PROPOSED")]
    record("META_RULE_FORM_004", unsourced, "every active rule cites a source", "{n} active rules have no source")

    sizes = Counter((r["dimension"], r["sub_dimension"]) for r in rules)
    bad_sizes = [(f"{d}_{s}", f"has {sizes[(d, s)]} rules; a sub-dimension holds 2 to 15") for d in tree
                 for s in tree[d]["sub_dimensions"] if not 2 <= sizes[(d, s)] <= 15]
    record("META_TREE_002", bad_sizes, "every sub-dimension holds 2 to 15 rules", "{n} sub-dimensions are outside 2 to 15 rules")

    late_critical = [(r["id"], f"critical severity but required only from T{r['maturity_level']}") for r in app_rules
                     if r["severity"] == "critical" and r["maturity_level"] > 1]
    record("META_TIERS_002", late_critical, "no critical rule sits above T1", "{n} critical rules sit above T1")

    by_dim = defaultdict(Counter)
    for r in app_rules:
        by_dim[r["dimension"]][r["maturity_level"]] += 1
    silent = [(d, "has no rule at T0 or T1") for d in app_dims if by_dim[d][0] + by_dim[d][1] == 0]
    record("META_TIERS_003", silent, "every pillar has a rule by T1", "{n} pillars have no rule by T1")
    walls = []
    for d in app_dims:
        total = sum(by_dim[d].values())
        tier, count = by_dim[d].most_common(1)[0]
        if total and count / total > 0.70:
            walls.append((d, f"{count} of {total} rules arrive at T{tier}"))
    record("META_TIERS_004", walls, "no tier brings more than 70% of a pillar", "{n} pillars get more than 70% of their rules at one tier")

    matrix = doc("maturity-matrix.md").read_text()
    missing = [(d, "has no section in maturity-matrix.md") for d in app_dims if f"### {d}:" not in matrix]
    record("META_TIERS_005", missing, "every pillar has a matrix section", "{n} pillars have no matrix section")

    active = [r for r in app_rules if r["status"] == "active"]
    share = 100 * sum(r["check"]["method"] == "attestation" for r in active) / max(len(active), 1)
    over = [(RULESET, f"{share:.1f}% of active rules rely on attestation; the limit is 5%")] if share > 5 else []
    record("META_TIERS_006", over, f"{share:.1f}% of active rules rely on attestation", "attestation share is over 5%")

    comments_path = ROOT / "standard" / "reviews" / "comments.yaml"
    comments = (yaml.safe_load(comments_path.read_text()) or {}).get("comments", []) if comments_path.exists() else []
    targets = {r["id"] for r in rules} | {f"{d}_{s}" for d in tree for s in tree[d]["sub_dimensions"]}
    bad_comments = [(RULESET, f"comment {c['id']} targets unknown {c['target']}") for c in comments if c["target"] not in targets]
    record("META_CHANGE_002", bad_comments, "comments all target existing rules or groups", "{n} comment problems")

    version = (ROOT / "standard" / "VERSION").read_text().strip()
    newest = re.search(r"^## (\S+)", (ROOT / "standard" / "CHANGELOG.md").read_text(), re.M)
    mismatch = [] if newest and newest[1] == version else [
        (RULESET, f"VERSION is {version}, newest changelog entry is {newest[1] if newest else 'missing'}")]
    record("META_CHANGE_003", mismatch, f"VERSION {version} matches the changelog", "VERSION and changelog disagree")

    tombstones = [(r["id"], "retired with no retired_reason") for r in rules if r["status"] == "retired" and not r.get("retired_reason")]
    record("META_CHANGE_004", tombstones, "every retired rule has a reason", "{n} retired rules have no reason")

    index = {i.upper().replace("-", "_") for i in re.findall(r"^\| \[\[([a-z0-9-]+-\d{3})\]\] \|", doc("rules.md").read_text(), re.M)}
    drift = [(i, "differs between rules.md and the records") for i in sorted(index ^ {r["id"] for r in rules})]
    record("META_CHANGE_006", drift, "rules.md matches the records", "{n} rules differ between rules.md and the records")

    slow = [(r["id"], f"checked by a tool from the repo but only at cadence '{r['cadence']}'") for r in rules
            if r["check"]["method"] == "tool" and r["check"]["evidence"] == "repo" and r["cadence"] not in ("commit", "pr")]
    record("META_CHECKING_002", slow, "every tool-checked repo rule runs at commit or PR", "{n} tool-checked repo rules run slower than PR")

    hinted = [(r["id"], f"left to agent judgment but names a tool: {r['check']['tool_hint']}") for r in app_rules
              if r["check"]["method"] == "agent" and r["check"].get("tool_hint")]
    record("META_CHECKING_003", hinted, "no agent-checked rule names a tool", "{n} agent-checked rules name a tool that could check them")

    def flag(field, text, pattern):
        found = pattern.search(text)
        return f"{field} uses '{found[0]}'" if found else None

    titles, statements, rationales, fixes = [], [], [], []
    for r in rules:
        title, statement, rationale, fix = (str(r[k]).strip() for k in ("title", "statement", "rationale", "remediation"))
        problem = flag("title", title, OBLIGATION) or ("title ends with a period" if title.endswith(".") else None)
        if problem:
            titles.append((r["id"], problem))
        problem = (flag("statement", statement, OBLIGATION) or flag("statement", statement, TASTE)
                   or (f"statement is {len(statement.split())} words" if len(statement.split()) > MAX_SENTENCE_WORDS else None)
                   or (None if statement.endswith(".") else "statement does not end with a period"))
        if problem:
            statements.append((r["id"], problem))
        problem = flag("rationale", rationale, EMPTY_RATIONALE) or (
            f"rationale is {len(rationale.split())} words" if len(rationale.split()) > MAX_SENTENCE_WORDS else None)
        if problem:
            rationales.append((r["id"], problem))
        first = fix.split()[0] if fix else ""
        problem = (f"remediation starts with '{first}', not an instruction" if first in NOT_IMPERATIVE else None) or (
            None if fix.endswith(".") else "remediation does not end with a period")
        if problem:
            fixes.append((r["id"], problem))
    record("META_RULE_FORM_006", titles, "every title follows the standard", "{n} titles break the title standard")
    record("META_RULE_FORM_007", statements, "every statement follows the standard", "{n} statements break the statement standard")
    record("META_RULE_FORM_009", rationales, "no rationale uses an empty phrase or runs long (consequence still needs review)",
           "{n} rationales use an empty phrase or run long")
    record("META_RULE_FORM_010", fixes, "every remediation is written as an instruction", "{n} remediations are not written as instructions")

    reviews, active_all = load_reviews(), [r for r in rules if r["status"] == "active"]
    states = Counter(review_state(r, reviews.get(r["id"])) for r in active_all)
    stale = len(active_all) - states["current"]
    overdue = [(RULESET, f"{stale} of {len(active_all)} active rules have no current review ({states['never']} never reviewed, "
                         f"{states['changed']} changed since review, {states['due']} overdue)")] if stale else []
    record("META_INTAKE_005", overdue, f"all {len(active_all)} active rules have a current review", "active rules are waiting for review")
    return out


def all_findings(tree, rules):
    """Flat list of failing findings from the tool-checked constitution rules, for the Rule Manager."""
    errors = structural_errors(tree, rules, fact_vocabulary())
    found = [{"source": "validator", "meta_rule": "STRUCTURE", "target": target, "message": message} for target, message in errors]
    if not errors:
        for meta_rule, (passed, _summary, offenders) in meta_findings(tree, rules).items():
            if not passed:
                found += [{"source": "validator", "meta_rule": meta_rule, "target": target, "message": message}
                          for target, message in offenders]
    return found


def main():
    tree, rules = load()
    errors = structural_errors(tree, rules, fact_vocabulary())
    status = Counter(r["status"] for r in rules)
    print(f"Rule set {(ROOT / 'standard' / 'VERSION').read_text().strip()}: {len(rules)} rules "
          f"({', '.join(f'{n} {s}' for s, n in sorted(status.items()))}) in {len(tree)} pillars, "
          f"{sum(len(d['sub_dimensions']) for d in tree.values())} sub-dimensions\n")
    print(f"Structure: {'OK' if not errors else f'{len(errors)} ERRORS'}")
    for target, message in errors[:40]:
        print(f"  {target}: {message}")

    findings = {} if errors else meta_findings(tree, rules)
    print("\nConstitution:")
    for r in (r for r in rules if r["dimension"] == "META"):
        if r["id"] in STRUCTURAL:
            passed, summary, offenders = not errors, "covered by the structural check", []
        elif r["id"] in findings:
            passed, summary, offenders = findings[r["id"]]
        else:
            print(f"  REVIEW  {r['id']}  needs an agent or a person: {r['title']}")
            continue
        print(f"  {'PASS  ' if passed else 'FAIL  '}  {r['id']}  {summary}")
        for target, message in offenders[:6]:
            print(f"            - {target}: {message}")
        if len(offenders) > 6:
            print(f"            - and {len(offenders) - 6} more")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
