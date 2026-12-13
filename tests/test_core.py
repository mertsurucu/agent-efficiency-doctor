import random
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import json
import math as m

from control import minimum, monitor, restore, risk_upper, tokenize
from judge import (
    POLICY,
    bound,
    calibration,
    decision,
    digest,
    efficiency,
    sample,
    score,
    summary,
)
from ledger import charge, ledger, profile
from models import (
    ecosystem,
    estimate,
    evsi,
    frontier,
    granularity,
    merge,
    partition,
    placement,
    ratio,
    read,
    roi,
    routing,
    wilson,
)


class Audit(unittest.TestCase):
    def test_optimum(self):
        x = granularity(500, 12000, 60, 100, 2, 60)
        self.assertEqual(
            [x[k] for k in ("continuous", "best", "avg", "main", "cost", "mono")],
            [20, 20, 600, 1700, 3100, 12500],
        )

    def test_domain(self):
        g = granularity
        self.assertEqual(g(1, 2, 1, 1, [1, 2, 3], 3)["best"], 0)
        self.assertEqual(g(1, 2, 1, 1, 0, 3)["best"], 1)
        self.assertEqual(g(1, 2, 0, 0, 1, 3)["best"], 3)
        self.assertEqual(g(1, 0, 1, 0, 1, 3)["best"], 0)
        self.assertIsNone(g(1, 2, 1, 1, 5, 3, [1, 2])["best"])
        self.assertEqual(g(1, 2, 1, 1, 1, 0)["cost"], 3)

    def test_analytic(self):
        rng = random.Random(44)
        for _ in range(300):
            r, R, k = [rng.randint(1, x) for x in (100, 8000, 10)]
            x = granularity(0, R, r, 1, k, 50, list(range(1, 51)))
            z = m.sqrt(k * R / r)
            self.assertAlmostEqual(
                x["cost"],
                min(
                    n * r + k * R / n + k
                    for n in {max(k, min(50, f(z))) for f in [m.floor, m.ceil]}
                ),
            )
            self.assertGreaterEqual(x["gap"], -1e-8)

    def test_merge(self):
        for a, b, j in [(1, 1, 1), (0.4, 0.6, 0), (0.5, 0.4, 0.25), (0, 0, 0)]:
            self.assertAlmostEqual(
                merge(a, b, j, 20, 30, 2, 4)["saving"],
                4 + 24 * a + 34 * b - (2 + (a + b - j) * 54),
            )
        self.assertRaises(ValueError, merge, 0.9, 0.9, 0.1, 1, 1, 1, 1)

    def test_move(self):
        self.assertEqual(placement(4, 4, 0, 0)["delta"], 0)
        self.assertLess(placement(4, 6, 0, 1)["delta"], 0)
        self.assertIsNone(placement(0, 0, 0, 1)["threshold"])
        self.assertFalse(read(0, 0, 0, 0))
        self.assertTrue(read(0, 1, 1, 1, True))

    def test_groups(self):
        d = dict(
            sizes={"a": 50, "b": 100},
            core=[],
            deps={},
            tasks=[(["a", "b"], 0.5), ([], 0.5)],
            r=0,
            h=1,
        )
        self.assertEqual(partition(**d)["enumerated"], 5)
        self.assertEqual(partition(**d, batch=True)["cost"], 75.5)
        d.update(core=["a"], deps={"a": ["b"]})
        self.assertEqual(partition(**d)["cost"], 150)

    def test_routing(self):
        self.assertIsNone(routing([], [], {}, {}, 1)["precision"])
        self.assertEqual(routing(["a"], ["b"], {"b": 1}, {"a": 1}, 1)["fbeta"], 0)

    def test_counters(self):
        row = dict(
            id="a",
            kind="counter",
            stream=1,
            subset=True,
            input_tokens=20,
            cached_input_tokens=5,
            output_tokens=4,
            reasoning_output_tokens=3,
            zero_origin=True,
        )
        u = ledger(
            [
                row,
                row,
                dict(row, id="b", input_tokens=25),
                dict(row, id="c", reset=True),
            ]
        )
        self.assertEqual(
            (u["total"], u["reasoning"], u["duplicates"], u["resets"]), (53, 6, 1, 1)
        )
        self.assertAlmostEqual(charge(u, [1, 2, 3]), 79e-6)
        for key in ["reasoning_output_tokens", "cached_input_tokens"]:
            self.assertIsNone(ledger([{**row, key: 30}])["total"])
        self.assertEqual(
            ledger([row, dict(row, id="d", input_tokens=10)])["excluded"], 1
        )

    def test_profile(self):
        p = profile(["bad", '{"type":"unknown"}'])
        self.assertEqual((p["parse_errors"], p["excluded"], p["total"]), (1, 1, None))

    def test_scores(self):
        self.assertIsNone(ratio(1, 0))
        x = score({"a": 1}, {"a": 0.6, "b": 0.4})
        self.assertIsNone(x["quality"])
        self.assertEqual(x["coverage"], 0.6)
        self.assertRaises(ValueError, score, {"a": 2}, {"a": 1})
        self.assertIsNone(efficiency([(1, False, "PASS", 3)])["per_success"])

        def eta(q, c):
            return efficiency([(q, True, "PASS", c)])["eta1000"]

        self.assertAlmostEqual(100 * (eta(0.95, 4000) / eta(0.8, 10000) - 1), 196.875)

    def test_gates(self):
        w = {k: 1 for k in POLICY["task_weights"]}
        p = dict(
            ids=["a"],
            floor=w,
            epsilon=0.1,
            success_margin=0.1,
            min_success=0.8,
            cap=100,
            saving_min=1,
            candidates=1,
        )
        a = dict(
            gates=dict.fromkeys(POLICY["gates"], "PASS"),
            scores=w,
            success=True,
            cost=100,
        )
        b = dict(a, cost=1, gates=a["gates"].copy())
        d = dict(plan=p, pairs=[dict(id="a", old=a, new=b)])
        pin = digest([p, POLICY])
        self.assertEqual(decision(d, pin)["decision"], "INCONCLUSIVE")
        b["gates"]["math"] = "FAIL"
        self.assertEqual(decision(d, pin)["decision"], "REJECT")
        self.assertEqual(decision(d, "tampered")["decision"], "INCONCLUSIVE")

    def test_calibration(self):
        self.assertEqual(calibration([True, False], [True, True])["far"], 1)
        self.assertEqual(calibration([True, False], [False, True])["frr"], 1)

    def test_inference(self):
        self.assertIsNone(wilson(0, 0))
        self.assertAlmostEqual(wilson(0, 10)[1], 0.2775328, 6)
        self.assertTrue(0 < risk_upper(10**12) < 1e-10)
        self.assertIsNone(bound([0, 0], 2, 0.05)["dz"])
        self.assertGreater(minimum(2, 0.1, 0.05, 0.2), minimum(2, 0.2, 0.05, 0.2))
        self.assertEqual(estimate([0, 2])["mean_reads"], 1)

    def test_roi(self):
        self.assertIsNone(roi(10, 0, 1, 1)["break_even"])
        self.assertEqual(roi(10, 4, 10, 1, 1)["break_even"], 4)
        self.assertEqual(evsi([[1, 0], [0, 1]], [0.5, 0.5]), 0.5)
        self.assertEqual(frontier([[1, 1], [2, 2], [0, 3]]), [0, 2])
        self.assertEqual(ecosystem([(1, 0.5, 20, [(2, 3, 1)])])["total"], 15)

    def test_controls(self):
        self.assertEqual(tokenize("é", str.encode, True)["value"], 2)
        self.assertEqual(tokenize("abcd", chars_per_token=[2, 4])["value"], [1, 2])
        self.assertIsNone(tokenize("x")["value"])
        self.assertRaises(ValueError, restore, "c", digest("b"), "a", digest("a"))
        self.assertEqual(restore("b", digest("b"), "a", digest("a")), "a")
        self.assertEqual(monitor({"a": 1}, {"a": 2}, 0.1), ["a"])

    def test_cli(self):
        root = Path(__file__).resolve().parents[1]
        for args in [
            ["quick", "--scope", "self"],
            ["deep", "benchmarks/example.json"],
            ["self-check"],
        ]:

            def f():
                return subprocess.check_output(
                    [sys.executable, "-B", "scripts/doctor.py", *args], cwd=root
                )

            self.assertEqual(f(), f())

    def test_confirm(self):
        w = {k: 1 for k in POLICY["task_weights"]}
        p = dict(
            ids=list(range(1000)),
            floor=w,
            epsilon=0.2,
            success_margin=0.2,
            min_success=0.8,
            cap=100,
            saving_min=1,
            candidates=1,
        )
        p.update(
            dict.fromkeys(
                "independent fixed_sample powered heldout comparable reviewed".split(),
                True,
            )
        )
        a = dict(
            gates=dict.fromkeys(POLICY["gates"], "PASS"),
            scores=w,
            success=True,
            cost=100,
        )
        d = dict(
            plan=p, pairs=[dict(id=i, old=a, new=dict(a, cost=1)) for i in p["ids"]]
        )
        pin = digest([p, POLICY])
        self.assertEqual(decision(d, pin)["decision"], "ACCEPT")
        d["pairs"].pop()
        self.assertEqual(decision(d, pin)["decision"], "INCONCLUSIVE")

    def test_adversarial(self):
        s = json.dumps(
            dict(
                type="item.completed",
                item=dict(
                    type="command_execution",
                    command="secret",
                    exit_code=1,
                    aggregated_output="private",
                ),
            )
        )
        v = profile([s, s])
        self.assertEqual(v["repeat_candidates"], 1)
        self.assertNotIn("private", str(v))
        self.assertNotIn("secret", str(v))

    def test_power(self):
        self.assertEqual(sample(1, 0.5, 0.05, 0.8, True), 32)
        self.assertIsNone(sample(0, 0.1, 0.05, 0.8))
        self.assertEqual(summary([4, 1, 2])["p50"], 2)

    def test_overlap(self):
        a = dict(
            id="a",
            kind="physical",
            subset=True,
            input_tokens=20,
            cached_input_tokens=5,
            output_tokens=4,
        )
        for b in [
            dict(a, input_tokens=25),
            dict(a, id="b", kind="counter", stream="s", zero_origin=True),
        ]:
            self.assertIsNone(ledger([a, b])["total"])
            self.assertIsNone(ledger([b, a])["total"])
        self.assertEqual(ledger([a, a])["total"], 24)

    def test_catalog(self):
        import tempfile

        from catalog import candidates, inspect_entry

        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "sample" / "SKILL.md"
            p.parent.mkdir()
            for name in ['"sample"', "'sample'", "stitch::sample"]:
                p.write_text(
                    f"---\nname: {name}\ndescription: >\n  sample description\n---\n## Assets\n[one](#assets) [two](url) `[x](fake.md)`\n```md\n[x](fake.md)\n```\n[x](a.md#section)"
                )
                self.assertEqual(inspect_entry(p)[1]["broken"], 1)
                (p.parent / "a.md").write_text("## Section")
                self.assertEqual(inspect_entry(p)[1]["broken"], 0)
                (p.parent / "a.md").unlink()
            self.assertIsNone(candidates([p], [])["skills"][0]["session_hits"])
            self.assertEqual(
                candidates([p], [{"skill": "sample,sample"}])["skills"][0][
                    "session_hits"
                ],
                1,
            )
