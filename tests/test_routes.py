"""Mutation checks against assertions stored separately from the route plan."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import bench
from judge import digest


class Routes(unittest.TestCase):
    def test_controls(self):
        pin = digest(bench.snapshot())
        self.assertEqual(len(bench.replay(pin)["value"]), 12)
        plan = digest(bench.snapshot(paths=bench.DESIGN))
        result = bench.replay(pin, plan)
        self.assertEqual(len(result["value"]), 16)
        self.assertTrue(all(x["content"] for x in result["value"]))
        self.assertEqual(
            [x["bytes"] for x in result["value"] if x["task"] == "unrelated"], [0, 0]
        )

    def test_omission_and_incorrect_activation(self):
        real = bench.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in bench.RUNTIME + bench.DESIGN:
                (root / name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(real / name, root / name)
            pin = digest(bench.snapshot(root))
            (root / "docs").mkdir()
            (root / "docs/research.md").write_text("extra research")
            self.assertEqual(pin, digest(bench.snapshot(root)))
            with patch.object(bench, "ROOT", root):
                old = digest(bench.snapshot(root, bench.DESIGN))
                path = root / "benchmarks/probes.json"
                probes = json.loads(path.read_text())
                probes[0][2] = []
                probes[1][2] = []
                path.write_text(json.dumps(probes))
                with self.assertRaises(ValueError):
                    bench.replay(pin, old)
                result = bench.replay(pin, digest(bench.snapshot(root, bench.DESIGN)))
                self.assertEqual(result["status"], "FAIL")
                self.assertEqual(
                    {x["task"] for x in result["value"] if not x["content"]},
                    {"cleanup", "unrelated"},
                )
