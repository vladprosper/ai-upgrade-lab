import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import capture
import lab
from scoring import CELLS, compare, score, validate


class LabTests(unittest.TestCase):
    def setUp(self):
        self.meta, self.rows = lab.demo()
        self.suite = self.meta["suite"]

    def test_paired_example(self):
        result = score(self.suite, self.rows)
        self.assertEqual(len(self.rows), 216)
        self.assertEqual([sum(r["decisions"][k]["passed"] for r in result)
                          for k in CELLS], [6, 8, 9, 8, 10, 9])
        changes = compare(result, CELLS[2], CELLS[5])
        self.assertEqual(changes["gain"], ["R02", "R05"])
        self.assertEqual(changes["loss"], ["R06", "R07"])
        self.assertEqual(changes["neither"], ["R12"])
        for a in CELLS:
            for b in CELLS:
                groups = compare(result, a, b)
                self.assertEqual(groups["gain"], compare(result, b, a)["loss"])
                self.assertEqual(sum(map(len, groups.values())), 12)

    def test_trial_accounting(self):
        for rows in [self.rows[:-1], self.rows + self.rows[:1],
                     [dict(self.rows[0], repeat=True)] + self.rows[1:],
                     [dict(self.rows[0], cell="unused")] + self.rows[1:]]:
            with self.assertRaises(ValueError):
                score(self.suite, rows)

    def test_format_and_majority(self):
        for row, reply in zip(self.rows, [" a ", "A.", ""]):
            row["answer"] = reply
        d = score(self.suite, self.rows)[0]["decisions"][CELLS[0]]
        self.assertEqual(d["invalid"], 2)
        self.assertFalse(d["passed"])
        self.rows[1]["answer"] = "A"
        self.assertTrue(score(self.suite, self.rows)[0]["decisions"][CELLS[0]]["passed"])

    def test_bad_key_and_repeated_item(self):
        case = self.suite["cases"][0]
        for cases in [[case, case], [dict(case, key="AB")], [dict(case, options=["a"] * 4)]]:
            with self.assertRaises(ValueError):
                validate(dict(self.suite, cases=cases))

    def test_prompts_do_not_leak_key_or_reason(self):
        case = self.suite["cases"][0]
        for arm in capture.ARMS:
            req = capture.request("test", self.suite, case, arm, 123)
            changed = dict(case, key="D", reason="leak test")
            self.assertEqual(req, capture.request("test", self.suite, changed, arm, 123))
            for reminder in ("generic", "checklist"):
                self.assertEqual(self.suite[reminder] in req["messages"][0]["content"], reminder == arm)

    def test_demo_is_reproducible_and_escaped(self):
        page, _ = lab.report(self.meta, self.rows, True)
        self.assertEqual(page, (lab.ROOT / "docs/scripted.html").read_text(encoding="utf-8"))
        self.rows[0]["answer"] = "</script><b>unexpected"
        page, _ = lab.report(self.meta, self.rows, True)
        self.assertNotIn("</script><b>unexpected", page)

    def test_port(self):
        with patch("capture.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value.status = 404
            with self.assertRaises(ValueError):
                capture.api("tags", port=11435)
            conn.assert_called_once_with("127.0.0.1", 11435, timeout=120)
            with self.assertRaises(ValueError):
                capture.api("tags", port=0)

    def fake(self, endpoint, payload=None):
        self.calls.append((endpoint, payload))
        if endpoint == "chat":
            return dict(done=True, model=payload["model"], message=dict(content="A"))
        if endpoint == "tags":
            return dict(models=[dict(name=name, digest=name * 64) for name in ("a", "b")])
        return dict(models=[], version="test")

    def test_capture_and_replay(self):
        self.calls = []
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            out = Path(directory) / "run"
            capture.capture(self.suite, ["a", "b"], out, self.fake)
            m, rows = lab.replay(out)
            lab.report(m, rows, False)
            self.assertEqual(len(rows), 216)
            self.assertEqual(len({row["seed"] for row in rows}), 36)
            self.assertEqual([p["model"] for e, p in self.calls if e == "generate"], ["a", "b"])
            for row in rows:
                self.assertEqual(row["seed"], 31415 + 3 * (int(row["id"][1:])-1) + row["repeat"]-1)
            with self.assertRaises(ValueError):
                capture.capture(self.suite, ["a", "b"], out, self.fake)

    def test_incomplete_run_is_blocked(self):
        self.calls = []
        def broken(endpoint, payload=None):
            if endpoint == "chat":
                raise TimeoutError()
            return self.fake(endpoint, payload)
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            out = Path(directory) / "run"
            with self.assertRaises(TimeoutError):
                capture.capture(self.suite, ["a", "b"], out, broken)
            self.assertEqual(self.calls[-1][0], "generate")
            with self.assertRaises(ValueError):
                lab.replay(out)

    def test_reject_aliases_and_remote(self):
        self.calls = []
        with self.assertRaises(ValueError):
            capture.inspect_models(["a", "a"], self.fake)
        with self.assertRaises(ValueError):
            capture.inspect_models(["a", "b"], lambda e, p=None:
                                   {"remote_host": "remote"} if e == "show" else self.fake(e, p))
