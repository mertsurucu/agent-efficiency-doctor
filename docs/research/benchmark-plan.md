# Controlled evaluation protocol

**Design only.** No external model requests, production instrumentation or paid trials. Start with E0. External runs require a separate approved budget and privacy review. Keep [existing validation](../../references/validation.md), [policy](../../config/policy.json) and independent custody. A synthetic replay never clears a live quality gate.

## Experiments

For each row the alternative is lower assigned-task resource consumption by more than δ **and** all retention and feasibility requirements below. The null is the union of insufficient savings, unacceptable loss or a failed constraint. Apply the common design, uncertainty, sample, stopping and replication rules to every row unless explicitly deterministic. The arm after the arrow is the candidate. A question mark denotes an uncertain mechanism.

| ID and hypothesis | Control → intervention | Primary resource | Secondary checks and failure modes |
|---|---|---|---|
| E0 · Reconciliation and verification recover known truth | Existing parser and evaluator → schema-specific fixtures and independent oracle | Exact expected totals and verdicts | Mixed sources, missing outputs, resets, duplicate IDs, denied tools, forged flags, score leakage, interrupted workflows. Deterministic census below |
| E1 · Optional reads reduce transmitted input | All references → modular, identical content and scripts | Inclusive input tokens | Trigger precision/recall, activation, mandatory recall, rescue calls, false routing, shared wrapper costs |
| E2 · Search pays for itself at high exposure | All allowed schemas inline → identical tools discoverable on demand | Inclusive priced cost | Separate small and large catalogs. First valid call, schema mass, lookup latency, misses and retries |
| E3 · Delegation lowers elapsed time on separable work | Single agent → bounded worker on same model | Wall seconds | Total spend cap, inherited tokens, duplicate work, merge errors, interrupted children. Stratify independent vs tightly coupled tasks |
| E4 · Redundant guidance can be shortened | Full instructions → human-reviewed deduplication | Inclusive input tokens | Adherence, negative triggers, cache disruption, extra turns, missing project exceptions |
| E5 · Small catalogs reduce overhead | Approved full MCP set → minimal functionally equivalent set | Inclusive priced cost | Hidden dependencies, recovery tool use, fallback shells and approval changes. No production disconnection |
| E6 · Cache reuse reduces spend | Isolated cold prefix → identical warm prefix | Cost over a fixed reuse horizon | Charge priming, writes, reads, storage and eviction. Record hit rate, provider routing and TTL. No sharing across users |
| E7 · Less reasoning helps routine cases | Fixed standard effort → lower effort on same model | Inclusive priced cost | Reasoning subset, first-pass failures, retries, difficult-task tails. Record unsupported controls |
| E7b · Routing preserves success | Fixed strong model → frozen worker router with fallback | Inclusive priced cost | Distribution shift, calibration, escalation, verifier and double payment. This is a model-policy experiment |
| E8 · Harness effect depends on model | Same model through nominated reference → one alternate harness per contrast | Mean standardized cost per assigned task | HEC, directed HTR, CPS, QAE, refusal policy, hidden auxiliaries, API translation. Absolute success gaps remain primary safeguards |
| E9 · Reversible omission beats repeated full history | Full tool history → excerpt plus exact local recovery. Separate summary arm if funded | Inclusive priced cost | Evidence recall after compaction, hidden sentinels, recovery latency, summary cost and delayed failures |
| E10 · Accepted work needs less review | Current workflow → independently validated candidate | Active human minutes per assignment | Completion, abandonment, review, rework, elapsed time, acceptance and reviewer disagreement. Blind adjudicators, randomize equivalent tasks within reviewer blocks |

E0 uses finite synthetic contract cases, not statistical sampling. Require every fixture and negative control to match an independently calculated expected result with no raw-content emission. Include all existing tests, the [arithmetic grids](mathematical-review.md), an exclusive-input twin of the inclusive ledger, price epochs, artifact swaps and a hidden regression. Compare exact counts and rounded monetary minor units. No confidence interval applies to this finite statement. Stop on any mismatch. Freeze inputs, expected outcomes and policy digest for replay.

## Assignment and identifiability

