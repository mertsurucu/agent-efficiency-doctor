"""Generate disposable test signatures independently of the verification path."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import judge
from control import evidence_hashes

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except ImportError:
    Ed25519PrivateKey = None


def sha(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).digest()


def study(n):
    w = dict.fromkeys(judge.POLICY["task_weights"], 1)
    plan = dict(
        ids=list(range(n)),
        floor=w,
        epsilon=0.2,
        success_margin=0.2,
        min_success=0.8,
        cap=100,
        saving_min=1,
        candidates=1,
    )
    plan.update(
        dict.fromkeys(
            "independent fixed_sample powered heldout comparable reviewed".split(), True
        )
    )
    old = dict(
        gates=dict.fromkeys(judge.POLICY["gates"], "PASS"),
        scores=w,
        success=True,
        cost=100,
    )
    return dict(
        plan=plan,
        pairs=[dict(id=i, old=old, new=dict(old, cost=1)) for i in plan["ids"]],
    )


class Evidence(unittest.TestCase):
    def test_legacy_is_not_verified(self):
        data = study(1000)
        out = judge.evaluate(data, sha([data["plan"], judge.POLICY]).hex())
        self.assertEqual(out["decision"], "ACCEPT")
        self.assertFalse(out["verified_acceptance"])

    @unittest.skipUnless(Ed25519PrivateKey, "Optional Ed25519 extra unavailable")
    def test_custody(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("workload", "baseline", "candidate", "oracle", "rubric"):
                (root / (name + ".bin")).write_text(name)
            key = Ed25519PrivateKey.generate()
            public = key.public_key().public_bytes_raw().hex()
            data = study(1000)
            plan = data["plan"]
            review = plan["review"] = dict(
                version=1,
                artifacts=evidence_hashes(root),
                families=list(map(str, plan["ids"])),
                development_families=[],
                expected=dict(quality=0, success=0, saving=99, success_abs=1),
            )
            data["attestation"] = dict(
                sealed=True, no_leakage=True, independent_review=True
            )

            def sign():
                pin = sha([plan, judge.POLICY]).hex()
                data["signature"] = key.sign(
                    sha(["aed-review-v1", pin, data["pairs"], data["attestation"]])
                ).hex()
                return pin

            def check():
                return judge.evaluate(data, sign(), public, root)

            controls = dict.fromkeys(
                "model endpoint effort tools cache pricing retry environment repository instructions window budget".split(),
                "frozen",
            )
            plan["controls"] = {"old": controls, "new": dict(controls)}
            self.assertEqual(check()["comparison"]["scope"], "matched_harness")
            plan["controls"]["new"]["model"] = "different"
            self.assertEqual(check()["comparison"]["scope"], "configuration")
            pin = sign()
            self.assertTrue(check()["verified_acceptance"])
            (root / "evidence.json").write_text(json.dumps(data))
            command = [
                sys.executable,
                "-B",
                str(Path(judge.__file__).with_name("doctor.py")),
                "evaluate",
                "evidence.json",
                "--pin",
                pin,
                "--review-key",
                public,
                "--artifacts",
                ".",
            ]
            verified = json.loads(subprocess.check_output(command, cwd=root))
            self.assertTrue(verified["value"]["verified_acceptance"])
            wrong = Ed25519PrivateKey.generate().public_key().public_bytes_raw().hex()
            self.assertFalse(
                judge.evaluate(data, pin, wrong, root)["verified_acceptance"]
            )
            data["attestation"]["no_leakage"] = False
            self.assertFalse(check()["verified_acceptance"])
            data["attestation"]["no_leakage"] = True
            sign()
            self.assertEqual(judge.evaluate(data, pin)["decision"], "INCONCLUSIVE")
            data.pop("signature")
            self.assertFalse(
                judge.evaluate(data, pin, public, root)["verified_acceptance"]
            )
            sign()
            data["pairs"][0]["new"]["cost"] = 2
            self.assertEqual(
                judge.evaluate(data, pin, public, root)["verification"]["status"],
                "INVALID_SIGNATURE",
            )
            review["development_families"] = ["0"]
            self.assertFalse(check()["verified_acceptance"])
            review["development_families"] = []
            review["families"][0] = "1"
            self.assertFalse(check()["verified_acceptance"])
            review["families"][0] = "0"
            review["expected"]["quality"] = -0.19
            self.assertEqual(check()["verification"]["status"], "UNDERPOWERED")
            review["expected"]["quality"] = 0
            (root / "candidate.bin").write_text("different")
            self.assertEqual(check()["decision"], "INCONCLUSIVE")


class Comparison(unittest.TestCase):
    def test_paired_contrasts(self):
        data = study(2)
        for i, pair in enumerate(data["pairs"]):
            pair["old"] = dict(pair["old"], cost=[1, 100][i])
            pair["new"] = dict(
                pair["new"], cost=[2, 90][i], attributed=1, latency_ms=10 + i
            )
        out = judge.paired_report(data)
        self.assertAlmostEqual(out["htr"], 92 / 101)
        self.assertAlmostEqual(out["cr"], 9 / 101)
        self.assertEqual(out["hec"], -4.5)
        self.assertEqual(out["new"]["residual"], 90)
        self.assertEqual(out["new"]["latency_ms"]["p95"], 11)
        for pair in data["pairs"]:
            pair["old"], pair["new"] = pair["new"], pair["old"]
        other = judge.paired_report(data)
        self.assertEqual(other["hec"], 4.5)
        self.assertAlmostEqual(out["htr"] * other["htr"], 1)

    def test_rejection_retains_cost(self):
        data = study(2)
        first, last = data["pairs"]
        first["new"]["cost"] = 10
        last["new"].update(cost=90, gates=dict(last["new"]["gates"], math="FAIL"))
        pin = judge.digest([data["plan"], judge.POLICY])
        result = judge.evaluate(data, pin)
        self.assertEqual(result["decision"], "REJECT")
        new = result["comparison"]["new"]
        self.assertEqual([new[k] for k in ("total", "cps", "qae")], [100, 100, 0.01])
        last["new"].pop("cost")
        report = judge.paired_report(data)
        self.assertIsNone(report["htr"])
        self.assertEqual(report["new"]["observed_cost"], 10)
        self.assertIsNone(report["new"]["cps"])

    def test_zero_and_unknown(self):
        data = study(1)
        p = data["pairs"][0]
        p["old"]["cost"] = 0
        p["new"]["success"] = None
        result = judge.paired_report(data)
        self.assertIsNone(result["htr"])
        self.assertIsNone(result["cr"])
        self.assertEqual(result["hec"], 1)
        self.assertIsNone(result["new"]["qae"])

    def test_power_by_direct_tail_bound(self):
        import math

        from control import required_pairs

        p = study(1)["plan"]
        p["review"] = {"expected": dict(quality=0, success=0, saving=99, success_abs=1)}
        n = required_pairs(p, 0.05)

        # Invert the original tail inequality by search, without using minimum().
        def sufficient(size):
            for width, gap in [(2, 0.2), (2, 0.2), (200, 98), (1, 0.2)]:
                radius = width * math.sqrt(math.log(80) / (2 * size))
                if (
                    radius >= gap
                    or math.exp(-2 * size * ((gap - radius) / width) ** 2) > 0.05
                ):
                    return False
            return True

        self.assertEqual(n, 1 + next(i for i in range(1, 1000) if sufficient(i)))
