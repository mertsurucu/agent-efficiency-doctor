"""Offline E7/E7b analysis of externally collected, matched trials. Never route work."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from doctor import safe_file
from models import counts, key, require


def analyze(plan, rows):
    """Use integer charges and probability basis points. Report observed risk separately."""
    experiment = plan["experiment"]
    require(experiment in ("E7", "E7b"))
    fields = (
        "provider",
        "fixed",
        "worker",
        "effort",
        "candidate_effort",
        "domain",
        "policy_id",
    )
    require(type(plan["families"]) is list and type(rows) is list)
    for name in fields:
        key(plan[name])
    if experiment == "E7":
        require(
            plan["fixed"] == plan["worker"]
            and plan["effort"] != plan["candidate_effort"]
        )
    else:
        require(
            plan["fixed"] != plan["worker"]
            and plan["effort"] == plan["candidate_effort"]
        )
    for name in ("setup", "loss", "min_cases", "max_error_bp", "min_recall_bp"):
        counts(plan[name])
    require(0 < plan["min_recall_bp"] <= 10000 and plan["max_error_bp"] < 10000)
    families = set(map(key, plan["families"]))
    n = len(rows)
    require(n == len(families) == len(plan["families"]) and n >= plan["min_cases"] > 0)
    fixed = worker = verifier = fallback = escalations = misses = caught = 0
    residual = fixed_errors = squared = expected = retries = worst = 0
    bins = {}
    for row in rows:
        require(row["family"] in families)
        families.remove(row["family"])
        for name in fields:
            require(row[name] == plan[name])
        for name in (
            "drift_free",
            "supported",
            "critical_pass",
            "verified",
            "complete",
        ):
            require(row[name] is True)
        for name in ("worker_miss", "fixed_miss", "escalated", "final_miss"):
            require(type(row[name]) is bool)
        p = row["risk_bp"]
        counts(
            p,
            row["fixed_cost"],
            row["worker_cost"],
            row["verification"],
            row["fallback"],
            row["retry_cost"],
        )
        require(p <= 10000)
        if not row["escalated"]:
            require(row["fallback"] == 0 and row["worker_miss"] == row["final_miss"])
        fixed += row["fixed_cost"]
        worker += row["worker_cost"]
        verifier += row["verification"]
        retries += row["retry_cost"]
        fallback += row["fallback"]
        worst = max(
            worst,
            sum(
                row[k]
                for k in ("worker_cost", "verification", "retry_cost", "fallback")
            ),
        )
        escalations += row["escalated"]
        misses += row["worker_miss"]
        caught += row["worker_miss"] and row["escalated"]
        residual += row["final_miss"]
        fixed_errors += row["fixed_miss"]
        expected += p
        error = p - 10000 * row["final_miss"]
        squared += error * error
        bucket = min(9, p // 1000)
        bins[bucket] = bins.get(bucket, 0) + error
    gap = sum(map(abs, bins.values()))
    require(misses > 0 and caught * 10000 >= misses * plan["min_recall_bp"])
    require(gap <= n * plan["max_error_bp"])
    total = worker + verifier + retries + fallback + plan["setup"]
    return dict(
        decision="INCONCLUSIVE",
        assigned=n,
        fixed=fixed,
        candidate=total,
        worker=worker,
        verification=verifier,
        retries=retries,
        fallback=fallback,
        setup=plan["setup"],
        worst_variable=worst,
        escalation_rate=escalations / n,
        recall=caught / misses,
        conditional_fallback=fallback / escalations if escalations else None,
        brier=squared / (n * 10000**2),
        calibration_error=gap / (10000 * n),
        delta_success=(fixed_errors - residual) / n,
        observed_net=fixed - total + plan["loss"] * (fixed_errors - residual),
        expected_net_bp_units=(fixed - total) * 10000
        + plan["loss"] * (fixed_errors * 10000 - expected),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("rows")
    parser.add_argument(
        "--pin", required=True, help="Precommitted SHA-256 of exact plan bytes"
    )
    args = parser.parse_args()
    try:
        raw = safe_file(args.plan).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == args.pin)
        result = analyze(json.loads(raw), json.loads(safe_file(args.rows).read_bytes()))
        print(json.dumps(result, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, OverflowError, RecursionError):
        print('{"decision":"BLOCKED","policy":"fixed"}')
        return 2


if __name__ == "__main__":
    sys.exit(main())