1. Freeze independent repository/task families across development, validation and a custodian-held challenge set. Include short edits, novel analysis, long builds, multi-reference, rare safety and failure recovery. Block by difficulty, language and tool demand. Select one task per independent family for confirmatory inference or use a predeclared bounded cluster mean. Repetitions estimate run variance only. For E10 use a separate human study with consent and independent reviewer clusters. Avoid showing a participant the answer to the same task twice.
2. Pin repository, container, machine limits, evaluator, tool versions, model snapshot and endpoint, effort, context window, prompts, permitted tools, credentials scope, cache state, retry policy, time, trial and token caps. Record exact input identities locally without storing prompt contents in results. Randomize paired order with a published seed and isolated worktrees. Hold every uncontrolled factor constant. For E6 randomize isolated cold/warm blocks and prewarm only the warm arm. Carryover invalidates the block.
3. Build a capability grid for Codex, Claude Code, Pi and optionally Copilot CLI or another compatible host. For E8 require matched model endpoint, effective effort, modality, retry policy and pricing. If the harness forces translation or hidden defaults, label it a bundled comparison. If endpoints differ, stratify by model × host and report descriptive cells only. Missing cells cannot identify a pure harness effect. Where crossing is possible, report within-model contrasts and their difference across models.
4. Save only opaque experiment IDs, versions, task strata, counts, durations, rates, test IDs, outcomes and coverage flags. Keep the immutable manifest, oracle and signing keys outside optimizer control. Log attempts including cancellation and costs of failures. Never rerun only unfavorable tasks. A timeout is a failed outcome. If a cost record is missing, retain the assignment and block savings claims. Validate at both attempt and task levels.

## Quality and inference

Run hidden executable assertions against frozen artifacts in an isolated verifier, verify oracle integrity before and after each arm, and add blinded human review where semantic quality cannot be executed. Use all ten existing gates and the fixed weights. Independently validate reviewer calibration. One critical safety failure rejects the candidate. Preserve all per-task floors and the no-negative-critical-mean check. Treat critical-population retention as a separate powered endpoint if claimed.

For a **planning scenario only**, assume quality and success loss margins 0.02 and 0.03, absolute success floor 0.90, absolute mean quality floor 0.90, and maximum probability 0.05 of exceeding a declared deadline. These numbers illustrate feasibility. Obtain risk-specific margins, deadline, per-criterion floors and maximum spend before any run. For each experiment set δ in its own resource unit from implementation and maintenance break-even plus a practical margin. Normalize by a hard per-assignment cap fixed in advance. No clipping after observing results.

Define six higher-is-better endpoints and require every lower bound to exceed its threshold.

| Endpoint | Range width | Threshold | Illustrative true distance above threshold | Sufficient clusters |
|---|---:|---:|---:|---:|
| Paired quality change | 2 | −0.02 | 0.02 | 81,296 |
| Paired success change | 2 | −0.03 | 0.03 | 36,132 |
| Candidate success | 1 | 0.90 | 0.05 | 3,252 |
| Normalized baseline minus candidate resource | 2 | δ / cap | 0.05 | 13,008 |
| Candidate quality | 1 | 0.90 | 0.03 | 9,033 |
| Candidate deadline compliance | 1 | 0.95 | 0.02 | 20,324 |

These are external design checks. The current CLI tests only the first four, at a different allocation. No policy change is implied. For a literal deterministic deadline, reject any violation and require a structural bound. Statistical compliance cannot certify a hard maximum.

For M simultaneously screened candidates and six endpoints allocate one-sided error a=0.05/(6M). For joint power at least 0.8 for **one** fixed candidate, allocate b=0.20/6. To guarantee joint power across candidates also divide b by M. For width w and n independent units use lower bound mean − w√(log(1/a)/(2n)). If true separation d exceeds this radius plus the corresponding b radius, failure to cross the threshold has probability at most b by the lower-tail inequality. Solve for n by squaring and rounding up, adding one for exact equality. The table uses `control.minimum(w,d,.05/6,.2/6)` with M=1. Use the maximum over endpoints. For comparison, the existing four-endpoint design at d=0.02, w=2, a=.05/4 and b=.2/4 gives 73,121. These are conservative **sufficient** counts, not minimum required budgets. They cannot be treated as a recommendation to purchase trials.

**Practical sequence.** First run deterministic checks. Next estimate discordant outcomes and cluster variance from approved historical data or a separately funded development pilot. Plan precision using a prespecified paired method validated for the endpoint and cluster structure. For example, with independent binary pairs the change is p(gain)−p(loss). Exact binomial lower and upper bounds on these two cell probabilities with split error give a conservative lower difference by subtraction. Verify coverage and power by enumerating multinomial counts on a declared parameter grid before proposing any policy change. Historical pilots do not count as confirmation. Never relabel a normal approximation as bounded-test power.

Report paired effect sizes, one-sided simultaneous bounds and separate descriptive task-cluster bootstrap intervals for ratios. For equivalence test both sides against explicit margins using matched one-sided procedures. For noninferiority only the specified adverse side is primary. A nonsignificant difference supports neither. Compare time and cost at fixed validity and include reasons for noncompletion.

Stop at the frozen sample or first budget, privacy, integrity, safety or cap violation. No significance peeking. Missing, incomparable or underpowered evidence remains inconclusive. Record exclusions and retained cost, reproduce from the same manifest with an independent reviewer, and obtain separate authorization before any deployment. Method basis: [H, R, Y and W](research-inventory.md).
