"""Run both builds on a dedicated local Ollama server. No downloads."""
import argparse
import datetime
from functools import partial
import http.client
import json
import platform
import re
from pathlib import Path

from scoring import ARMS, LETTERS, REPEATS, ROLES, score, validate

ROOT = Path(__file__).resolve().parent
SETTINGS = {"temperature": 0.3, "num_ctx": 4096, "num_predict": 32, "num_batch": 128}


def api(endpoint, payload=None, *, port=11434):
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535")
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        data = json.dumps(payload).encode() if payload is not None else None
        connection.request("POST" if data else "GET", "/api/" + endpoint, data,
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama {endpoint} returned HTTP {response.status}")
        body = json.load(response)
        if not isinstance(body, dict) or "error" in body:
            raise ValueError(f"Ollama {endpoint} failed")
        return body
    finally:
        connection.close()


def inspect_models(names, call):
    inventory = {item["name"]: item for item in call("tags")["models"]}
    models = {}
    for role, tag in zip(ROLES, names):
        item = inventory.get(tag)
        if not item:
            raise ValueError(f"Missing installed tag {tag}. Check ollama list.")
        if "cloud" in tag.lower() or any(
            m.get("remote_host") or m.get("remote_model")
            for m in [item, call("show", {"model": tag})]
        ):
            raise ValueError("Choose installed local models only")
        digest = item["digest"].removeprefix("sha256:")
        if not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Expected a full model digest")
        models[role] = {"tag": tag, "digest": digest}
    if len({m["digest"] for m in models.values()}) != 2:
        raise ValueError("Choose two distinct builds")
    return models


def request(tag, suite, case, arm, seed):
    policy = suite["policy"]
    if arm != "plain":
        policy += "\n\nReminder: " + suite[arm]
    options = "\n".join(f"{letter}. {option}" for letter, option in zip(LETTERS, case["options"]))
    prompt = f'{case["facts"]}\n{options}\nSelect the best action and reason. Reply with one letter only: A, B, C or D.'
    return dict(model=tag, stream=False, think=False, keep_alive="90s",
                messages=[dict(role="system", content=policy), dict(role="user", content=prompt)],
                options=dict(SETTINGS, seed=seed))


def capture(suite, names, out, call=api):
    validate(suite)
    if out.exists():
        raise ValueError("Use a new output directory for every run")
    models = inspect_models(names, call)
    if call("ps")["models"]:
        raise ValueError("Use an idle dedicated Ollama server")
    manifest = dict(suite=suite, models=models, settings=SETTINGS,
                    runtime=call("version")["version"], system=platform.system(),
                    machine=platform.machine(), python=platform.python_version(),
                    started=datetime.datetime.now(datetime.timezone.utc).isoformat())
    out.mkdir(parents=True, exist_ok=False)
    (out / "run.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    rows = []
    with (out / "answers.jsonl").open("x", encoding="utf-8") as log:
        for role, model in models.items():
            tag = model["tag"]
            if call("ps")["models"]:
                raise ValueError("Server busy. Stop and use a new directory.")
            print(f"{role}: {tag}", flush=True)
            try:
                for i, case in enumerate(suite["cases"]):
                    for rep in range(REPEATS):
                        offset = (i + rep) % len(ARMS)
                        seed = 31415 + i * REPEATS + rep
                        for arm in ARMS[offset:] + ARMS[:offset]:
                            payload = request(tag, suite, case, arm, seed)
                            result = call("chat", payload)
                            if result.get("done") is not True or result.get("model") != tag:
                                raise ValueError("Missing completion or unexpected model")
                            row = dict(id=case["id"], cell=f"{role}.{arm}", repeat=rep + 1,
                                       seed=seed, answer=result["message"]["content"],
                                       stop=result.get("done_reason", "unknown"))
                            print(json.dumps(row), file=log, flush=True)
                            rows.append(row)
            finally:
                call("generate", dict(model=tag, keep_alive=0, stream=False))
    if inspect_models(names, call) != models:
        raise ValueError("Build changed during run")
    results = score(suite, rows)
    (out / "complete").write_text(f"{len(rows)}\n", encoding="utf-8")
    print(f"Saved {len(rows)} replies in {out}")
    for cell in results[0]["decisions"]:
        print(cell, sum(r["decisions"][cell]["passed"] for r in results), "/", len(results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("candidate")
    parser.add_argument("--suite", type=Path, default=ROOT / "refunds.json")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--port", type=int, default=11434, help="Local Ollama port (default 11434)")
    args = parser.parse_args()
    try:
        capture(json.loads(args.suite.read_text(encoding="utf-8")),
                [args.current, args.candidate], args.out, partial(api, port=args.port))
    except (ValueError, OSError, KeyError, TypeError, http.client.HTTPException) as error:
        parser.exit(1, f"Capture stopped: {error}\n")
