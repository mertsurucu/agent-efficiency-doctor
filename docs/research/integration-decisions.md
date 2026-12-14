# Integration decisions

Use [research IDs and source locators](research-inventory.md) and [provider records](research-findings.md#provider-register) as foreign keys. Each row joins a proposed change in the [roadmap](implementation-roadmap.md) and a test in the [benchmark plan](benchmark-plan.md). Decisions concern design. No adoption verdict is a deployment approval.

## Three responsibilities, one measurement contract

1. **Harness analysis** belongs in the existing profile, ledger and paired report. Join one cost record per physical request to task, attempt and agent lineage. Compare directed means and show exposure as a breakdown. A new analyzer would risk summing cumulative and physical counters twice.
2. **Quality evaluation** stays in judge with an externally controlled verifier. The optimizer must never own the hidden cases or attest its own independence. Existing CPS and QAE calculations already suffice. Add integrity checks at the evidence boundary before new scoring rules.
3. **Provider pricing** extends the pure ledger arithmetic with explicit source semantics and externally supplied dated rates. Separate parsing from charging. Keep the existing three-rate case. No live tariff scraper, provider SDK or universal model rate.

Price and validity must join at a common task key. Neither may silently discard the other's failed rows. Prefer a single offline pass and a short report on existing evidence.

## Research integration matrix

| ID | Finding and source locator | Capability → gap | Expected benefit | Main risk | Effort | Evidence | Decision | Priority / experiment |
|---|---|---|---|---|---|---|---|---|
| C | Tagged protocol L2626–2673 | profile → no response scope or field presence | Reconcile ancestry | Missing children | M | Interface | IMPROVE_EXISTING | P0 A1/E0 |
| CL | Monitoring, API request | ledger → exclusive input can look inclusive | Prevent cache errors | Sensitive event content | M | Interface | ADAPT | P0 A1/E0 |
| PI | UsageEntry | profile → auxiliary usage outside context | Recognize warming cost | Branch replay | M | Interface only | EXPERIMENT_FIRST | P1 A1/E0 |
| GE | Cache changes and pricing | charge → dated write semantics | Avoid premature tariffs | Applying future rates | M | Official schedule | ADAPT | P0 A2/E0 |
| OR | Sticky routing, cache usage | charge → route unknown | Separate upstream and billed totals | Route drift | L | Official contract | ADAPT | P1 A2/E6 |
| OC | Free models | cost → regional quotas | Eligibility check | Nonportable free tier | L | Official limitation | REFERENCE_ONLY | P2 A8/E7b |
| ME | Cost per task chart | frontier → unrelated workload | Suggest a candidate only | Vendor selection | H | Vendor chart | DEFER | P3 A8/E7b |
| CU | Changelog | no comparable response evidence | Avoid unsupported attribution | Opaque auxiliary work | H | Insufficient | UNVERIFIED | P3 A4/E8 |
| CU | Voice and collaboration | No matching objective | None demonstrated | Scope growth | H | Product feature | OUT_OF_SCOPE | P3 A9 |
| H | Tables 13 and 31 | judge.saving → directed contrasts | Explain variance by harness | Confounding | L | Paired preprint | ADAPT | P1 A4/E8 |
| H | `6.2 Table 26 | catalog → transmitted tool mass absent | Locate expensive exposures | Rare recovery tools | M | Attribution | EXPERIMENT_FIRST | P2 A6/E2,E5 |
| H | `8.1 | ecosystem → missing delegation cost | Detect duplicate work | Lost parallelism | M | Controlled subset | EXPERIMENT_FIRST | P2 A7/E3 |
| H | `8.2 Fig. 7 | Static token reduction | Prevent false savings claims | More calls | L | Negative ablation | REJECT | P0 A4/E4, reject automatic shortening |
| M | Table 3 | placement → search overhead | Calibrate a deferral threshold | Latency | M | Vendor ablation | EXPERIMENT_FIRST | P2 A6/E2 |
| M, K | Table 6, long horizons | profile → retained state unknown | Recover old evidence | Omissions | M | Small subset | EXPERIMENT_FIRST | P2 A6/E9 |
| F | Table 2 and ablations | frontier → no minimal baseline | Isolate orchestration | Unsafe tool expansion | M | Comparative | ADAPT | P1 A4/E5,E8 |
| R, E | `5.4 and evaluation guidance | judge → unsupported attestations | Distinguish evidence from assertion | Leakage | M | Hidden execution | ADOPT | P0 A3/E0 |
| U, T | `04 and `3 | efficiency → human effort absent | Detect rework | Self-report bias | M | Randomized, indirect | ADAPT | P1 A7/E10 |
| A | `4.2 Table 3 | quick → no causal instruction measure | Avoid irrelevant guidance | Loss of unique rules | L | Mixed results | EXPERIMENT_FIRST | P2 A6/E4 |
| S, G | Table 2, disclosure spec | skill routing → no matched live tests | Isolate content vs layout | Invocation bias | M | Benchmark + spec | IMPROVE_EXISTING | P1 A5/E1 |
| J | Progressive disclosure | routing → dynamic catalog hypotheses | Reduce unnecessary reads | More tool execution | M | Engineering example | EXPERIMENT_FIRST | P2 A6/E2 |
| O | `4 Table 1 | profile → no recovery check | Test cheap masking before summaries | Lost diagnostics | M | Comparative | EXPERIMENT_FIRST | P2 A6/E9 |
| B, V | Fig. 1, convex optimization | frontier exists, filtering external | Retain feasible baseline | Optimistic selection | L | Math + experiment | ALREADY_IMPLEMENTED | P1 A4/E8, frontier only |
| D | Fig. 3 | No adaptive effort validation | Spend where needed | Weak verifier | H | Indirect | EXPERIMENT_FIRST | P2 A8/E7 |
| L | Tables 1–3 | routing lacks labeled cost outcomes | Bounded fallback | Domain shift | H | Indirect | DEFER | P3 A8/E7b |
| P | Table 2 | No learned compression | Avoid classifier overhead | Lost constraints | H | Indirect | REJECT | P3 A9, default compression |
| Z | README L382–394 | Exact snapshot reuse | Avoid incorrect semantic reuse | Stale/private answers | H | Architecture | REJECT | P3 A9 |
| W, Y | Wilson, bounded sums, TOST | judge → power assertion external | Expose infeasibility early | Overconservative bounds | L | Conditional math | IMPROVE_EXISTING | P0 A3/E0 |
| Local | judge.efficiency | CPS, QAE exist | Avoid duplicate features | Naming drift | L | Identity + fixture | ALREADY_IMPLEMENTED | P1 A4/E0 |
| Local | Numeric and malformed-record probes | roi and profile → boundary errors | Reproducible totals | Breaking legacy schema | L | Local reproduction | IMPROVE_EXISTING | P0 A1,A2/E0 |

## How priorities were assigned

No weighted score. First veto safety failure, privacy exposure, incompatible licensing, invalid mathematics, unverified evidence for adoption or unacceptable quality loss. Then prefer measurement corrections that unlock other tests. P0 protects validity, P1 makes comparisons interpretable, P2 tests uncertain mechanisms, P3 defers or excludes. Effort L means a bounded helper or document, M a new evidence contract or fixture family, H external data or a new runtime. These are engineering estimates.

The matrix gives evidence and risk per finding. This companion table evaluates shared implementation costs once per distinct candidate. Token and money savings, success effects and activation rates are **unknown for every candidate**. No local outcome trial was run. Changes in correctness of accounting can increase reported spend. “None” below means no incremental runtime work by design.

| ID | Mathematical basis and reliability | Quality and success risk | Privacy and security control | Portability and compatibility | Runtime and maintenance | Reproduction |
|---|---|---|---|---|---|---|
| A1 | Conservation, conditional on complete streams | Missing failures inflate yield | Allowlist numbers, local keys | Host-specific boundary, versioned schema | Linear parse, medium drift | Twin and hostile fixtures |
| A2 | Additive tariffs and exact arithmetic | Incorrect savings can reverse choice | No rate fetch, signed input | Pure core, preserve legacy path | Linear in rate items, high tariff upkeep | Frozen receipt |
| A3 | Independent bounded tasks | False acceptance is critical | Separate oracle custody | Portable, additive audit | Linear paired pass, medium review | Negative controls |
| A4 | Paired arithmetic, attribution conditional | Cheap losing arm | Suppress content | Portable, optional report | Linear groups, low upkeep | Swap arms |
| A5 | Static containment plus independent labels | Missing routes | Public synthetic material only | Portable, keep old fixtures | Linear bytes, low upkeep | Negative trigger controls |
| A6 | Conditional access and recovery | Missed evidence | No tool permission change | Needs host exposures, optional | Linear spans, medium upkeep | Frozen catalog |
| A7 | Disjoint sums, elapsed time separate | Hidden human work | No recordings by default | Portable units, optional | Linear events, medium review | Timed rubric |
| A8 | Calibrated conditional loss | Misrouting and drift | No unapproved endpoints | Model-specific, experimental | High calibration upkeep | Held-out strata |
| A9 | No acceptable evidence for default use | Critical omissions | Prevent cache leakage | No new dependencies | None | Retain current baseline |

When cost is primary E2 may outrank E3 for schema-heavy workloads. With a latency objective E3 can take precedence. Neither moves ahead of P0 or permits a weaker safety threshold.

## Trace to implementation and checks

These are source-relative locators at the audited revision. Existing tests anchor each comparison. Proposed tests in the roadmap are still pending.

| Evidence → mechanism | Baseline implementation | Current check → experiment → decision |
|---|---|---|
| C, CL, PI → disjoint streams | [ledger and profile](../../scripts/ledger.py) | counters, overlap, profile → E0 → A1 |
| GE, OR → charge and investment | [charge](../../scripts/ledger.py), [roi](../../scripts/models.py) | counters, roi and decimal probe → E0/E6 → A2 |
| R, Y, W, E → bounded paired retention | [judge](../../scripts/judge.py), [control](../../scripts/control.py) | confirm, inference, gates, calibration → E0 → A3 |
| H, B, V → directed contrasts and Pareto set | [efficiency](../../scripts/judge.py), [frontier](../../scripts/models.py) | scores, roi → E8 → A4 |
| G, S, A → controlled disclosure | [catalog](../../scripts/catalog.py), [replay](../../scripts/bench.py) | catalog, isolated_catalog, route containment → E1/E4 → A5 |
| J, M, O, K, H → access and recovery | [placement, routing and merge](../../scripts/models.py) | move, routing, merge, groups → E2/E5/E9 → A6 |
| F, T, U, H → delegation and effort | [ecosystem](../../scripts/models.py) | roi covers arithmetic only → E3/E10 → A7 |
| D, L, ME, OC → conditional escalation | [routing](../../scripts/models.py) | routing, calibration do not validate worker models → E7/E7b → A8 |
| Z, P, CU → excluded scope | No imported implementation | No trial or adoption → A9 |
