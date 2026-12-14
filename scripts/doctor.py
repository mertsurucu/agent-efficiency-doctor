"""Agent Efficiency Doctor, local only. No shell dispatch or writes."""

import argparse
import json
import os
import platform
import re
import sys
import tomllib
from pathlib import Path

from catalog import candidates, inspect_entry
from judge import digest, evaluate
from ledger import ledger, profile
from models import granularity, merge, partition, placement, require, roi, routing

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()


def inside(p, root):
    return p.resolve().is_relative_to(root.resolve())


def check(p):
    s, details = inspect_entry(
        p, "agent-efficiency-doctor" if p == ROOT / "SKILL.md" else None
    )
    return dict(details, sha256=digest(s))


def catalog_files(directory=None):
    """An explicit root replaces both default user catalogs."""
    roots = [HOME / "skills", Path.home() / ".agents/skills"]
    if directory is not None:
        require(directory.is_dir())
        roots = [directory]
    return [p for r in roots for p in sorted(r.glob("*/SKILL.md")) if inside(p, r)]


def quick(scope, prior=None, directory=None):
    isolated = scope == "self" or directory is not None
    files = [ROOT / "SKILL.md"] if scope == "self" else catalog_files(directory)
    old = prior["entries"] if prior and prior.get("parser") == 3 else {}
    entries = {}
    skipped = hit = 0
    for p in files:
        try:
            k = digest(str(p))[:16]
            s = p.stat()
            stamp = [s.st_size, s.st_mtime_ns, s.st_ino]
            if (
                k in old
                and old[k]["stamp"] == stamp
                and old[k].get("links") == 0
                and old[k].get("manual_review") == 0
            ):
                v = old[k]
                require(
                    re.fullmatch("[a-f0-9]{64}", v["sha256"])
                    and all(
                        type(v[t]) is int and v[t] >= 0
                        for t in ("broken", "bytes", "links")
                    )
                )
                entries[k] = {
                    t: v[t]
                    for t in (
                        "stamp",
                        "sha256",
                        "broken",
                        "bytes",
                        "links",
                        "manual_review",
                    )
                }
                hit += 1
            else:
                entries[k] = dict(check(p), stamp=stamp)
        except (OSError, ValueError, TypeError, KeyError, RuntimeError):
            skipped += 1
    config = HOME / "config.toml"
    cfg = {}
    if not isolated and config.is_file() and config.stat().st_size < 1048576:
        cfg = tomllib.loads(config.read_text())
    md = [] if isolated else [HOME / "AGENTS.override.md", HOME / "AGENTS.md"]
    if scope == "project" and not isolated:
        path = Path.cwd()
        for d in [path, *path.parents]:
            md.extend([d / "AGENTS.override.md", d / "AGENTS.md"])
            if (d / ".git").exists():
                break
    meta = dict(
        platform=platform.system(),
        python=platform.python_version(),
        model_hash=digest(cfg.get("model")),
        effort_hash=digest(cfg.get("model_reasoning_effort")),
        mcp=len(cfg.get("mcp_servers", {})),
        plugins=len(cfg.get("plugins", {})),
        config_hash=digest(str(cfg)),
        tool_schema=None,
        instruction_bytes=[f.stat().st_size if f.is_file() else None for f in md],
    )
    if isolated:
        meta = {k: meta[k] for k in ("platform", "python")}
    fp = digest([meta, entries])
    broken = sum(x["broken"] for x in entries.values())
    duplicates = len(entries) - len(set(x["sha256"] for x in entries.values()))
    findings = []
    for metric, num in [
        ("broken_links", broken),
        ("duplicate_candidates", duplicates),
        ("unreadable", skipped),
    ]:
        if num:
            findings.append(
                dict(
                    finding_id=metric,
                    scope=scope,
                    location="entrypoints",
                    metric=metric,
                    baseline=num,
                    estimated_or_measured_effect=None,
                    confidence="metadata only",
                    evidence_ids=[fp],
                    risk="verify coverage",
                    remediation="review changed entries",
                    validation_plan="fresh link and routing checks",
                    decision="INCONCLUSIVE",
                )
            )
    return dict(
        parser=3,
        manual_review=sum(x["manual_review"] for x in entries.values()),
        metadata=meta,
        entries=entries,
        count=len(entries),
        reused=hit,
        skipped=skipped,
        broken=broken,
        fingerprint=fp,
        changed=fp != prior.get("fingerprint") if prior else None,
        findings=findings,
    )


