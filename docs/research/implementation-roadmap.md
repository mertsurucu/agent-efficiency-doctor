# Evidence-gated implementation roadmap

Historical proposals. See the [implementation benchmark](../benchmark.md) for subsequent A1–A5 changes. Resolve [decisions](integration-decisions.md) against [mathematics](mathematical-review.md), [experiments](benchmark-plan.md) and [attribution](research-inventory.md). All paths are relative to the repository root. Start in an isolated candidate with an immutable baseline, independent review and a tested restore. Keep the existing MIT license. No third-party implementation is required.

## First five changes

### A1 · P0 · Preserve measurement provenance

**Target** — scripts/ledger.py, scripts/doctor.py and tests/test_core.py. Use a versioned, optional normalized event with origin, scope, run-local request and parent keys, attempt, presence flags and counter semantics. Keep legacy ingestion. Separate exit evidence from output size, and exclude missing command keys from repeat inference. Reconcile disjoint sums before computing usage. Never infer child linkage from timestamp proximity.

**Acceptance** — E0. Equivalent inclusive and exclusive fixtures agree. Deduplication is idempotent. Unmapped writes, unknown origins, conflicting totals and missing parents block the affected claim. Two missing commands yield no inferred duplicates and two observed failures. Redaction canaries stay private. Primary risk is silent schema drift. Withdraw the new adapter and mark affected evidence incomplete. Cite C, CL and PI at the mapping. Pi requires a verified fixture before support.

### A2 · P0 · Correct pricing and break-even arithmetic

**Target** — scripts/ledger.py, scripts/models.py, references/models.md, tests/test_core.py. After A1, add optional dated tariff rows and exact minor-unit arithmetic at the input boundary. Require retention class and disjoint write coverage. Use existing charge for compatible three-rate cases. Cross-check invoice against modeled charges without adding them. Preserve the distinction between historical and announced rates.

**Acceptance** — E0/E6. Reconcile the 146.5-millionths example, both sides of the announced date, TTL overlaps, zero denominators and the break-even boundary at three tasks. Return unknown when inputs are missing. Risks include rate drift and changes in rounding. Disable the extended tariff path and restore the prior report version with explicit limitations. Cite GE, OR, C and CL. Record local decimal counterexamples independently.

### A3 · P0 · Verify the evidence behind quality gates

**Target** — scripts/judge.py, scripts/control.py, references/validation.md, tests/test_core.py. Freeze the task family, baseline, candidate, workload, oracle, scoring rubric, policy and evaluator digests before comparison. Bind outcomes to them in a separate custodian-controlled manifest. Cross-check planned power and independent units. Never let the optimizer write attestations. Keep outcome accounting for rejected pairs separate from acceptance. Preserve existing verdict rules until an independent validation of any stronger procedure.

**Acceptance** — E0. Changed artifacts, repeated families, leaked hidden cases, missing signatures and unsupported power claims cannot authorize adoption. Verify a known good case and failed critical gate. Charge failures in a separate descriptive ledger even if scoring stops. Main risks are false confidence and infeasible sample requirements. Remove the candidate verifier on conflicts and keep promotion blocked. Cite R, W, Y and E. No secret keys in the repository.

### A4 · P1 · Explain matched harness costs

**Target** — scripts/judge.py and scripts/review.py after A1–A3. Derive HEC, directed ratios and relative reductions from one paired task ledger. Reuse per_success, eta1000 and frontier. Show assigned counts, unknown coverage, quality bounds, latency and attributed vs residual cost. Expose a harness-only label only for comparable endpoints.

**Acceptance** — E0/E8. Reversing arms negates the difference and inverts a positive ratio. Preserve zero-baseline unknowns and distinguish assigned-task cost from CPS. Suppress unsupported causal language. Drop optional fields to roll back. Credit H for experimental inspiration, B and V for frontier analysis, and label directed metrics as local definitions.

### A5 · P1 · Give routing an independent test

**Target** — benchmarks/manifest.json, scripts/bench.py and tests/test_portability.py. Introduce a separate expected assertion list maintained by the reviewer. Change only loading policy in E1. Track rubric coverage, rescue reads and actual activation separately from assembled bytes. Scope static payload hashes to an explicit runtime manifest, retaining an independent release-wide integrity hash. Preserve the original replay as a historical comparator.

**Acceptance** — E1. A deliberately omitted required reference must fail even if the routing list omits it too. Include an optimization-only task, all-reference, no-reference and negative triggers. Adding research notes must not alter runtime-only fingerprints. Historical snapshots remain reproducible by archive version. Restore the original manifest and separate old/new pins if integrity coverage changes. Cite S, G, A and R.

## Conditional work

