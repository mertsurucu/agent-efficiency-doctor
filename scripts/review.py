"""Generate a private, content-free Markdown summary on stdout from doctor output."""

import json
import sys


def render(x):
    if x.get("schema_version") != "1":
        raise ValueError()
    v = x.get("value") or {}
    fields = (
        "count",
        "reused",
        "skipped",
        "broken",
        "observations",
        "parse_errors",
        "first_reported_input",
        "peak_reported_input",
        "tool_calls",
        "repeat_candidates",
        "command_bytes",
        "input",
        "cached",
        "uncached",
        "total",
        "coverage",
    )
    status = x["status"]
    if status not in (
        "PASS",
        "INCONCLUSIVE",
        "ACCEPT",
        "REJECT",
        "BLOCKED",
        "REVISE_AND_RETEST",
    ):
        raise ValueError()
    yield "# Doctor · " + status
    for k in fields:
        if k in v and (type(v[k]) in (int, float) or v[k] is None):
            yield "- " + k + " " + ("UNKNOWN" if v[k] is None else str(v[k]))
    for k, m in [
        ("granularity", "best"),
        ("partition", "cost"),
        ("roi", "net"),
        ("saving", "lcb"),
        ("quality", "lcb"),
    ]:
        if k in v and type(v[k].get(m)) in (float, int):
            yield "- " + k + " " + m + " " + str(v[k][m])
    if "comparison" in v:
        report = v["comparison"]
        yield (
            "Independent verification passed."
            if v.get("verified_acceptance") is True
            else "No verified acceptance."
        )
        for k in ("assigned", "htr", "hec", "cr"):
            value = report.get(k)
            yield f"- {k} {value}" if type(value) in (float, int) else f"- {k} UNKNOWN"
        for arm in ("old", "new"):
            for k in (
                "total",
                "missing_cost",
                "failed_gates",
                "unknown_outcomes",
                "cps",
                "qae",
                "residual",
            ):
                value = report.get(arm, {}).get(k)
                if type(value) in (int, float):
                    yield f"- {arm} {k} {value}"
    if "exposure" in v:
        data = v["exposure"]
        for field in ("distinct", "episode", "same_request", "outside"):
            value = data.get(field)
            if type(value) in (float, int):
                yield f"- {field} {value}"
        net = (data.get("recovery") or {}).get("net")
        yield f"- recovery net {net}" if type(net) is int else "- recovery net UNKNOWN"
    if "work" in v:
        for group in ("independent", "coupled"):
            result = v["work"]["groups"].get(group, {})
            for field in (
                "delta_cost",
                "delta_seconds",
                "delta_success",
                "success_slope",
            ):
                value = result.get(field)
                if type(value) in (int, float):
                    yield f"- {group} {field} {value}"
    if v.get("synthetic"):
        yield "Synthetic scenario only."
    yield "Check evidence coverage and critical gates before comparing. No change applied."


def assignment(row, task, seen):
    """Measure exclusive agent work and human activity on one elapsed clock."""
    from models import counts, key, require

    wall = row["seconds"]
    counts(wall, row["charges"], row["inherited_tokens"], row["duplicates"])
    require(row["task"] == task and row["complete"] is True)
    require(row["outcome"] in ("accepted", "failed", "abandoned"))
    require(type(row["merge_error"]) is bool)
    totals = dict(
        seconds=wall,
        cost=0,
        child_cost=0,
        agent_seconds=0,
        child_seconds=0,
        children=0,
        interrupted=0,
        accepted=int(row["outcome"] == "accepted"),
        abandoned=int(row["outcome"] == "abandoned"),
        merge_errors=int(row["merge_error"]),
        inherited_tokens=row["inherited_tokens"],
        duplicates=row["duplicates"],
    )
    nodes = set()
    require(type(row["agents"]) is list and row["agents"])
    for agent in row["agents"]:
        node = key(agent["id"])
        require(node not in nodes)
        child = bool(nodes)
        require(agent["parent"] in nodes if child else agent["parent"] is None)
        nodes.add(node)
        require(type(agent["interrupted"]) is bool)
        totals["children"] += child
        totals["interrupted"] += child and agent["interrupted"]
        require(type(agent["spans"]) is list and agent["spans"])
        end = 0
        for charge, start, stop, cost in agent["spans"]:
            counts(start, stop, cost)
            require(end <= start <= stop <= wall and key(charge) not in seen)
            seen.add(charge)
            end = stop
            totals["cost"] += cost
            totals["agent_seconds"] += stop - start
            if child:
                totals["child_seconds"] += stop - start
                totals["child_cost"] += cost
    if row["human"] is not None:
        require(type(row["human"]) is list)
        totals.update(review_seconds=0, rework_seconds=0)
        ends = {}
        for person, kind, start, stop in row["human"]:
            counts(start, stop)
            require(kind in ("review", "rework"))
            require(ends.get(key(person), 0) <= start <= stop <= wall)
            ends[person] = stop
            totals[kind + "_seconds"] += stop - start
    return totals


def work(pairs, assigned, cap):
    """Matched descriptive E3/E10 contrasts. No automatic decision."""
    from collections import Counter

    from models import counts, key, require

    counts(assigned, cap)
    require(assigned == len(pairs) > 0)
    tasks, charges, groups = set(), set(), {}
    for pair in pairs:
        task = key(pair["task"])
        group = pair["group"]
        require(group in ("independent", "coupled") and task not in tasks)
        tasks.add(task)
        result = groups.setdefault(group, dict(old=Counter(), new=Counter()))
        for arm in ("old", "new"):
            before = len(charges)
            row = pair[arm]
            values = assignment(row, task, charges)
            require(len(charges) - before == row["charges"] > 0)
            totals = result[arm]
            totals.update(values)
            totals["assigned"] += 1
            totals["human_observed"] += row["human"] is not None
            totals["max_seconds"] = max(totals["max_seconds"], row["seconds"])
    within = sum(g["new"]["cost"] for g in groups.values()) <= cap
    for result in groups.values():
        old, new = result["old"], result["new"]
        n = old["assigned"]
        for totals in (old, new):
            totals["active_minutes_per_assignment"] = (
                (totals["review_seconds"] + totals["rework_seconds"]) / (60 * n)
                if totals["human_observed"] == n
                else None
            )
        dc = new["cost"] - old["cost"]
        ds = new["accepted"] - old["accepted"]
        result.update(
            delta_success=ds / n,
            delta_cost=dc / n,
            delta_seconds=(new["seconds"] - old["seconds"]) / n,
            success_slope=ds / dc if dc > 0 and within else None,
        )
    return dict(within_cap=within, groups=groups)


if __name__ == "__main__":
    try:
        print("\n".join(render(json.load(sys.stdin))))
    except Exception:
        sys.exit("Invalid input")
