import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.trace import evaluate, unique


def fixture(name):
    root = Path("examples") / name
    review = json.loads((root/"review.json").read_text(encoding="utf8"))
    paths = [root/stage["file"] for stage in review["stages"]]
    return root/"conversation.md", review, paths


class TestTrace(unittest.TestCase):
    def setUp(self):
        self.src, self.review, self.paths = fixture("release")
        self.first, self.last = evaluate(self.src, self.review, self.paths)["stages"]
        self.checks = self.review["stages"][0]["checks"]

    def invalid(self, message):
        with self.assertRaisesRegex(ValueError, message):
            evaluate(self.src, self.review, self.paths)

    def test_scores(self):
        self.assertEqual([self.first["percent"], self.last["percent"]], [50, 83.3])

    def test_critical(self):
        self.assertEqual(self.first["critical_gaps"], ["F2","F5"])
        self.assertEqual(self.last["critical_gaps"], [])

    def test_new_loss(self):
        self.assertEqual(self.last["items"][-1]["change"], "lost")

    def test_recoveries(self):
        self.assertEqual([i["id"] for i in self.last["items"] if i["change"]=="recovered"], ["F2","F4","F5"])

    def test_partial(self):
        self.assertEqual(self.first["coverage"]["failure"], {"retained":0,"total":1})

    def test_uncertainty(self):
        self.checks["F4"]["status"] = "uncertain"
        report = evaluate(self.src,self.review,self.paths)["stages"][0]
        self.assertEqual(report["counts"]["uncertain"], 1)
        self.assertEqual(report["total"], 6)

    def test_unsupported_claim(self):
        self.assertEqual(self.first["additions"][0]["evidence"], "handoff.md:11")

    def test_correction(self):
        stage = evaluate(*fixture("correction"))["stages"][0]
        self.assertEqual(stage["counts"], {"contradicted":2})

    def test_paraphrase(self):
        self.assertEqual(evaluate(*fixture("paraphrase"))["stages"][0]["percent"],100)

    def test_source_drift(self):
        self.review["facts"][0]["quote"] = "invented quote"
        self.invalid("Invalid evidence")

    def test_bad_destination_line(self):
        self.checks["F1"]["line"] = 0
        self.invalid("Invalid evidence")

    def test_unsupported_evidence(self):
        self.review["stages"][0]["additions"][0]["quote"] = "not present"
        self.invalid("Invalid evidence")

    def test_missing_fact(self):
        del self.checks["F1"]
        self.invalid("Review every")

    def test_duplicate_fact(self):
        self.review["facts"].append(self.review["facts"][0])
        self.invalid("duplicate fact")

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError,"Repeated"):
            json.loads('{"F1":1,"F1":2}',object_pairs_hook=unique)

    def test_stage_order(self):
        self.paths.reverse()
        self.invalid("Wrong stage")

    def test_false_omission(self):
        self.checks["F2"]["line"] = 1
        self.invalid("omission")

    def test_unknown_status(self):
        self.checks["F3"]["status"] = "maybe"
        self.invalid("Unknown status")

    def test_cli(self):
        for name in ["release","correction","paraphrase"]:
            with self.subTest(name=name):
                src, review, paths = fixture(name)
                cmd = [sys.executable,"scripts/trace.py",src,src.parent/"review.json",*paths]
                expected = (src.parent/"report.md").read_text(encoding="utf8")
                self.assertEqual(subprocess.check_output(cmd).decode("utf8"), expected)
                self.assertEqual(json.loads(subprocess.check_output(cmd+["--json"])),evaluate(src,review,paths))


if __name__ == "__main__":
    unittest.main()
