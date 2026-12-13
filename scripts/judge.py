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
