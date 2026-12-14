# Mathematical review

The linked [baseline proofs](../../references/proofs.md) describe models. This review tests their applicability and proposes estimands. H, M and other IDs refer to the [evidence records](research-inventory.md). Symbols and examples here are our independent synthesis unless explicitly attributed. Proposed metrics are not CLI capabilities.

## Common contract

Fix a target workload, matched arms 0 and 1, an independent task or cluster i and one resource unit at a time. Let C be total nonnegative cost per task including failed attempts, Q a preregistered [0,1] score, S a success indicator and V the indicator of success with all required gates passed. Unknown validity blocks inference. A failed gate cannot be bought off. Compare the same task weights in both arms. Equal weights are the default. Freeze any population weights before inspecting results.

Use integer counts and integer minor monetary units or exact decimal input through final rounding. Avoid equality decisions on rounded operands. Record missing and zero separately. For random workloads use task-level paired differences, resampling whole independent clusters together for descriptive intervals. Recompute ratios of totals in every resample. If a denominator can be zero or weakly identified, withhold the ratio and report components plus absolute contrasts. Neither dropping zero resamples nor adding a smoothing constant is justified. Empirical intervals do not cover systematic counter errors. Re-run sensitivity to uncertain rates, missing records and workload mix. The [benchmark protocol](benchmark-plan.md) controls adoption.

## Metric decisions

| Estimand and units | Derivation and interpretation | Failure mode, measurement and check |
|---|---|---|
| Directed HTR = mean C1 / mean C0, dimensionless | Relative resource multiplier for matched assignments. H `3 instead orders expensive over cheap and filters by success similarity | Require positive reference. 8 vs 10 yields 0.8, while H's ordered ratio would be 1.25 only after similarity. Different models confound attribution. E8 |
| HEC = mean(C1 − C0), units/task | Linearity gives difference of means for the same weights. Existing judge.saving.mean has opposite sign | Cost difference can be negative. 8 vs 10 gives −2. At zero baseline HEC remains defined. Pair by task, not by turn. E8 |
| CR = (mean C0 − mean C1) / mean C0 | Algebra gives 1 − HTR. Report as a display transformation only | Compute using paired savings before division to reduce cancellation. Can be arbitrarily negative, maximum 1. With tasks (1,2) and (100,90), pooled saving is 9/101 despite a negative mean percentage. E8 |
| TU = distinct called and exposed tools / distinct exposed tools | Fraction of the observed available set used within a fixed window | Empty set undefined. Report unknown exposures and calls outside the observed set. One call to a 10-token tool with an unused 990-token tool gives 50% by count and 1% by mass. E2 |
| Exposure-weighted TU = Σ b(j,t) u(j,t) / Σ b(j,t) | b is serialized schema mass on request t, u indicates use during its prespecified exposure episode. Weighted mean over repeated exposures. Define episode as consecutive availability within one agent and task | Require same tokenizer, boundaries and stable tool IDs. Exclude absent exposure, withhold if missing. A rarely called recovery tool can be essential. Recompute using same-request calls to show sensitivity. E2 |
| IOR = Σ instruction mass / Σ inclusive input | Fraction of transmitted input assigned to instructions. Distinct from first-call share and billed share | Require disjoint spans and positive total. Tokenizing chunks separately can break additivity. Unknown wrappers remain residual. A repeated cached prefix may dominate tokens yet cost little. E4 |
| ΔQ = mean(Q1 − Q0), score units | Weighted score linearity holds for a fixed rubric. Multiply by 100 for percentage points on a unit scale | Missing criteria of weight m give [observed contribution, contribution + m]. Difference interval [L1−U0,U1−L0]. No paired point claim with unknown scores. A mean can hide critical harm. E0 |
| Subagent incremental slope = ΔQ / (mean C1 − mean C0), quality per resource | An incremental tradeoff only for a strictly more expensive candidate. Consider net value λΔQ − ΔC only with an explicit willingness to pay λ | At zero cost difference report quality only. Lower cost and higher quality dominates if constraints hold. Both losses and savings give a misleading positive slope. Report Δsuccess, elapsed time and failure tails separately. E3 |
| CPS = ΣC / ΣV, resource per verified success | Divide cost per assigned task by verified success fraction. Already `per_success`. Reciprocal is success efficiency when defined | Zero successes undefined, record zero yield for positive cost. One verified win costing 10 and a loss costing 90 yields CPS 100. Count verifier and repair. E0 |
| QAE = ΣVQ / ΣC, quality per resource | Exactly `eta1000 / 1000` in judge.efficiency. For positive individual costs equivalent to a cost-weighted average of task ratios | All-zero cost undefined. Unknown quality cannot be imputed. The preceding example with Q=1 gives 0.01 and eta1000=10, reproduced. A low success rate can still look efficient. E0 |
| Feasible minimum | Minimize expected inclusive C subject to absolute Q and success floors, relative retention, latency ceiling and all safety gates | Screen before ranking. An observed frontier is descriptive. Current per-dimension floors do not certify a population mean or a tail SLA. Use simultaneous lower bounds and an upper bound on latency violation probability. If none pass, retain baseline. E0 |

## Provider accounting

Read [C, CL, GE, OR and PI](research-findings.md#provider-register) before mapping a counter. For each billable request j, partition fresh non-write input U, read K, writes W by retention tier, visible output Y and separately priced reasoning R. These quantities must be disjoint **within the selected tariff**. If the provider bills inclusive output, use that output once and omit the extra R term. If writes carry only a surcharge, charge base input for those tokens once and add only the surcharge. A write price expressed as a full rate replaces the base price.

```text
charge(j) = (u U + c K + Σ w_t W_t + y Y + r R) / 1,000,000
          + token_hours × storage_rate + external_tool_units × tool_rate
