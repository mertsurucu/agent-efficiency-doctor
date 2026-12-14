"""Enumerate small independent oracles without invoking the optimizer or a host."""

import hashlib
import itertools
import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks"))
from ledger import exposure
from review import work
from trial import analyze

ROOT = Path(__file__).resolve().parents[1]


def fixture(name):
    return json.loads((ROOT / "benchmarks" / (name + ".json")).read_text())


class Observations(unittest.TestCase):
    def setUp(self):
        data = fixture("observations")
        self.w = data["work"]
        self.x = data["exposure"]
        self.plan = fixture("trial-plan")
        self.rows = fixture("trial-rows")

    def test_intervals_and_slope(self):
        for before, after in itertools.product(range(1, 21), repeat=2):
            pair = self.w["pairs"][0]
            pair["old"]["agents"][0]["spans"][0][3] = before
            pair["new"]["agents"][0]["spans"][0][3] = after
            result = work(self.w["pairs"], 2, 100)["groups"]
            g = result["independent"]
            self.assertEqual(g["new"]["seconds"], 8)
            self.assertEqual(
                g["new"]["agent_seconds"], sum((i < 6) + (2 <= i < 7) for i in range(8))
            )
            self.assertEqual(g["new"]["active_minutes_per_assignment"], 0.05)
            delta = after + 4 - before
            self.assertEqual(
                g["success_slope"], float(Fraction(1, delta)) if delta > 0 else None
            )
            self.assertEqual(result["coupled"]["success_slope"], -0.25)
            self.assertEqual(result["coupled"]["new"]["interrupted"], 1)

    def test_missing_time_and_budget(self):
        row = self.w["pairs"][0]["new"]
        row["human"] = None
        self.w["cap"] -= 1
        g = work(**self.w)["groups"]["independent"]
        self.assertIsNone(g["new"]["active_minutes_per_assignment"])
        self.assertIsNone(g["success_slope"])
        row["human"] = [["z", "review", 1, 5], ["z", "rework", 4, 6]]
        with self.assertRaises(ValueError):
            work(**self.w)

    def test_bad_joins(self):
        for field, value in (
            ("task", "x"),
            ("charges", 1),
            ("complete", False),
            ("seconds", 6),
        ):
            pair = fixture("observations")["work"]["pairs"][0]
            pair["new"][field] = value
            with self.assertRaises(ValueError):
                work([pair], 1, 100)
        pair = self.w["pairs"][0]
        agent = pair["new"]["agents"][1]
        agent["parent"] = "missing"
        with self.assertRaises(ValueError):
            work(**self.w)
        agent["parent"] = "lead"
        agent["spans"][0][0] = pair["old"]["agents"][0]["spans"][0][0]
        with self.assertRaises(ValueError):
            work(**self.w)

    def test_episode_oracle(self):
        # 0 absent, 1 present, 2 called. Split on absence, then scan whole runs.
        template = self.x["events"][0]
        for sequence in itertools.product(range(3), repeat=6):
            events = [
                dict(
                    template,
                    id=str(i),
                    sequence=i,
                    tools={"x": i} if s else {},
                    calls=["x"] if s == 2 else [],
                )
                for i, s in enumerate(sequence, 1)
            ]
            actual = exposure(events, 6, "test")
            mass = used = 0
            for present, run in itertools.groupby(
                enumerate(sequence, 1), lambda x: bool(x[1])
            ):
                if present:
                    spans = list(run)
                    weight = sum(i for i, _ in spans)
                    mass += weight
                    if 2 in dict(spans).values():
                        used += weight
            self.assertEqual(actual["episode"], used / mass if mass else None)

    def test_recovery_and_boundaries(self):
        out = exposure(**self.x)
        self.assertEqual(
            (out["distinct"], out["episode"], out["same_request"]), (0.5, 0.01, 0.005)
        )
        self.assertEqual(out["recovery"]["mean_net"], -10)
        event = self.x["events"][1]
        event.update(agent="other", sequence=1)
        self.assertEqual(exposure(**self.x)["episode"], 0.005)
        event["calls"] = ["outside"]
        self.assertIsNone(exposure(**self.x)["recovery"])
        for field, value in (
            ("sequence", 3),
            ("complete", False),
            ("critical_recall", False),
            ("permissions_unchanged", False),
            ("id", "1"),
            ("tokenizer", "other"),
        ):
            data = fixture("observations")["exposure"]
            data["events"][1][field] = value
            with self.assertRaises(ValueError):
                exposure(**data)

    def test_trial_exact_expected_loss(self):
        self.plan["max_error_bp"] = 9999
        for p, q in itertools.product(range(0, 10000, 500), repeat=2):
            self.rows[0]["risk_bp"], self.rows[1]["risk_bp"] = p, q
            report = analyze(self.plan, self.rows)
            risk = [Fraction(x, 10000) for x in (p, q)]
            self.assertEqual(report["brier"], float(sum(x * x for x in risk) / 2))
            self.assertEqual(
                report["expected_net_bp_units"],
                10000 * (40 - 2 - 26 - 1 - 7 - 50 * sum(risk)),
            )
            self.assertEqual(report["conditional_fallback"], 20)
        self.plan.update(experiment="E7b", worker="small", candidate_effort="standard")
        for row in self.rows:
            row.update(worker="small", candidate_effort="standard")
        self.assertEqual(analyze(self.plan, self.rows)["observed_net"], 4)

    def test_fail_closed(self):
        for field, value in (
            ("provider", "other"),
            ("policy_id", "other"),
            ("domain", "unknown"),
            ("verified", False),
            ("supported", False),
            ("risk_bp", 9999),
            ("drift_free", False),
            ("critical_pass", False),
            ("family", "b"),
            ("complete", False),
        ):
            rows = fixture("trial-rows")
            rows[0][field] = value
            with self.assertRaises(ValueError):
                analyze(self.plan, rows)
        self.rows[1]["worker_miss"] = self.rows[1]["final_miss"] = True
        self.rows[1]["risk_bp"] = 10000
        with self.assertRaises(ValueError):
            analyze(self.plan, self.rows)

    def test_read_only_deep(self):
        p = subprocess.run(
            [
                sys.executable,
                "-B",
                "scripts/doctor.py",
                "deep",
                "benchmarks/observations.json",
            ],
            cwd=ROOT,
            capture_output=True,
            check=True,
        )
        report = json.loads(p.stdout)
        self.assertEqual(report["status"], "INCONCLUSIVE")
        self.assertEqual(report["value"]["exposure"]["recovery"]["net"], -20)
        self.assertNotIn(b"independent1a", p.stdout)

    def test_empty_and_zero(self):
        for event in self.x["events"]:
            event.update(tools={}, calls=[], full=0)
        data = exposure(**self.x)
        self.assertIsNone(data["episode"])
        self.assertIsNone(data["distinct"])
        self.assertIsNone(data["recovery"]["reduction"])
        self.w["pairs"][1]["new"]["outcome"] = "abandoned"
        self.assertEqual(work(**self.w)["groups"]["coupled"]["new"]["abandoned"], 1)

    def test_cli(self):
        pin = hashlib.sha256(
            (ROOT / "benchmarks/trial-plan.json").read_bytes()
        ).hexdigest()
        for value, code in ((pin, 0), ("invalid", 2)):
            p = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "benchmarks/trial.py",
                    "benchmarks/trial-plan.json",
                    "benchmarks/trial-rows.json",
                    "--pin",
                    value,
                ],
                cwd=ROOT,
                capture_output=True,
            )
            self.assertEqual(p.returncode, code, p.stderr)
            self.assertEqual(
                json.loads(p.stdout)["decision"], "BLOCKED" if code else "INCONCLUSIVE"
            )
