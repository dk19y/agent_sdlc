"""Find the existing rules nearest to a proposed rule statement.

Usage: python3 tools/similar.py "Every outbound request sets a timeout"

Step 3 of the intake ladder (intake.md): before adding a rule, read what is already there.
The match is lexical (TF-IDF over each rule's title, statement, and rationale), so it gives
a shortlist to read, not a verdict.
"""
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STOP = set("a an and are as at be by can do does each every for from has have in is it its may must never no not of on "
           "or so that the their them then there these this to when where which who with without".split())


def tokens(text):
    words = [w for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if w not in STOP]
    return [re.sub(r"(ies|es|ed|ing|s)$", "", w) if len(w) > 4 else w for w in words]


def vector(words, idf):
    counts = Counter(words)
    vec = {w: (1 + math.log(c)) * idf.get(w, 0.0) for w, c in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {w: v / norm for w, v in vec.items()}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proposal = " ".join(sys.argv[1:])
    tree = yaml.safe_load((ROOT / "standard" / "rules" / "dimensions.yaml").read_text())["dimensions"]
    rules = []
    for dim in tree:
        rules += yaml.safe_load((ROOT / "standard" / "rules" / f"{dim.lower()}.yaml").read_text())["rules"]

    docs = [tokens(f"{r['title']} {r['statement']} {r['rationale']}") for r in rules]
    frequency = Counter(w for doc in docs for w in set(doc))
    idf = {w: math.log(len(docs) / n) + 1 for w, n in frequency.items()}
    query = vector(tokens(proposal), idf)
    scored = sorted(((sum(query.get(w, 0) * v for w, v in vector(doc, idf).items()), r) for doc, r in zip(docs, rules)),
                    key=lambda pair: -pair[0])

    print(f"Proposal: {proposal}\n\nNearest existing rules:")
    for score, r in scored[:8]:
        print(f"  {score:.2f}  {r['id']}  T{r['maturity_level']} {r['status']}\n        {r['statement']}")

    by_group = defaultdict(float)
    for score, r in scored[:8]:
        by_group[f"{r['dimension']}_{r['sub_dimension']}"] += score
    best = scored[0][0]
    print("\nLikely homes:", ", ".join(f"{g} ({s:.2f})" for g, s in sorted(by_group.items(), key=lambda kv: -kv[1])[:3]))
    if best >= 0.33:
        hint = "A close rule exists. Check ladder steps 3 and 4: already covered, or amend it."
    elif best >= 0.24:
        hint = "Related rules exist. Read them, then check step 4 (amend) before step 6 (new rule in that sub-dimension)."
    else:
        hint = "Nothing close. Check steps 6 to 8: an existing sub-dimension, a new sub-dimension, or a pillar."
    print(f"Hint: {hint}")


if __name__ == "__main__":
    main()
