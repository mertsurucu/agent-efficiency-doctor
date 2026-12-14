"""Validate usage records and summarize supported Codex events locally."""

import json

from judge import digest
from models import amount, pos, ratio, require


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
    if isinstance(rows, dict):
        return reconcile(rows)
    require(isinstance(rows, list))
    seen = {}
    prev = {}
    i = c = o = reasoning = 0
    kinds = set()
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
                current = u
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
                prev[stream] = current
            seen[key] = digest(row)
            kinds.add(row["kind"])
            i += u[0]
            c += u[1]
            o += u[2]
            reasoning = (
                reasoning + u[3] if reasoning is not None and u[3] is not None else None
            )
        except (ValueError, TypeError, KeyError, OverflowError):
            excluded += 1
    result = dict(
        included=len(seen), excluded=excluded, duplicates=duplicates, resets=resets
    )
    if excluded or len(kinds) > 1:
        return dict(
            result,
            total=None,
            coverage="AMBIGUOUS",
            warning="Resolve exclusions or separate physical and cumulative sources",
        )
    if not seen:
        return dict(result, total=None)
    return dict(
        result,
        total=i + o,
        input=i,
        cached=c,
        uncached=i - c,
        output=o,
        cache_share=ratio(c, i),
        reasoning=reasoning,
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
    observations = exits = measured = keyed = byte_count = 0
    first_counter = last_counter = None
    bad = skip = dup = compact = tool = repeat = errors = 0
    last = None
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
                tool += 1
                command = item.get("command")
                if isinstance(command, str) and command.strip():
                    key = digest(command)
                    repeat += key in seen
                    seen.add(key)
                    keyed += 1
                if type(item.get("exit_code")) is int:
                    exits += 1
                    fail += int(item["exit_code"] != 0)
                if isinstance(item.get("aggregated_output"), str):
                    byte_count += len(item["aggregated_output"].encode())
                    measured += 1
                continue
            if k == "compacted":
                compact += 1
                continue
            if k == "response_item" and p.get("type") in (
                "function_call",
                "custom_tool_call",
            ):
                tool += 1
                args = p.get("arguments", p.get("input"))
                if p.get("name") and args is not None:
                    key = digest([p["name"], args])
                    repeat += key in seen
                    seen.add(key)
                    keyed += 1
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
            observations += 1
            first_counter = first_counter or u
            last_counter = u
        except (AttributeError, TypeError, KeyError, ValueError, OverflowError):
            bad += 1
    return dict(
        first_reported_input=first,
        peak_reported_input=peak,
        command_bytes=byte_count if measured else None,
        nonzero_commands=fail if exits else None,
        observed_exits=exits,
        identified_calls=keyed,
        observations=observations,
        first_counter=first_counter,
        last_counter=last_counter,
        parse_errors=bad,
        excluded=skip,
        duplicate_snapshots=dup,
        decreases=errors,
        compactions=compact,
        tool_calls=tool if tool else None,
        repeat_candidates=repeat if keyed else None,
        total=None,
    )


def normalize(row):
    """Translate a sanitized physical request into disjoint billing quantities."""
    require(isinstance(row, dict) and row["scope"] == "request")
    require(
        row.keys()
        <= {
            "scope",
            "origin",
            "id",
            "attempt",
            "task",
            "agent",
            "parent",
            "input_mode",
            "input_tokens",
            "cached_input_tokens",
            "writes",
            "cache_write_input_tokens",
            "output_tokens",
            "reasoning_output_tokens",
            "total_tokens",
            "sku",
            "date",
            "extras",
        }
    )
    for field in ("id", "origin", "task", "agent"):
        require(isinstance(row[field], str) and row[field].strip())
    require(type(row["attempt"]) is int and row["attempt"] > 0)
    require(row["parent"] is None or isinstance(row["parent"], str) and row["parent"])
    mode = row["input_mode"]
    require(mode in ("inclusive", "exclusive"))
    raw = row["input_tokens"]
    reads = row["cached_input_tokens"]
    writes = row["writes"]
    require(isinstance(writes, dict) and all(isinstance(k, str) and k for k in writes))
    require(all(type(v) is int and v >= 0 for v in (raw, reads, *writes.values())))
    written = sum(writes.values())
    if "cache_write_input_tokens" in row:
        require(
            type(row["cache_write_input_tokens"]) is int
            and row["cache_write_input_tokens"] == written
        )
    total_input = raw if mode == "inclusive" else raw + reads + written
    i, c, o, r = usage(dict(row, input_tokens=total_input))
    require(
        c + written <= i
        and type(row["total_tokens"]) is int
        and row["total_tokens"] == i + o
    )
    return dict(fresh=i - c - written, cached=c, written=written, output=o, reasoning=r)


def reconcile(document):
    """Version 2 accepts complete, disjoint request records only. Never infer lineage."""
    require(
        type(document["version"]) is int
        and document["version"] == 2
        and isinstance(document["requests"], list)
    )
    require(document.keys() <= {"version", "requests", "tariffs", "receipt"})
    seen = {}
    parents = {}
    duplicates = 0
    totals = dict(fresh=0, cached=0, written=0, output=0)
    reasoning = 0
    requests = []
    try:
        require(document["requests"])
        for row in document["requests"]:
            units = normalize(row)
            fingerprint = digest(row)
            key = row["id"]
            if key in seen:
                require(seen[key] == fingerprint)
                duplicates += 1
                continue
            seen[key] = fingerprint
            node = (row["task"], row["agent"])
            parent = (row["task"], row["parent"]) if row["parent"] is not None else None
            require(parents.setdefault(node, parent) == parent)
            for k in totals:
                totals[k] += units[k]
            if units["reasoning"] is None:
                reasoning = None
            elif reasoning is not None:
                reasoning += units["reasoning"]
            if "tariffs" in document:
                requests.append((row, units))
        resolved = set()
        for node in parents:
            path = set()
            while node is not None and node not in resolved:
                require(node not in path and node in parents)
                path.add(node)
                node = parents[node]
            resolved.update(path)
    except (ValueError, TypeError, KeyError, OverflowError):
        return dict(
            version=2,
            total=None,
            coverage="AMBIGUOUS",
            warning="Check counters, identities and lineage",
        )
    uncached = totals["fresh"] + totals["written"]
    inputs = uncached + totals["cached"]
    result = dict(
        totals,
        version=2,
        included=len(seen),
        duplicates=duplicates,
        agents=len(parents),
        input=inputs,
        uncached=uncached,
        reasoning=reasoning,
        total=inputs + totals["output"],
        cache_share=ratio(totals["cached"], inputs),
        coverage="SUPPLIED_REQUESTS",
    )
    if "tariffs" in document:
        try:
            result["billing"] = price(
                requests, document["tariffs"], document.get("receipt")
            )
        except (ValueError, TypeError, KeyError, ArithmeticError):
            result["billing"] = dict(status="UNKNOWN", amount=None)
    return result


def price(requests, tariffs, receipt=None):
    """Use full rates per million. Intervals are half-open calendar dates."""
    from datetime import date
    from decimal import Decimal, localcontext

    require(isinstance(tariffs, list) and tariffs)
    index = {}

    def rate(value):
        number = amount(value)
        require(number >= 0)
        return number

    def money(value):
        # Decimal inputs have at most 64 digits and exponent magnitude 64.
        with localcontext() as ctx:
            ctx.prec = 640
            return format(Decimal(value.numerator) / Decimal(value.denominator), "f")

    currency = tariffs[0]["currency"]
    require(
        isinstance(currency, str)
        and len(currency) == 3
        and currency.isalpha()
        and currency.isupper()
    )
    for item in tariffs:
        require(isinstance(item, dict) and isinstance(item["writes"], dict))
        require(item["currency"] == currency and item["status"] == "effective")
        key = item["sku"]
        require(
            isinstance(key, str)
            and key
            and isinstance(item["source"], str)
            and item["source"]
        )
        start = date.fromisoformat(item["from"])
        end = date.fromisoformat(item["until"])
        require(start < end)
        index.setdefault(key, []).append((start, end, item))
    from bisect import bisect_right

    starts = {}
    for key, epochs in index.items():
        epochs.sort(key=lambda t: t[0])
        require(all(a[1] <= b[0] for a, b in zip(epochs, epochs[1:])))
        starts[key] = [t[0] for t in epochs]
    total = 0
    for row, units in requests:
        key = row["sku"]
        day = date.fromisoformat(row["date"])
        i = bisect_right(starts[key], day) - 1
        require(i >= 0)
        _, end, item = index[key][i]
        require(day < end)
        cost = sum(units[k] * rate(item[k]) for k in ("fresh", "cached", "output"))
        cost += sum(
            n * rate(item["writes"][tier]) for tier, n in row["writes"].items() if n
        )
        total += cost / 1000000 + rate(row["extras"])
    return dict(
        status="ESTIMATE",
        currency=currency,
        amount=money(total),
        tariff_digest=digest(tariffs),
        difference=money(total - rate(receipt)) if receipt is not None else None,
    )


def exposure(events, expected, tokenizer):
    """Stream consecutive tool availability per task and agent, without tool names in output."""
    from models import counts, key, recovery

    counts(expected)
    require(expected == len(events) > 0)
    key(tokenizer)
    exposed, called, streams, seen = set(), set(), {}, set()
    mass = episode = immediate = outside = 0
    for event in events:
        require(event["tokenizer"] == tokenizer and key(event["id"]) not in seen)
        seen.add(event["id"])
        require(
            event["complete"] is True
            and event["critical_recall"] is True
            and event["permissions_unchanged"] is True
        )
        stream = key(event["task"]), key(event["agent"])
        previous, active = streams.get(stream, (0, {}))
        counts(event["sequence"])
        require(event["sequence"] == previous + 1)
        require(type(event["calls"]) is list)
        calls = {key(tool) for tool in event["calls"]}
        tools = event["tools"]
        require(type(tools) is dict)
        outside += len(calls - tools.keys())
        exposed.update(tools)
        called.update(calls & tools.keys())
        current = {}
        for tool, size in tools.items():
            counts(size)
            prior, used = active.get(key(tool), (0, False))
            mass += size
            if tool in calls:
                immediate += size
                if not used:
                    episode += prior
                used = True
            if used:
                episode += size
            current[tool] = prior + size, used
        streams[stream] = event["sequence"], current
    return dict(
        distinct=ratio(len(called), len(exposed)),
        outside=outside,
        mass=mass,
        episode=ratio(episode, mass),
        same_request=ratio(immediate, mass),
        recovery=None if outside else recovery(events),
    )
