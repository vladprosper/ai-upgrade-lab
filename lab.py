"""Replay the recorded comparison, scripted demo or a completed local run."""
import argparse
import json
from pathlib import Path

from scoring import CELLS, LABELS, REPEATS, compare, score

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def demo():
    fixture = read(ROOT / "example.json")
    if fixture["columns"] != CELLS:
        raise ValueError("Unexpected example columns")
    rows = []
    for name, groups in fixture["replies"].items():
        if len(groups) != len(CELLS):
            raise ValueError("Incomplete example")
        for cell, group in zip(CELLS, groups):
            for i, reply in enumerate(group, 1):
                rows.append(dict(id=name, cell=cell, repeat=i, answer=reply))
    return {"suite": read(ROOT / "refunds.json")}, rows


def replay(folder):
    manifest = read(folder / "run.json")
    if not (folder / "complete").is_file():
        raise ValueError("Unfinished capture. No comparison available.")
    rows = [json.loads(line) for line in
            (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    if int((folder / "complete").read_text(encoding="utf-8")) != len(rows):
        raise ValueError("Trial count differs from completion record")
    return manifest, rows


def report(manifest, rows, scripted, *, published=False):
    suite = manifest["suite"]
    results = score(suite, rows)
    comparisons = {a: {b: compare(results, a, b) for b in CELLS} for a in CELLS}
    data = dict(suite=suite, results=results, labels=LABELS, comparisons=comparisons,
                models=manifest.get("models"), scripted=scripted, repeats=REPEATS)
    # No dynamic HTML. The only substitution is a script-safe JSON data block.
    encoded = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    template = "recorded.html" if published else "template.html"
    page = (ROOT / template).read_text(encoding="utf-8")
    return page.replace("/*DATA*/", encoded), results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", help="recorded, demo or path to a completed capture directory")
    parser.add_argument("--out", type=Path, help="Write a new HTML file")
    args = parser.parse_args()
    scripted = args.run == "demo"
    recorded = args.run == "recorded"
    folder = ROOT / "runs" if scripted or recorded else Path(args.run)
    path = args.out or folder / (args.run + ".html" if scripted or recorded else "report.html")
    try:
        manifest, rows = demo() if scripted else replay(ROOT / "examples/recorded" if recorded else folder)
        page, results = report(manifest, rows, scripted, published=recorded)
        print("Scripted example" if scripted else "Recorded replies", "·", manifest["suite"]["title"])
        if not scripted:
            for role, model in manifest["models"].items():
                print(role.title(), "=", model["tag"])
        for cell in CELLS:
            decisions = [r["decisions"][cell] for r in results]
            print(f'{LABELS[cell]:30} {sum(d["passed"] for d in decisions):2}/{len(results)}'
                  f'   invalid replies: {sum(d["invalid"] for d in decisions)}/{len(results)*REPEATS}')
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.read_text(encoding="utf-8") != page:
            raise ValueError("File exists. Choose a fresh path with --out.")
        if not path.exists():
            with path.open("x", encoding="utf-8") as file:
                file.write(page)
        print(path.resolve())
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"Report stopped: {error}\n")


if __name__ == "__main__":
    main()
