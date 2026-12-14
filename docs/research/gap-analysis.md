# Current capability inventory

Research snapshot, 2026-12-14. [Public main at inspection](https://github.com/mertsurucu/agent-efficiency-doctor/tree/44b5ce1f27e98ac5af3facc25bd761835fcbf7a2) matched the previously published Git tree `749a5ab0909330a8a81c5a5638106bf3e7013087`. Paths below refer to that snapshot. Policy version 1.0.0-rc3 identifies a policy, not a host version.

Read the entry point, README, all six references, license, ignore rules, three benchmark files, policy, nine scripts and two test modules before comparing external findings. The agent chooses what to read. The CLI dispatches bounded inspections and calculations. It cannot observe arbitrary model requests, run a controlled trial or change a host.

## Coverage by evidence level

Files are relative to `scripts/` unless noted. Test names omit `test_` in [core](../../tests/test_core.py) and [portability](../../tests/test_portability.py). A passing fixture demonstrates behavior on that input only. “Direct” means a file or field was observed. “Conditional” means the calculation follows from asserted inputs. “Design” requires an external operator.

| Capability | Status and basis | Evidence and tests | Limitation → improvement |
|---|---|---|---|
| Entry routing | SKILL.md, README, references/operations and optimization. Manual progressive disclosure | Direct structure, cli, self-check | No measure of actual invocation → E1 matched reads |
| Catalog | doctor.py 32–146, catalog.py. Bounded front matter, links, normalized text hashes, size/time/inode reuse | Direct metadata, catalog, isolated_catalog, no_fallback, self_ignores_user_config | Parsing omits complex YAML. Stale stamps possible. Skill, MCP and model labels share system scan → report actual coverage |
| Cleanup | catalog.candidates counts distinct per-row names and cross-mentions | Proxy, catalog | Omitted entries and zero hits cannot prove nonuse. Pairwise text searches grow quadratically → profile before indexing |
| Profile | ledger.py 99 onward. Codex event stream, counter endpoints, command sizes and repeated fingerprints | Direct selected fields, profile, adversarial | No run-wide total or complete failure count. Repeated payloads can be required. No Claude or Gemini adapter → validate provenance |
| Ledger | ledger.py 9–88. Disjoint physical events or ordered counter differences | Conditional totals, counters, overlap | Unknown stream origins and conflicting rows withhold totals. Subset is caller-declared. Cache writes and lineage absent → typed reconciliation |
| Pricing | ledger.charge, three rates and other charges, Python only | Conditional, check arithmetic separately from invoice | No effective dates, currency checks, tiering or receipt → rate fixtures |
| Placement and merge | models.py 25–30, 66–85. Expected gain, union probability, miss loss | Conditional, move, merge | Shared wrappers, rescue reads and altered demand break separability → E1 |
| Equal partitions | models.py 31–65. Square-root optimum plus enumeration | Conditional, optimum, domain, analytic | Static k is rarely invariant. Zero means unsplit → compare demand curves |
| Atomic groups | models.partition, closure and exhaustive partition search | Conditional, groups, documented_examples | Ideal routing and at most eight optional blocks. No learned read distribution → bound search time |
| Routing | models.routing and read, weighted errors and F score | Conditional, routing | Requires independent gold. No exposed schema lengths → E2 |
| Investment and ecosystem | models.py 168 onward. Net savings, conditional costs, frontier, EVSI | Conditional, roi and relevant helper fixtures. Only ROI exposed by deep among these | Equal horizons, no execution DAG or realized costs → include maintenance and review |
| Rates and uncertainty | models.wilson, estimate, control.risk_upper and minimum, judge.sample and bound | Conditional, inference, power, controls | IID or independent tasks assumed. Normal planning cannot certify bounded tests → E0 |
| Quality and efficiency | judge.py 22–67, 159 onward. Missing mass, calibration, ratio of sums | Conditional, scores, calibration, gates | External rubric, reviewer, success definition and total cost required → bind evidence |
| Comparison | judge.py 87–157, config/policy.json, references/validation. Fixed sample, four one-sided bounds, floors and ten gates | Conditional, confirm, gates | No independent verification of flags or population-level critical criteria. No latency test → block unsupported claims |
| Static replay | bench.py, benchmarks/manifest.json. Seeded byte assembly and containment | Direct synthetic replay below | Declared routes define both payload and expected content. No relevance, task completion or agent latency → independent expected outcomes |
| Tokenization | tokens.py and control.tokenize. Optional local encodings vs declared encoder or range | Encoding-specific, controls and manual counts | No provider serialization guarantee. Distinguish a calibrated interval from a character heuristic |
| Summaries and restore | review.py, control.restore and monitor, operations.md | Filtering and pure checks, controls | No backup, atomic deployment or automatic rollback. Keep changes outside runtime |
| Optimization and evidence | references/models, proofs, sources, validation | Design. No integrated harness runner, rate service or independent grader | Keep external experiments and research off the activation path |

## Local evidence

Python 3.15.2. Run from the repository root with `python3 -B -m unittest discover -s tests -v` and `python3 -B scripts/doctor.py self-check`. Baseline 25/25 passed in 0.732 s. Self-check returned PASS, 1,575 bytes, six links, zero broken and zero manual flags. `bench.replay(judge.digest(bench.snapshot()))` evaluated six routes in two arms. All 12 containment checks passed. Full delivery summed to 128,346 bytes and selected delivery to 59,127 bytes. These are synthetic bytes, not measured savings, runtime latency or independent validation. The manifest includes an all-references route but no dedicated cleanup task.

### Reproduced probes outside the suite

Run with `PYTHONPATH=scripts python3 -B`. Use synthetic values only.

```python
import json
from ledger import profile
from models import roi

event = {"type": "item.completed",
         "item": {"type": "command_execution", "exit_code": 1}}
print(profile([json.dumps(event)] * 2))
print(roi(3, .3, .9, 0))
```

1. Two events with no command text or output yielded two tool calls, one repeat candidate and null nonzero commands. The missing command hashes to the same value and failure reporting depends on the presence of output. Count observed exits independently and leave repetition unknown when the key is absent.
2. The second returned break-even 3 but net −1.1102230246251565e−16. Decimal arithmetic gives zero. This matters when comparing net to a strict threshold.

### Static risks to test

- `judge.decision` pins plan and policy, not actual artifact contents. Flags can be true even with repeated copies of one task under distinct IDs. A failed gate correctly blocks acceptance, but inconclusive evidence can prevent a complete cost summary.
- `profile` retains rows and output lengths to return endpoints and aggregates. Stream the count, first, last and sum if representative memory measurements justify it. The exact repeat set still scales with unique calls.
- `bench.snapshot` traverses all Markdown, JSON and Python files under the checkout, including this archive. Documentation invalidates old snapshot pins even when the skill payload is unchanged. Keep private datasets elsewhere. Benchmark assembly does not select docs/research.
- `charge`, `efficiency` and `roi` answer different questions. Duplicating them as a second cost engine, CPS scorer or split optimizer creates reconciliation work. Reuse existing primitives. Consolidate only the input contract and tests.

See [integration decisions](integration-decisions.md) for priorities. No production settings or user data were required.

## Documentation revision check

After the attribution edits, the same 25 tests passed in 0.629 s. Self-check returned the same SHA-256, byte count and six valid entry links. Both timings are single observations. They provide no evidence of speed improvement. This historical audit predates the [implementation benchmark](../benchmark.md). See the [overhead comparison](implementation-roadmap.md#cost-of-the-optimizer-itself) for replay results.
