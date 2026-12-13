"""Validate usage records and summarize supported Codex events locally."""

import json

from judge import digest
from models import pos, ratio, require


def usage(x):
    v = [x[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens")]
    require(all(type(i) is int and i >= 0 for i in v))
    i, c, o = v
    require(c <= i)
    r = x.get("reasoning_output_tokens")
    if r is not None:
        require(type(r) is int and 0 <= r <= o)
    return v + [r]


def ledger(rows):
    require(isinstance(rows, list))
    seen = {}
    prev = {}
    calls = []
    excluded = duplicates = resets = 0
    for row in rows:
        try:
            require(
                isinstance(row, dict)
                and row["kind"] in ("physical", "counter")
                and row["subset"] is True
            )
            key = row["id"]
            require(isinstance(key, str) and key)
            if key in seen:
                require(seen[key] == digest(row))
                duplicates += 1
                continue
            u = usage(row)
            if row["kind"] == "counter":
                stream = row["stream"]
                prior = prev.get(stream)
                if prior and row.get("reset") is not True:
                    u = [
                        a - b if a is not None and b is not None else None
                        for a, b in zip(u, prior)
                    ]
                    require(
                        all(v is None or v >= 0 for v in u)
                        and u[1] <= u[0]
                        and (u[3] is None or u[3] <= u[2])
                    )
                else:
                    require(row.get("zero_origin") is True)
                    if prior:
                        resets += 1
                prev[stream] = usage(row)
            seen[key] = digest(row)
            calls.append(u)
        except (ValueError, TypeError, KeyError, OverflowError):
            excluded += 1
    result = dict(
        included=len(calls), excluded=excluded, duplicates=duplicates, resets=resets
    )
    if excluded or len({row.get("kind") for row in rows if isinstance(row, dict)}) > 1:
        return dict(
            result,
            total=None,
            coverage="AMBIGUOUS",
            warning="Resolve exclusions or separate physical and cumulative sources",
        )
    if not calls:
        return dict(result, total=None)
    i, c, o = [sum(x) for x in list(zip(*calls))[:3]]
    return dict(
        result,
        total=i + o,
        input=i,
        cached=c,
        uncached=i - c,
        output=o,
        cache_share=ratio(c, i),
        reasoning=sum(x[3] for x in calls)
        if all(x[3] is not None for x in calls)
        else None,
    )


def charge(u, prices, other=0):
    pos(*prices, other)
    require(len(prices) == 3)
    return (
        sum(a * b for a, b in zip([u["uncached"], u["cached"], u["output"]], prices))
        / 1e6
        + other
    )


def profile(file):
    seen = set()
    rows = []
    bad = skip = dup = compact = tool = repeat = errors = 0
    last = None
    sizes = []
    first = None
    peak = None
    fail = 0
    for line in file:
        try:
            d = json.loads(line)
            k = d["type"]
            p = d.get("payload", {})
            if k == "item.completed" and d["item"].get("type") == "command_execution":
                item = d["item"]
                key = digest(item.get("command"))
                tool += 1
                repeat += key in seen
                seen.add(key)
                if item.get("exit_code") is not None:
                    fail += int(item["exit_code"] != 0)
                if isinstance(item.get("aggregated_output"), str):
                    sizes.append(len(item["aggregated_output"].encode()))
                continue
            if k == "compacted":
                compact += 1
                continue
            if k == "response_item" and p.get("type") in (
                "function_call",
                "custom_tool_call",
            ):
                key = digest([p.get("name"), p.get("arguments", p.get("input"))])
                repeat += key in seen
                seen.add(key)
                tool += 1
                continue
            if k == "event_msg" and p.get("type") == "token_count" and p.get("info"):
                info = p["info"]
                u = usage(info["total_token_usage"])
                if info.get("last_token_usage"):
                    current = usage(info["last_token_usage"])[0]
                    if first is None:
                        first = current
                    peak = max(peak or 0, current)
                if last == u:
                    dup += 1
                    continue
                if last and any(a < b for a, b in zip(u[:3], last[:3])):
                    errors += 1
                last = u
            elif k == "turn.completed":
                u = usage(d["usage"])
            else:
                skip += 1
                continue
            rows.append(u)
        except (AttributeError, TypeError, KeyError, ValueError, OverflowError):
            bad += 1
    return dict(
        first_reported_input=first,
        peak_reported_input=peak,
        command_bytes=sum(sizes) if sizes else None,
        nonzero_commands=fail if sizes else None,
        observations=len(rows),
        first_counter=rows[0] if rows else None,
        last_counter=rows[-1] if rows else None,
        parse_errors=bad,
        excluded=skip,
        duplicate_snapshots=dup,
        decreases=errors,
        compactions=compact,
        tool_calls=tool if tool else None,
        repeat_candidates=repeat if tool else None,
        total=None,
    )
