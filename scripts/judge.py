"""Independent, fixed-sample evaluator. All missing values block acceptance."""

import hashlib
import json
import math as m
from pathlib import Path
from statistics import NormalDist, mean, stdev

from models import pos, prob, ratio, require

POLICY = json.loads(
    (Path(__file__).resolve().parents[1] / "config/policy.json").read_text()
)


def digest(o):
    return hashlib.sha256(
        json.dumps(o, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def score(values, weights):
    prob(*weights.values())
    require(m.isclose(sum(weights.values()), 1, rel_tol=1e-12))
    s = c = 0
    for key, w in weights.items():
        v = values.get(key)
        if v is not None:
            prob(v)
            s += v * w
            c += w
    return dict(
        coverage=c,
        lower=s,
        upper=min(1, s + 1 - c),
        quality=s if all(values.get(k) is not None for k in weights) else None,
    )


def gates(g):
    v = [g.get(k) for k in POLICY["gates"]]
    return (
        "FAIL"
        if "FAIL" in v
        else "PASS"
        if all(x == "PASS" for x in v)
        else "INCONCLUSIVE"
    )


def efficiency(rows):
    # Each row contains quality, success, gate status and inclusive cost.
    total = valid = good = 0
    for q, s, g, c in rows:
        prob(q)
        pos(c)
        require(type(s) is bool and g in ("PASS", "FAIL", "INCONCLUSIVE"))
        total += c
        valid += int(s and g == "PASS")
        good += q * (s and g == "PASS")
    return dict(
        eta1000=ratio(1000 * good, total),
        per_success=ratio(total, valid),
        success_efficiency=ratio(valid, total),
    )


def sample(sd, distance, alpha, power, two=False):
    pos(sd, distance)
    require(0 < alpha < 0.5 and 0.5 < power < 1)
    z = NormalDist().inv_cdf
    return (
        m.ceil(((z(1 - alpha / (2 if two else 1)) + z(power)) * sd / distance) ** 2)
        if distance and sd
        else None
    )


def bound(ds, width, a):
    require(ds and width > 0 and 0 < a < 1)
    mu = mean(ds)
    s = stdev(ds) if len(ds) > 1 else None
    h = width * m.sqrt(-m.log(a) / (2 * len(ds)))
    return dict(mean=mu, sd=s, dz=ratio(mu, s), lcb=mu - h, ucb=mu + h)


def decision(data, pin):
    out = dict(decision="INCONCLUSIVE")
    p = data["plan"]
    pairs = data["pairs"]
    if not pin or digest([p, POLICY]) != pin:
        return out
    ids = p["ids"]
    if not ids or len(ids) != len(set(ids)) or [x["id"] for x in pairs] != ids:
        return out
    if any(gates(x["new"].get("gates", {})) == "FAIL" for x in pairs):
        return dict(decision="REJECT")
    w = POLICY["task_weights"]
    floor = p["floor"]
    require(set(floor) == set(w))
    prob(*floor.values(), p["epsilon"], p["success_margin"], p["min_success"])
    cap = p["cap"]
    pos(cap, p["saving_min"])
    require(cap > 0 and type(p["candidates"]) is int and p["candidates"] >= 1)
    arms = [[], []]
    for pair in pairs:
        for i, k in enumerate(["old", "new"]):
            x = pair[k]
            q = score(x["scores"], w)["quality"]
            if (
                gates(x.get("gates", {})) != "PASS"
                or q is None
                or type(x.get("success")) is not bool
            ):
                return out
            if i and any(x["scores"][j] < floor[j] for j in w):
                return dict(decision="REVISE_AND_RETEST")
            pos(x["cost"])
            require(x["cost"] <= cap)
            arms[i].append((q, x["success"], "PASS", x["cost"]))
    old, new = arms
    a = POLICY["alpha"] / (4 * p["candidates"])
    for key, i, sign, width in [
        ("quality", 0, 1, 2),
        ("success", 1, 1, 2),
        ("saving", 3, -1, 2 * cap),
    ]:
        out[key] = bound([sign * (y[i] - x[i]) for x, y in zip(old, new)], width, a)
    out["success_abs"] = bound([int(x[1]) for x in new], 1, a)
    out["efficiency"] = list(map(efficiency, arms))
    out["criterion_delta"] = {
        k: mean(x["new"]["scores"][k] - x["old"]["scores"][k] for x in pairs) for k in w
    }
    if not all(
        p.get(k) is True
        for k in (
            "independent",
            "fixed_sample",
            "powered",
            "heldout",
            "comparable",
            "reviewed",
        )
    ):
        return out
    if any(out["criterion_delta"][k] < 0 for k in p.get("critical", list(w))):
        return dict(out, decision="REVISE_AND_RETEST")
    for k, t in [
        ("quality", -p["epsilon"]),
        ("success", -p["success_margin"]),
        ("saving", p["saving_min"]),
        ("success_abs", p["min_success"]),
    ]:
        if out[k]["lcb"] <= t:
            return out
    return dict(out, decision="ACCEPT")


def calibration(gold, observed):
    require(
        gold
        and len(gold) == len(observed)
        and all(type(x) is bool for x in gold + observed)
    )
    tp = sum(a and b for a, b in zip(gold, observed))
    fp = sum(observed) - tp
    fn = sum(gold) - tp
    return dict(
        accuracy=1 - (fp + fn) / len(gold),
        far=ratio(fp, len(gold) - sum(gold)),
        frr=ratio(fn, sum(gold)),
        precision=ratio(tp, sum(observed)),
        recall=ratio(tp, sum(gold)),
    )


def summary(values):
    require(values)
    pos(*values)
    a = sorted(values)
    return dict(
        mean=mean(a),
        sd=stdev(a) if len(a) > 1 else None,
        minimum=a[0],
        **{"p" + str(i): a[m.ceil(i * len(a) / 100) - 1] for i in [5, 50, 95]},
    )


def evaluate(data, pin, public_key=None, directory=None):
    """Retain the statistical result separately from evidence authentication."""
    from control import verify_evidence

    try:
        out = decision(data, pin)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError):
        out = {"decision": "BLOCKED"}
    strict = (
        "review" in data["plan"]
        or any(x is not None for x in (public_key, directory))
        or "signature" in data
    )
    verification = {"status": "UNVERIFIED"}
    if strict:
        try:
            require(public_key and directory)
            verification = verify_evidence(data, pin, public_key, directory)
        except ImportError:
            verification = {"status": "DEPENDENCY_MISSING"}
        except (
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            OSError,
            ArithmeticError,
        ):
            verification = {"status": "INVALID_EVIDENCE"}
        if verification["status"] != "PASS" and out["decision"] == "ACCEPT":
            out["decision"] = "INCONCLUSIVE"
    out["verification"] = verification
    out["verified_acceptance"] = (
        verification["status"] == "PASS" and out["decision"] == "ACCEPT"
    )
    try:
        out["comparison"] = paired_report(data, verification["status"] == "PASS")
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError):
        out["comparison"] = {"status": "INCOMPLETE"}
        if out["decision"] == "ACCEPT":
            out.update(decision="INCONCLUSIVE", verified_acceptance=False)
    return out


