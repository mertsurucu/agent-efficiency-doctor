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
    if v.get("synthetic"):
        yield "Synthetic scenario only."
    yield "Check evidence coverage and critical gates before comparing. No change applied."


if __name__ == "__main__":
    try:
        print("\n".join(render(json.load(sys.stdin))))
    except Exception:
        sys.exit("Invalid input")
