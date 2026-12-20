"""Score matched, single-choice decisions. No model or network dependencies."""

from itertools import product

ROLES = ("current", "candidate")
ARMS = ("plain", "generic", "checklist")
CELLS = [f"{role}.{arm}" for role, arm in product(ROLES, ARMS)]
LABELS = {f"{role}.{arm}": f"{role.title()} · {name}"
          for role in ROLES for arm, name in zip(ARMS, ("Policy only", "Generic advice", "Team checklist"))}
LETTERS = "ABCD"
REPEATS = 3


def validate(suite):
    """Require a complete, unambiguous key before any scoring or inference."""
    def check_text(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Expected nonempty text")
    for field in ("title", "policy", "generic", "checklist"):
        check_text(suite[field])
    if suite["generic"].strip() == suite["checklist"].strip():
        raise ValueError("Generic advice and checklist must differ")
    ids, prompts = set(), set()
    if not isinstance(suite["cases"], list) or not suite["cases"]:
        raise ValueError("Supply at least one case")
    for case in suite["cases"]:
        for field in ("id", "facts", "reason", "key"):
            check_text(case[field])
        if case["id"] in ids or case["facts"].strip() in prompts:
            raise ValueError("Duplicate case ID or facts")
        ids.add(case["id"])
        prompts.add(case["facts"].strip())
        if case["key"] not in list(LETTERS):
            raise ValueError("Key must be A, B, C or D")
        options = case["options"]
        if not isinstance(options, list) or len(options) != len(LETTERS):
            raise ValueError("Supply four options")
        for option in options:
            check_text(option)
        if len({s.strip().casefold() for s in options}) != len(LETTERS):
            raise ValueError("Options must be distinct")


def score(suite, rows):
    validate(suite)
    expected = {(case["id"], cell, i) for case in suite["cases"]
                for cell in CELLS for i in range(1, REPEATS + 1)}
    answers = {}
    for row in rows:
        k = row["id"], row["cell"], row["repeat"]
        if type(k[2]) is not int or k not in expected:
            raise ValueError(f"Duplicate or unexpected trial {k}")
        expected.remove(k)
        if not isinstance(row["answer"], str):
            raise ValueError("Expected a text reply")
        answers[k] = row["answer"]
    if expected:
        raise ValueError(f"Incomplete run. Missing {len(expected)} trials")
    results = []
    for case in suite["cases"]:
        decisions = {}
        for cell in CELLS:
            raw = [answers[case["id"], cell, i] for i in range(1, REPEATS + 1)]
            choices = [s.strip().upper() for s in raw]
            votes = choices.count(case["key"])
            decisions[cell] = dict(passed=votes >= 2, correct=votes, answers=raw,
                                   invalid=sum(s not in list(LETTERS) for s in choices))
        results.append(dict(case=case, decisions=decisions))
    return results


def compare(results, left, right):
    groups = {"gain": [], "loss": [], "both": [], "neither": []}
    for item in results:
        a, b = (item["decisions"][cell]["passed"] for cell in (left, right))
        group = ("both" if a else "gain") if b else ("loss" if a else "neither")
        groups[group].append(item["case"]["id"])
    return groups