def safe_file(path, profile_mode=False):
    p = Path(path)
    require(
        p.suffix in ([".jsonl"] if profile_mode else [".json"])
        and p.is_file()
        and not p.is_symlink()
    )
    require(
        p.name not in ("auth.json", "config.json")
        and all(
            not x.startswith(".")
            for x in p.parts
            if x != "." and not (profile_mode and x == ".codex")
        )
    )
    require(
        inside(p, Path.cwd())
        or inside(p, ROOT / "benchmarks")
        or (profile_mode and inside(p, HOME / "sessions"))
    )
    require(p.stat().st_size <= (64000000 if profile_mode else 8000000))
    return p


def run(a):
    if a.skills_dir is not None:
        require(a.mode in ("quick", "candidates") and a.scope in ("system", "skill"))
    if a.mode == "candidates":
        import csv

        rows = []
        if a.file:
            p = Path(a.file)
            require(
                p.suffix == ".csv"
                and inside(p, Path.cwd())
                and not p.is_symlink()
                and p.stat().st_size < 8000000
            )
            with p.open(encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
        return candidates(catalog_files(a.skills_dir), rows)
    if a.mode == "self-check":
        x = check(ROOT / "SKILL.md")
        require(not x["broken"])
        return x
    if a.mode == "profile":
        with safe_file(a.file, True).open("rb") as f:
            return profile(f)
    data = json.loads(safe_file(a.file).read_bytes()) if a.file else None
    if a.mode == "quick":
        result = quick(a.scope, data["value"] if data else None, a.skills_dir)
        if not a.details:
            result.pop("entries")
        return result
    if a.mode == "ledger":
        return ledger(data)
    if a.mode == "evaluate":
        return evaluate(data, a.pin, a.review_key, a.artifacts)
    if a.mode == "deep":
        from ledger import exposure
        from review import work

        ops = dict(
            work=work,
            exposure=exposure,
            granularity=granularity,
            partition=partition,
            roi=roi,
            placement=placement,
            merge=merge,
            routing=routing,
        )
        require(type(data["synthetic"]) is bool and set(data) & ops.keys())
        if "partition" in data:
            require(
                all(
                    re.fullmatch("[a-z][a-z0-9_-]{0,23}", i)
                    for i in data["partition"]["sizes"]
                )
            )
        return dict(
            {k: fn(**data[k]) for k, fn in ops.items() if k in data},
            synthetic=data["synthetic"],
            decision="INCONCLUSIVE",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        choices="quick candidates self-check profile ledger deep evaluate".split(),
        nargs="?",
        default="quick",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Local JSON, profile JSONL or candidates CSV",
    )
    parser.add_argument(
        "--scope",
        choices="system project skill MCP model self".split(),
        default="system",
    )
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="always enabled")
    parser.add_argument(
        "--pin", help="externally frozen evaluator plan and policy digest"
    )
    parser.add_argument(
        "--skills-dir",
        type=Path,
        help="Scan only this parent of skill folders with quick or candidates",
    )
    parser.add_argument(
        "--review-key", help="Trusted Ed25519 public key in hex for signed evaluation"
    )
    parser.add_argument(
        "--artifacts", type=Path, help="Local directory of fixed review artifacts"
    )
    a = parser.parse_args()
    if (a.review_key or a.artifacts) and a.mode != "evaluate":
        parser.error("Review options require evaluate")
    o = dict(
        schema_version="1",
        units="bytes, counts, tokens or declared common resource unit",
        source=a.mode,
        value=None,
        status="INCONCLUSIVE",
        warnings=["No production inference or automatic promotion"],
    )
    try:
        x = run(a)
        o["value"] = x
        if a.mode == "self-check":
            o["status"] = "PASS"
        elif a.mode == "evaluate":
            o["status"] = x["decision"]
        elif a.mode == "profile":
            o["warnings"].append(
                "Counter observations only. No validated physical call keys."
            )
        elif a.mode == "quick" and x["reused"]:
            o["warnings"].append(
                "Cached link status may be stale. Recheck before acceptance."
            )
        print(json.dumps(o, allow_nan=False))
        if o["status"] == "BLOCKED":
            return 2
    except Exception:
        o.update(
            value=None,
            status="BLOCKED",
            warnings=["Invalid contract, scope, path, format or resource limit"],
        )
        print(json.dumps(o))
        return 2


if __name__ == "__main__":
    sys.exit(main())
