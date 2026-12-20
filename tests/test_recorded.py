"""Check the reviewed sample independently of the dashboard."""
import unittest
import xml.etree.ElementTree as ET

import lab
import publish
from scoring import CELLS, compare, score


class RecordedTests(unittest.TestCase):
    def setUp(self):
        self.manifest, self.rows = lab.replay(publish.SAMPLE)
        self.results = score(self.manifest["suite"], self.rows)

    def test_recorded_trials(self):
        self.assertEqual(self.manifest["suite"], lab.read(lab.ROOT / "refunds.json"))
        self.assertEqual([self.manifest["models"][k]["tag"] for k in ("current", "candidate")],
                         ["granite4.1:3b", "qwen3.5:4b-q4_K_M"])
        self.assertEqual(len(self.rows), 216)
        for row in self.rows:
            self.assertEqual(row["seed"], 31415 + 3*(int(row["id"][1:])-1) + row["repeat"]-1)
            self.assertIn(row["answer"], list("ABCD"))
            self.assertEqual(row["stop"], "stop")

    def test_scores_and_unanimity(self):
        choices = {(r["cell"], r["id"], r["repeat"]): r["answer"] for r in self.rows}
        self.assertEqual(len(choices), 216)
        cases = self.manifest["suite"]["cases"]
        wins, consistent = [], []
        for cell in CELLS:
            answers = [[choices[cell, c["id"], i] for i in (1, 2, 3)] for c in cases]
            wins.append({c["id"] for c, votes in zip(cases, answers) if votes.count(c["key"]) >= 2})
            consistent.append(sum(len(set(votes)) == 1 for votes in answers))
        self.assertEqual(list(map(len, wins)), [6, 7, 9, 7, 7, 10])
        self.assertEqual(consistent, [12, 12, 12, 10, 10, 9])
        self.assertEqual(wins[2]-wins[0], {"R02","R06","R11"})
        self.assertEqual(wins[5]-wins[3], {"R07","R10","R11"})
        self.assertTrue(wins[0] | wins[1] <= wins[2])
        self.assertTrue(wins[3] | wins[4] <= wins[5])
        self.assertEqual(compare(self.results, CELLS[1], CELLS[4]), {
            "loss": ["R03", "R07", "R10", "R11"], "gain": ["R02", "R06", "R08", "R12"],
            "both": ["R01", "R04", "R05"], "neither": ["R09"]})
        self.assertEqual([choices[cell,"R03",i] for cell in CELLS[:3] for i in (1,2,3)], ["B"]*9)
        self.assertFalse(any(r["answer"] == "B" for r in self.rows if r["id"]=="R09"))

    def test_published_artifacts(self):
        files = publish.assets()
        for path, body in files.items():
            self.assertEqual(body, (lab.ROOT / path).read_text(encoding="utf-8"))
        ET.fromstring(files["examples/recorded.svg"])
        self.assertEqual({p.name for p in (lab.ROOT / "docs").iterdir() if p.name != ".DS_Store"},
                         {"index.html", "scripted.html", ".nojekyll"})
        self.assertNotIn("Scripted example · No model calls", files["docs/index.html"])
        self.assertNotIn("granite4.1:3b", files["docs/scripted.html"])
        self.assertFalse(any("runs/" in html or "/Users/" in html for html in files.values()))