See the [A6–A9 implementation record](../observations.md) for shipped measurements, offline checks and outstanding external studies.

| ID | Objective, target and dependency | Model, attribution and expected value | Acceptance, risk and rollback |
|---|---|---|---|
| A6 · P2 | After A1/A5, add optional exposure and recovery observations to ledger.py and models.py | H, J, M, O, K. Estimate weighted utilization, rescue load and conditional savings. Locate candidate reads | E2/E4/E5/E9, no missed critical evidence or new permissions. Discard experimental fields if coverage is incomplete |
| A7 · P1 measurement, P2 trial | After A1/A3, track child, human and elapsed work in review.py and validation.md | H, U, T. Charge each disjoint resource once, show parallel time separately. Identify hidden transfers | E3/E10. Compare independent and coupled tasks. No inferred human cost. Withhold slope and remove timing fields on unreliable joins |
| A8 · P2 effort, P3 learned routing | After A3/A4, use external experiments only, benchmarks/ and validation.md | D, L, ME, OC. Conditional escalation cost versus calibrated miss loss | E7/E7b. Reject drift, provider mismatch or weak verifier. Return to fixed model and effort. Keep all user settings untouched |
| A9 · P3 exclusion | No runtime files. Reconsider only with licensed local evidence | P, Z, CU. Semantic reuse or automatic compression can remove critical distinctions | Require version-correct answers and full critical recall before a separate proposal. No code to restore |

## Cost of the optimizer itself

Measured in this documentation revision using tiktoken 0.14.0 with cached dictionaries. The entry stays **305 / 308** tokens (o200k_base / cl100k_base). Sources changed 401→607 / 398→605, models 717→782 / 718→783, validation 890→967 / 889→965. Added static reference mass is 348 tokens in either encoding if all three are loaded once. Other references are unchanged. No new automatic read, command or dependency. Expected incremental o200k_base load per activation is 206 × expected source reads + 65 × expected model reads + 77 × expected validation reads. Actual frequencies and server serialization are unknown.

The baseline and updated replay keep all 12 containment checks. Full six-task delivery changes 128,346→135,606 bytes and selected delivery 59,127→62,085. The increase comes from references. The archive is excluded from installation by the README copy list. A whole-checkout clone still includes it and bench.snapshot reads it. Preserve this distinction in release measurements.

**Future design estimates**, not observed costs. The table gives incremental budgets per candidate relative to this documentation state. Frequency means eligible work, not an observed probability. All additions are opt-in. Time complexity is incremental work, not a measured latency. No new installation-time network access.

| Change | Entry tokens | Extra reference token budget | Activation | Extra tool calls | Processing and dependency | Maintenance and net resource test |
|---|---:|---:|---|---|---|---|
| A1 | 0 | ≤150 | Selected logs | 0 in same pass | Linear events, standard library | Medium. Compare fewer invalid audits against parse work |
| A2 | 0 | ≤120 | Priced tasks only | 0 with supplied rates | Linear items with indexed rates, standard library | High rate review. Monetary correctness before speed |
| A3 | 0 | ≤150 | Confirmation only | One local check plus external review as required | Linear evidence bytes, separate trust boundary | Medium. Mandatory checks cannot be waived for net savings |
| A4 | 0 | ≤80 | Matched comparisons | 0 in report | Linear pairs, standard library | Low. Suppress redundant output |
| A5 | 0 | 0 | Development replay | One optional local replay | Linear payload; no model in static replay | Low. Compare against repeat audits avoided |
| A6 | 0 | ≤120 | Exposed tools or retained outputs | 0 for offline analysis, live retrieval count unknown | Linear observed spans, no embedded tokenizer | Medium. Include rescue and lookup costs |
| A7 | 0 | ≤80 | Delegation or timed review | 0 for supplied records | Linear lineage, external human time | Medium. Separate effort and elapsed effects |
| A8 | 0 | 0 | Approved research trial only | Escalations and verifier count unknown | External model cost, no bundled router | High. Charge training, evaluation and every fallback |
| A9 | 0 | 0 | Never | 0 | None | None. No savings credited |

For each optional change compare disjoint workload counts × measured resource gain against activation, validation, setup and maintenance over a declared horizon. Use a pessimistic sensitivity case with low activation and high rescue rates. If the bound does not cover investment, leave the mechanism optional or reject it. No percentage or currency benefit is forecast.

## Documentation disposition

The seven documents are separate so they can be reviewed without loading research into the skill. The source register points to methods where used. No imported code means no new third-party notice is claimed. No CITATION.cff was created because project authorship metadata and release citation preferences were not supplied. To withdraw this local research change, preserve any subsequent edits, reverse only the added documentation paragraphs and move docs/research outside the checkout. The index and remote branch were not updated by this study.
