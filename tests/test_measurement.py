"""Independent conservation and arithmetic checks on synthetic records."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ledger import ledger, profile

ROW = dict(
    scope="request",
    origin="fixture",
    task="t",
    agent="main",
    parent=None,
    id="one",
    attempt=1,
    input_mode="inclusive",
    input_tokens=100,
    cached_input_tokens=40,
    writes={"short": 10},
    cache_write_input_tokens=10,
    output_tokens=20,
    reasoning_output_tokens=5,
    total_tokens=120,
)


def report(*rows, **kwargs):
    return ledger(dict(version=2, requests=list(rows), **kwargs))


class Measurement(unittest.TestCase):
    def test_twin(self):
        twin = dict(ROW, input_mode="exclusive", input_tokens=50)
        self.assertEqual(report(ROW), report(twin))
        result = report(
            ROW, ROW, dict(twin, id="two", parent="main", agent="child", attempt=2)
        )
        self.assertEqual(
            [
                result[k]
                for k in ("fresh", "cached", "written", "output", "total", "duplicates")
            ],
            [100, 80, 20, 40, 240, 1],
        )

    def test_ambiguity(self):
        for change in (
            dict(parent="missing"),
            dict(parent="main"),
            dict(scope="thread"),
            dict(cached_input_tokens=95),
            dict(total_tokens=999),
            dict(writes={}),
            dict(input_mode="unknown"),
            dict(attempt=True),
        ):
            self.assertIsNone(report(dict(ROW, **change))["total"])
        self.assertIsNone(report(ROW, dict(ROW, attempt=2))["total"])
        for key in ROW.keys() - {"reasoning_output_tokens", "cache_write_input_tokens"}:
            self.assertIsNone(
                report({k: v for k, v in ROW.items() if k != key})["total"]
            )

    def test_absent_command(self):
        event = json.dumps(
            dict(
                type="item.completed", item=dict(type="command_execution", exit_code=1)
            )
        )
        x = profile([event, event])
        self.assertEqual(x["nonzero_commands"], 2)
        self.assertIsNone(x["repeat_candidates"])
        self.assertIsNone(x["command_bytes"])


class Pricing(unittest.TestCase):
    def test_epochs(self):
        row = dict(ROW, sku="test", date="2027-01-11", extras="0")
        first = {
            "from": "2026-01-01",
            "until": "2027-01-12",
            "sku": "test",
            "currency": "USD",
            "source": "synthetic",
            "status": "effective",
            "fresh": 1,
            "cached": "0.1",
            "writes": {"short": "1"},
            "output": 4,
        }
        second = {
            **first,
            "from": "2027-01-12",
            "until": "2028-01-01",
            "writes": {"short": "1.25"},
        }
        after = dict(row, date="2027-01-12")
        rates = [second, first]
        self.assertEqual(report(row, tariffs=rates)["billing"]["amount"], "0.000144")
        x = report(after, after, tariffs=rates, receipt="0.0001465")["billing"]
        self.assertEqual((x["amount"], x["difference"]), ("0.0001465", "0"))
        for bad in (
            [first],
            [second, second],
            [dict(second, status="announced")],
            [dict(second, writes={})],
        ):
            out = report(after, tariffs=bad)
            self.assertEqual(out["total"], 120)
            self.assertIsNone(out["billing"]["amount"])

    def test_decimal_oracle(self):
        from models import roi

        self.assertEqual(roi(3, 0.1, 0.1 + 0.2, 0)["break_even"], 3)
        self.assertEqual(roi(3, 0.3, 0.9, 0)["net"], 0)
        self.assertEqual(roi(3, "0.1", "0.30000000000000004", 0)["break_even"], 4)
        for fixed in range(25):
            for saving in range(-2, 15):
                for per in range(4):
                    # Integer cents and exhaustive search, independent of ceil.
                    expected = (
                        next(
                            (i for i in range(26) if i * (saving - per) >= fixed), None
                        )
                        if saving > per
                        else None
                    )
                    x = roi(10, saving / 100, fixed / 100, 0, per / 100)
                    self.assertEqual(x["break_even"], expected)
                    self.assertEqual(x["net"], (10 * (saving - per) - fixed) / 100)

    def test_exact_oracles(self):
        from fractions import Fraction
        from itertools import product

        from models import granularity, merge

        for R, r, k, h in product(range(10), range(5), range(6), range(4)):
            expected = min(
                [Fraction(2 + R)]
                + [2 + i * r + k * (Fraction(R, i) + h) for i in range(max(k, 1), 13)]
            )
            self.assertAlmostEqual(
                granularity(2, R, r, h, k, 12)["cost"], float(expected)
            )
        for a, b, j in product(range(11), repeat=3):
            if max(0, a + b - 10) <= j <= min(a, b):
                separate = 100 + a * 33 + b * 53
                combined = 50 + (a + b - j) * 83
                self.assertAlmostEqual(
                    merge(a / 10, b / 10, j / 10, 30, 50, 5, 3)["saving"],
                    (separate - combined) / 10,
                )