def paired_report(data, verified=False):
    """Describe every assigned task, even when a gate rejects the candidate."""
    plan, pairs = data["plan"], data["pairs"]
    ids = plan["ids"]
    require(ids and len(ids) == len(set(ids)) and ids == [p["id"] for p in pairs])
    report = {"assigned": len(ids), "scope": "configuration"}
    controls = plan.get("controls", {})
    required = {
        "model",
        "endpoint",
        "effort",
        "tools",
        "cache",
        "pricing",
        "retry",
        "environment",
        "repository",
        "instructions",
        "window",
        "budget",
    }
    if verified and plan.get("comparable") is True and set(controls) == {"old", "new"}:
        old, new = controls["old"], controls["new"]
        if (
            required <= old.keys()
            and old == new
            and all(isinstance(old[k], str) and old[k].strip() for k in required)
        ):
            report["scope"] = "matched_harness"
    for arm in ("old", "new"):
        valid = []
        costs = []
        latency = []
        attributed = []
        quality = []
        successes = unknown = failed = 0
        for pair in pairs:
            row = pair[arm]
            cost = row.get("cost")
            if cost is not None:
                pos(cost)
                costs.append(cost)
                known = row.get("attributed")
                if known is not None:
                    pos(known)
                    require(known <= cost)
                    attributed.append(known)
            if row.get("latency_ms") is not None:
                pos(row["latency_ms"])
                latency.append(row["latency_ms"])
            gate = gates(row.get("gates", {}))
            failed += gate == "FAIL"
            success = row.get("success")
            if (
                gate != "FAIL"
                and success is not False
                and (gate != "PASS" or success is not True)
            ):
                unknown += 1
                continue
            win = gate == "PASS" and success is True
            successes += win
            q = score(row.get("scores", {}), POLICY["task_weights"])["quality"]
            if q is not None:
                quality.append(q)
            if cost is not None and (q is not None or not win):
                valid.append((q or 0, win, gate, cost))
        n = len(ids)
        total = m.fsum(costs) if len(costs) == n else None
        details = dict(
            total=total,
            observed_cost=m.fsum(costs),
            missing_cost=n - len(costs),
            failed_gates=failed,
            unknown_outcomes=unknown,
            verified_successes=successes,
            mean_quality=mean(quality) if len(quality) == n else None,
            latency_ms=summary(latency) if len(latency) == n else None,
            missing_latency=n - len(latency),
            attributed=None,
            residual=None,
            cps=ratio(total, successes) if total is not None and not unknown else None,
            qae=None,
        )
        if len(valid) == n:
            stats = efficiency(valid)
            details["cps"] = stats["per_success"]
            eta = stats["eta1000"]
            details["qae"] = eta / 1000 if eta is not None else None
        if len(attributed) == n:
            details.update(
                attributed=m.fsum(attributed), residual=total - m.fsum(attributed)
            )
        report[arm] = details
    base, candidate = report["old"]["total"], report["new"]["total"]
    report.update(htr=None, hec=None, cr=None)
    if base is not None and candidate is not None:
        delta = m.fsum(p["new"]["cost"] - p["old"]["cost"] for p in pairs)
        report.update(
            htr=ratio(candidate, base), hec=delta / len(ids), cr=ratio(-delta, base)
        )
    return report
