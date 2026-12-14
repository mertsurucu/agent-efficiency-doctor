# A1–A5 implementation benchmark

2026-12-14 · Python 3.15.2 · [baseline 44b5ce1](https://github.com/mertsurucu/agent-efficiency-doctor/tree/44b5ce1f27e98ac5af3facc25bd761835fcbf7a2). Local synthetic comparison. No network model calls or production telemetry. The research archive describes the earlier revision. [Current contracts](contracts.md) explain what shipped.

## Before and after

Run [compare.py](../benchmarks/compare.py) by absolute path from each clean checkout root with Python's `-B` flag. It imports the implementation from the working directory. Alternate baseline then candidate three times. Each process warms up once, then reports the median of 11 single calls. Below are medians across the three process medians. Peak bytes come from a separate tracemalloc pass after input construction. They exclude interpreter startup, existing inputs and native allocations.

| Workload | Before ms | After ms | Before peak bytes | After peak bytes |
|---|---:|---:|---:|---:|
| Profile 5,000 JSONL events | 7.354 | 4.532 | 238,495 | 2,213 |
| Legacy ledger 2,500 requests | 5.155 | 5.048 | 790,628 | 315,508 |
| Snapshot | 1.748 | 1.466 | 60,616 | 15,451 |

Profile retained 2,500 usage observations in both versions. Half the events are incomplete commands, so avoiding meaningless hashes benefits this workload particularly. Real repeated-command tracking still scales with distinct keys. The legacy ledger returned 300,000 tokens in both runs. Snapshot scope changed from recursive file discovery to a runtime allowlist. It is not a like-for-like release hash. The extra checks in the v2 ledger and signed review have no baseline counterpart. No claim of statistical superiority or general production savings follows from these timings.

| Check | Before | After |
|---|---|---|
| Two failures without commands or outputs | One apparent repeat, unknown failures | Unknown repeats, two nonzero exits |
| Recovery for 0.1 saving and 0.1 + 0.2 setup | 4 tasks | 3 tasks |
| Net for three tasks saving 0.3 against 0.9 | −1.11e−16 | 0 |
| Original suite | 25 passed | 25 passed |
| Additional tests | Absent | 14 passed with optional cryptography 50.0.2 |
| Six static routes, both arms | 12/12 | 12/12 |
| Extended routes with separate expectations | Absent | 16/16 |
| Six-route full / selected bytes | 128,346 / 59,127 | 137,622 / 63,093 |
| Entry tokens, o200k_base / cl100k_base | 305 / 308 | 305 / 308 |
| All references summed by file, same encodings | 4,316 / 4,307 | 4,730 / 4,721 |

Counts use tiktoken 0.14.0 with cached dictionaries. The added 414 tokens apply when all six references are read once. The full source archive adds no automatic skill instructions. The longer references include the earlier research citations. Observed bytes and static token counts are separate from API usage.

## Independent checks

- **A1** tests inclusive/exclusive twins, missing fields, duplicate and conflicting requests, unknown parents, cyclic lineage and incomplete tool events. The legacy array remains supported.
- **A2** compares 1,700 investment cases to an integer-cent search, 1,200 granularity inputs to rational enumeration and 286 feasible joint grids to direct expectation. A synthetic invoice checks both sides of a price change and invalid epochs.
- **A3** checks the sample requirement against direct tail-probability search. A disposable signer independently serializes the plan and pairs. The CLI verifies a known-good fixture. Wrong keys, changed bytes, missing signatures, leakage, repeated families and insufficient planned power cannot produce verified acceptance.
- **A4** checks direction reversal, zero denominators, missing cost, attribution residuals and rejected runs. One success costing 10 and a rejected run costing 90 still yield CPS 100 and QAE 0.01.
- **A5** deliberately removes a required block and spuriously activates an unrelated route. Both fail the separate oracle even when the changed routes are re-pinned. A research-only addition leaves the runtime digest stable.

Run `python3 -B -m unittest discover -s tests -v`, `python3 -B scripts/doctor.py self-check` and the [pinned replay](contracts.md#replay). Without third-party packages the signed custody test is skipped. These are independent mathematical oracles and synthetic integrity checks, not a third-party production assessment. The same codebase still needs sealed live workloads to demonstrate quality retention.
