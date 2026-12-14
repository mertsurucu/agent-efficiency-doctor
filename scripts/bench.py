"""Static content assertions. No host activation, quality or billing inference."""

import hashlib
import json
import random
import sys
import time
from pathlib import Path

from doctor import ROOT
from judge import digest
from models import require

RUNTIME = (
    "SKILL.md",
    "config/policy.json",
    "scripts/bench.py",
    "scripts/catalog.py",
    "scripts/control.py",
    "scripts/doctor.py",
    "scripts/judge.py",
    "scripts/ledger.py",
    "scripts/models.py",
    "scripts/review.py",
    "scripts/tokens.py",
    "references/models.md",
    "references/operations.md",
    "references/optimization.md",
    "references/proofs.md",
    "references/sources.md",
    "references/validation.md",
)
DESIGN = (
    "benchmarks/manifest.json",
    "benchmarks/probes.json",
    "benchmarks/expected.json",
)


def snapshot(root=None, paths=RUNTIME):
    """Hash only declared payload files. Never traverse local session data."""
    root = ROOT if root is None else root
    files = {}
    for name in paths:
        path = root / name
        require(
            path.is_file()
            and not path.is_symlink()
            and path.resolve().is_relative_to(root.resolve())
        )
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def release_snapshot(root=ROOT):
    """Hash the explicitly distributed source set, including research and tests."""
    paths = json.loads((root / "benchmarks/release.json").read_text())
    require("benchmarks/release.json" in paths)
    require(len(paths) == len(set(paths)) and set(RUNTIME + DESIGN) <= set(paths))
    require(
        all(
            not Path(name).is_absolute() and ".." not in Path(name).parts
            for name in paths
        )
    )
    return snapshot(root, paths)


def replay(pin, design_pin=None):
    """The one-argument form keeps the original six comparisons."""
    require(digest(snapshot()) == pin)
    if design_pin is not None:
        require(digest(snapshot(paths=DESIGN)) == design_pin)
    plan = json.loads((ROOT / DESIGN[0]).read_text())
    probes = json.loads((ROOT / DESIGN[1]).read_text())
    oracle = json.loads((ROOT / DESIGN[2]).read_text())
    cases = plan["dataset"] + probes
    require(len(cases) == len(oracle) and {case[1] for case in cases} == set(oracle))
    gen = random.Random(plan["seed"])
    blocks = {
        Path(name).stem: (ROOT / name).read_bytes()
        for name in RUNTIME
        if name.startswith("references/")
    }
    blocks["entry"] = (ROOT / "SKILL.md").read_bytes()
    full = blocks["entry"] + b"".join(v for k, v in blocks.items() if k != "entry")
    out = []
    for split, name, needed in cases if design_pin is not None else plan["dataset"]:
        keys = ["base", "candidate"]
        gen.shuffle(keys)
        expected = oracle[name]
        for arm in keys:
            start = time.perf_counter_ns()
            if arm == "base":
                body = full if name != "unrelated" else b""
            else:
                body = (
                    b""
                    if needed is None
                    else blocks["entry"] + b"".join(blocks[i] for i in needed)
                )
            passed = (
                all(blocks[key] in body for key in expected) if expected else not body
            )
            out.append(
                dict(
                    split=split,
                    task=name,
                    arm=arm,
                    bytes=len(body),
                    ns=time.perf_counter_ns() - start,
                    content=passed,
                )
            )
    return dict(
        schema_version="1",
        units="bytes and local assembly+check ns",
        source=pin,
        design_pin=design_pin,
        status="INCONCLUSIVE" if all(x["content"] for x in out) else "FAIL",
        warnings=["Static coverage only. No actual activation or quality measurement."],
        value=out,
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        files = snapshot()
        result = dict(
            files=files, pin=digest(files), design_pin=digest(snapshot(paths=DESIGN))
        )
    elif sys.argv[1:] == ["--release"]:
        result = dict(release_pin=digest(release_snapshot()))
    else:
        result = replay(*sys.argv[1:])
    print(json.dumps(result))
    if result.get("status") == "FAIL":
        sys.exit(1)
