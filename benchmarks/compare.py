"""Run from either checkout root. Inputs are synthetic and identical across arms."""

import json
import statistics
import sys
import timeit
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "scripts"))
import bench
import judge
import ledger
import models

command = json.dumps(
    {"type": "item.completed", "item": {"type": "command_execution", "exit_code": 1}}
)
event = json.dumps(
    {
        "type": "turn.completed",
        "usage": {"input_tokens": 100, "cached_input_tokens": 40, "output_tokens": 20},
    }
)
lines = [command, event] * 2500
rows = [
    dict(
        kind="physical",
        id=str(i),
        subset=True,
        input_tokens=100,
        cached_input_tokens=40,
        output_tokens=20,
    )
    for i in range(2500)
]
p = ledger.profile([command, command])
print("missing", p["repeat_candidates"], p["nonzero_commands"])
print("decimal", models.roi(3, 0.1, 0.1 + 0.2, 0), models.roi(3, 0.3, 0.9, 0))
for name, fn in [
    ("profile", lambda: ledger.profile(lines)),
    ("ledger", lambda: ledger.ledger(rows)),
    ("snapshot", bench.snapshot),
]:
    fn()
    samples = timeit.repeat(fn, number=1, repeat=11)
    tracemalloc.start()
    result = fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(
        name,
        round(statistics.median(samples) * 1000, 3),
        peak,
        result.get("total"),
        result.get("observations"),
    )
runs = bench.replay(judge.digest(bench.snapshot()))["value"]
print(
    len(runs),
    sum(x["content"] for x in runs),
    [sum(x["bytes"] for x in runs if x["arm"] == arm) for arm in ("base", "candidate")],
)
