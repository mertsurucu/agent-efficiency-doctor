"""Static payload replay, not an LLM quality test."""

import hashlib
import json
import random
import sys
import time

from doctor import ROOT
from judge import digest
from models import require


def snapshot():
    return {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(ROOT.rglob("*"))
        if p.is_file() and p.suffix in (".md", ".py", ".json")
    }


def replay(pin):
    require(digest(snapshot()) == pin)
    plan = json.loads((ROOT / "benchmarks/manifest.json").read_text())
    gen = random.Random(plan["seed"])
    entry = (ROOT / "SKILL.md").read_bytes()
    refs = {p.stem: p.read_bytes() for p in sorted((ROOT / "references").glob("*.md"))}
    base = entry + b"".join(refs.values())
    out = []
    for split, name, needed in plan["dataset"]:
        keys = ["base", "candidate"]
        gen.shuffle(keys)
        for k in keys:
            start = time.perf_counter_ns()
            body = base if k == "base" else entry + b"".join(refs[i] for i in needed)
            passed = entry in body and all(refs[i] in body for i in needed)
            duration = time.perf_counter_ns() - start
            out.append(
                dict(
                    split=split,
                    task=name,
                    arm=k,
                    bytes=len(body),
                    ns=duration,
                    content=passed,
                )
            )
    return dict(
        schema_version="1",
        units="bytes and local assembly+check ns",
        source=pin,
        status="INCONCLUSIVE",
        warnings=["synthetic routes, no model"],
        value=out,
    )


if __name__ == "__main__":
    files = snapshot() if len(sys.argv) == 1 else None
    print(
        json.dumps(
            replay(sys.argv[1])
            if len(sys.argv) > 1
            else dict(files=files, pin=digest(files))
        )
    )
