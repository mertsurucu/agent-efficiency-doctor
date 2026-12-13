"""Exercise the CLI without relying on an installed agent."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Portability(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "config.toml").write_text("invalid = [")
        entry = self.root / "sample" / "SKILL.md"
        entry.parent.mkdir()
        entry.write_text(
            "---\nname: sample\ndescription: Example\n---\n[missing](a.md)"
        )

    def invoke(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, "-B", "scripts/doctor.py", *args],
            env=dict(os.environ, CODEX_HOME=str(self.root)),
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, code, proc.stdout)
        return json.loads(proc.stdout)["value"]

    def test_isolated_catalog(self):
        report = self.invoke("quick", "--skills-dir", self.root)
        self.assertEqual((report["count"], report["broken"]), (1, 1))
        self.assertNotIn("config_hash", report["metadata"])
        results = self.invoke("candidates", "--skills-dir", self.root)
        self.assertEqual([x["name"] for x in results["skills"]], ["sample"])

    def test_no_fallback(self):
        self.assertIsNone(
            self.invoke("quick", "--skills-dir", self.root / "absent", code=2)
        )

    def test_self_ignores_user_config(self):
        self.assertEqual(self.invoke("quick", "--scope", "self")["count"], 1)

    def test_documented_examples(self):
        self.assertEqual(self.invoke("ledger", "benchmarks/usage.json")["total"], 120)
        result = self.invoke("deep", "benchmarks/example.json")
        self.assertEqual(result["granularity"]["best"], 20)
        self.assertEqual(result["partition"]["cost"], 485)
        self.assertEqual(result["roi"]["net"], -55)
