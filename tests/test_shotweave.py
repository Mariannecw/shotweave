import json
from pathlib import Path
import unittest
from shotweave import analyze, safe, timecode


class ShotTest(unittest.TestCase):
    def setUp(self):
        self.p = json.loads((Path(__file__).parents[1] / "examples/ferry.json").read_text(encoding="utf-8"))

    def test_out(self):
        rows = analyze(self.p)
        self.assertEqual(rows[-1]["out"], "00:00:12:00")
        self.assertEqual(rows[0]["out"], rows[1]["in"])
        self.assertFalse(any(r["review"] for r in rows))

    def test_mismatch(self):
        self.p["shots"][1]["start"] = "左手"
        self.assertIn("S01 -> S02", analyze(self.p)[1]["review"])
        self.p["shots"][1]["scene"] = "新场"
        self.assertFalse(analyze(self.p)[1]["review"])

    def test_invalid(self):
        for val in [0, -1, 0.01, "four", float("nan"), True]:
            self.p["shots"][0]["seconds"] = val
            with self.assertRaises(ValueError):
                analyze(self.p)

    def test_duplicate(self):
        self.p["shots"][1]["id"] = " S01 "
        with self.assertRaises(ValueError):
            analyze(self.p)

    def test_frames(self):
        self.assertEqual(timecode(25 * 3600 + 11, 25), "01:00:00:11")
        self.p["shots"][0]["seconds"] = 0.5
        self.assertEqual(analyze(self.p)[0]["out"], "00:00:00:12")

    def test_csv(self):
        self.assertEqual(safe(" =1+2"), "' =1+2")