C(task)   = Σ charge(disjoint requests) + sandbox + allocated shared overhead
```

Rates above are per million tokens except the displayed per-unit charges. Bill shared storage once over its actual lifetime and allocate by frozen shares summing to one. Split usage at tariff boundaries. Keep quoted API estimates, actual receipts, credits, quota, physical tokens, live occupancy and human minutes in distinct columns. No conversion without a documented mapping. Record currency, region, provider, SKU, tier, validity interval, retrieval date, rounding, rate source and immutable table digest. Keep nominal fixed-list comparisons separate from contemporaneous rates. Suppress monetary totals on unknown mandatory terms. For prospective decisions include only future avoidable costs and report historical investment separately.

**Conservation test.** Inclusive input 100 with 40 reads and 10 disjoint writes implies 50 fresh. An exclusive-input record with 50 fresh and the same cache components must reconcile to 100. With 20 inclusive output including 5 reasoning, total is 120. At illustrative full rates 1, 0.1, 1.25 and 4 the variable charge is 146.5 millionths of a currency unit. Charging writes twice adds 10 millionths. A write in both TTL detail and total still counts once. When a provider uses another convention, do not force this partition. For cumulative streams, Σ(X_t−X_previous)=X_last−X_origin by cancellation. A missing origin, clock reordering or aggregate parent can invalidate task attribution even if counters never decrease.

**Observed weakness.** A synthetic physical row with subset=true, input 100, cached 90, writes 40, output 10 and provider total 999 returned 110. The current schema ignores both extra fields. It validates its narrower contract but cannot certify the richer one. Preserve legacy behavior under its version. Require a new explicit mapping before accepting extended data. Reject that fixture under a disjoint inclusive mapping.

**Cache tests.** Token hit share ΣK/ΣI differs from request hit rate mean(1[K>0]). For equal eligible blocks, one full write priced w and n hits at c beat n+1 fresh requests at u iff n(u−c)>w−u plus storage in equivalent per-block units. With the announced Gemini 4 rates and no storage fee, one realized full hit covers the premium. With one uncertain future reuse, require hit probability greater than 0.25/0.95 ≈ 26.3% assuming a miss pays only fresh rate. A second paid write on a miss changes the inequality. This is a scenario, not a forecast or current tariff.

## Workload models and assumptions

1. **Repeated context.** With m requests, constant prefix B and retained growth g per turn, input sums to mB + gm(m−1)/2 by summing previous turns. Peak in this model is B+(m−1)g. For m=3, B=10 and g=2 these are 36 and 14. Compaction, prefix changes and independent children break the constant-growth model. A tool payload of x retained for k later requests adds kx under fixed routing. Measure actual retention before pricing. Disentangle fresh and cached spans. An aggregate input count cannot reconstruct the peak.
2. **Placement and routing.** Use observed access probability p, not need probability q. If miss rate conditional on need is e and unnecessary-read rate conditional on no need is f, p=q(1−e)+(1−q)f. An always-loaded t versus hint r plus p(t+h) saves t−r−p(t+h). For t+h positive divide to find the threshold. For t=h=0 the gain is −r. Add expected rescue cost qeD only if D excludes any already charged read. With t=100, r=10, h=20, p=0.5 the gross gain is 30. A rescue expectation of 40 reverses it. Missing critical knowledge invalidates the option. For repeated reads estimate the mean realized sum, not a product of dependent averages. Calibrate h by matched empty and nonempty reads with identical wrappers and tokenizer, retain the distribution by host or leave it unknown. The example's 100 is synthetic.
3. **Splitting.** For positive integer N with k≤N expected distinct reads, equal files and fixed k, Nr+kR/N−2√(krR) is a square. Compare feasible integers and the unsplit B+R separately. For k=aN the varying term becomes N(r+ah) and the interior solution disappears. Zero r, k or R and a restricted feasible set require enumeration. The current lower bound excludes the unsplit option. Validate each k(N) even for externally excluded choices before extrapolation. For variable files use recognized demand and reachability. If loading a whole group activates additional dependencies of otherwise unused blocks, closure on demand alone underestimates cost. Require self-contained blocks or recompute closure after grouping. Bell growth limits exhaustive search even with few blocks and many tasks.
4. **Merge and errors.** For probabilities a,b and joint j in [max(0,a+b−1), min(a,b)], subtract union-weighted merged load from separate loads to get r+jh−(a−j)B−(b−j)A. Positive favors merging. For a=b=0.5 and j=0 vs 0.5, the same marginals yield opposite decisions for large files. Jaccard is j/(a+b−j). Zero union or conditioning rate gives undefined. Block precision and recall divide intersection by observed and required sizes respectively. Fβ uses (1+β²)TP/(β²|G|+|D|). Empty union is undefined. Weighted excess and missed importance divide by total observed size and required importance, respectively. Test empty, disjoint, and rare critical sets. Logically necessary material overrides average loss.
5. **Investment.** Define up-front F, time-varying benefits d_t, activation and upkeep v_t in one unit. First recovery is the smallest H with Σ(d_t−v_t)≥F. For constant d>v, ceil(F/(d−v)) recovers models.roi. For F=0 report immediate accounting balance separately from positive return. If d≤v and F>0 recovery never occurs. Negative later returns can undo earlier recovery. ROI divides net by total investment when positive. A probe `roi(3, .1, .1+.2, 0)` returned net zero and break-even 4. Exact decimal inputs imply 3. Use unrounded fixed-point units or parse decimal strings from the source. Never silently round uncertain costs toward acceptance.
6. **System objective.** Expected skill payload is discovery plus the sum of activation probabilities times conditional realized loads, by total expectation. Shared wrappers belong once. Escalation costs include the failed attempt. Elapsed time is bounded below by the longest path, not the sum of parallel calls. The frontier removes any feasible point weakly worse in all losses and strictly worse in one. Equal vectors are ties. EVSI = min_a E loss(a) − E min_a loss(a | observation) is nonnegative since a fixed action remains available. Acquire optional evidence only if its value exceeds acquisition cost. This never waives a hard gate.
7. **Information and reuse.** For finite demand labels G and observed hint X, mutual information H(G)−H(G|X) in bits measures expected uncertainty reduction. It is zero under independence and bounded by demand entropy. A rare mandatory block can have tiny entropy and catastrophic miss cost. Distinct tokenizer units, estimation bias on sparse labels and stale semantic cache keys make bits unsuitable as a billing or safety score. Prefer exact artifact and version matching. No entropy metric in runtime.

## Statistical audit and local checks

[Wilson and Hoeffding background](research-inventory.md#technical-and-statistical-evidence). Invert n(p̂−p)²≤z²p(1−p) for a marginal Bernoulli interval. It does not yield a paired difference interval. With zero observed independent failures solve (1−p)^n=α for the one-sided upper bound, using −expm1(log(α)/n). No trials gives unknown. For calibration report false positives / actual negatives, false negatives / actual positives, precision and recall with their denominators. A perfect all-positive sample cannot identify false acceptance. Tails in judge.summary are nearest-rank descriptions, not confidence guarantees.

Existing formulas in [proofs](../../references/proofs.md) hold under the listed assumptions. The normal planning approximation can understate bounded-test requirements. A deterministic reviewer flag is not an independence test. Lower bounds from judge.bound are one-sided. The paired upper bounds are not jointly protected by the same four-test allocation. See [benchmark plan](benchmark-plan.md).

Independent arithmetic probes passed on Python 3.15.2. Reproduce in the repository with `PYTHONPATH=scripts python3 -B`.

```python
from fractions import Fraction as F
from itertools import product
from math import isclose
from models import granularity, merge

for R,r,k,h in product(range(10),range(5),range(6),range(4)):
    exact = min([F(2+R)] + [2+i*r+k*(F(R,i)+h)
                            for i in range(max(k,1),13)])
    assert isclose(granularity(2,R,r,h,k,12)["cost"], float(exact))

for a,b,j in product(range(11),repeat=3):
    if max(0,a+b-10) <= j <= min(a,b):
        separate = 100+a*33+b*53
        combined = 50+(a+b-j)*83
        gain = merge(a/10,b/10,j/10,30,50,5,3)["saving"]
        assert isclose(gain,(separate-combined)/10,abs_tol=1e-12)
```

The first oracle uses exact rational enumeration on 1,200 inputs. The second compares 286 feasible joint grids to direct expectation. These validate arithmetic over the grid, not the demand assumptions.
