"""Bounded entrypoint inspection. No YAML object construction or remote requests."""

import re
from collections import Counter
from urllib.parse import unquote, urlsplit


def field(header, key):
    match = re.search(r"^" + key + r":[ \t]*(.*)$", header, re.M)
    if not match:
        return ""
    value = match[1].strip()
    if value in (">", "|", ">-", "|-", ">+", "|+"):
        lines = []
        for line in header[match.end() :].splitlines():
            if line and not line.startswith((" ", "\t")):
                break
            lines.append(line.strip())
        return " ".join(lines).strip()
    return value.strip("\"'")


def inspect_entry(p, expected_name=None):
    if not p.is_file() or p.is_symlink() or p.stat().st_size > 262144:
        raise ValueError()
    s = p.read_text()
    parts = re.split(r"^---[ \t]*$", s, maxsplit=2, flags=re.M)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError()
    _, header, body = parts
    name = field(header, "name")
    if not name or not field(header, "description"):
        raise ValueError()
    if name.split("::")[-1] != (expected_name or p.parent.name):
        raise ValueError()
    body = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$", "", body)
    body = re.sub(r"`+[^`\n]*`+", "", body)
    links = bad = review = 0
    for target in re.findall(r"\]\(([^ )\n]+)\)", body):
        u = urlsplit(target)
        if u.scheme or u.netloc:
            continue
        rel = unquote(u.path)
        if not rel or rel == "url":
            review += 1
            continue
        file = (p.parent / rel).resolve()
        if not file.is_relative_to(p.parent.resolve()):
            review += 1
            continue
        links += 1
        if not file.exists():
            bad += 1
        elif u.fragment:
            review += 1
    return s, dict(
        bytes=p.stat().st_size, broken=bad, links=links, manual_review=review
    )


def candidates(files, rows):
    ids = Counter()
    rank = []
    unknown = 0
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("skill"), str):
            unknown += 1
            continue
        ids.update(set(r["skill"].split(",")))
    entries = []
    for p in files:
        try:
            s, details = inspect_entry(p)
        except (ValueError, OSError):
            continue
        name = p.parent.name
        if not re.fullmatch("[a-z0-9-]+", name):
            continue
        entries.append((name, s, details))
    for name, s, d in entries:
        inbound = sum(
            1
            for other, text, _ in entries
            if name != other
            and re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text)
        )
        rank.append(
            dict(
                name=name,
                bytes=d["bytes"],
                session_hits=ids[name] if len(rows) > unknown else None,
                mention_candidates=inbound,
            )
        )
    return dict(
        rows=len(rows),
        unusable_rows=unknown,
        coverage="local entrypoints only, path hits are proxies",
        skills=sorted(rank, key=lambda x: (x["session_hits"] or 0, -x["bytes"])),
        decision="REVIEW_ONLY",
    )
