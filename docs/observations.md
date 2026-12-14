# Measuring recovery, delegation and escalation

Use the [sample](../benchmarks/observations.json) as a schema. From the checkout root run the following local checks.

```sh
python3 -B scripts/doctor.py deep benchmarks/observations.json | python3 -B scripts/review.py
python3 -B benchmarks/trial.py benchmarks/trial-plan.json benchmarks/trial-rows.json --pin 76be24dd701af4d108b7683e6f50099a5e6b2bd718d4c601060d9ec43664e949
```

For machine-readable output omit the pipe. Supply either deep block or both and set the required boolean `synthetic` accurately. Use opaque IDs and nonnegative integer observations. Freeze assignments, units and exclusions before collection. Claims of coverage and control in these inputs come from the collector. No code here authenticates them or authorizes adoption. Keep the existing independent evaluation gates.

## A7 · Measure work first (E3, E10)

Match one old and one new run per task. Keep the same model for a delegation comparison. Declare the expected number of pairs and total candidate spend cap. Record all outcomes, including abandonment. Use independent and coupled strata. Record inherited tokens and duplicate work counts as diagnostics only.

Each arm supplies observed wall seconds and a root-first agent list. Every subsequent agent references an earlier parent in that arm. Each span is [unique charge ID, start second, stop second, exclusive cost]. Use one clock relative to assignment start. Spans are ordered and disjoint per agent. Charge IDs are unique across the study. Reconcile span counts against the independent charge count. Never repeat a child's bill in its parent. A bad join blocks the report. Distinct IDs cannot detect a bill mislabeled by the collector.

Elapsed time is measured directly. Agent seconds sum interval lengths across workers, so 6 and 5 overlapping seconds can fit into 8 wall seconds. Child totals are subsets. Human records are [person ID, review or rework, start, stop]. Use null for missing time and an empty list for observed zero. Partial time sums cover observed assignments only. Mean active minutes per assignment require full coverage. Do not monetize human time.

Within a group of n pairs, subtract old from new. Dividing the acceptance difference by n and the cost difference by n cancels n in their ratio. Report this slope only for strictly positive incremental cost within budget. The synthetic independent task saves four seconds at four additional cost units. The coupled task adds the same spend, gains no time and loses an acceptance. Never pool these examples as a deployment rule. A human study still requires consent, randomized reviewer blocks, disagreement tracking and blind adjudication.

## A6 · Exposure and recovery (E2, E4, E5, E9)

Use a fixed observation window, stable tool IDs and one tokenizer. Each unique request supplies a complete map of serialized schema sizes and a call list. Sequence numbers start at one per task and agent. Include empty maps. Missing observations, changed permissions, lost critical evidence or gaps block the analysis. Outside calls count distinct unavailable IDs per request and suppress the recovery estimate.

Count utilization divides distinct tools called while exposed by all distinct exposed tools. For the weighted metric divide used schema mass by total schema mass. A call credits the whole uninterrupted availability episode for that tool, including earlier requests. The streaming algorithm credits accumulated mass on the first call and subsequent mass once. Absence resets the episode. Same-request weighting credits only the current request. Empty denominators yield null. Low use alone says nothing about necessity.

On each matched observation subtract kept, lookup, rescue and retry loads from the full alternative. Use disjoint loads in a single declared unit, including wrappers and repeated reads. Schema sizes are diagnostic and never added again. Sum differences before averaging to retain dependence. Record ordinary reads, rescues and rescue milliseconds separately. In the example 200 − 20 − 120 − 80 = −20. For instruction changes independently check adherence and exceptions. For recovery check versioned evidence, delayed failures and hidden sentinels. No tools are disabled.

## A8 · External experiments only (E7, E7b)

Freeze the exact bytes of a [plan](../benchmarks/trial-plan.json) with an external SHA-256 pin before obtaining [paired rows](../benchmarks/trial-rows.json). Bind the policy ID to the externally frozen worker, verifier and fixed fallback. Use one held-out observation per unique family. E7 changes effort on one model. E7b compares different models at fixed effort. Check provider, support, domain, policy and independently assessed drift and critical outcomes. On invalid evidence retain the fixed policy. No training, traffic routing or settings changes occur here.

Charge setup (including training and evaluation), worker, verifier, retries and every fallback once. The fixed bill includes its own retries. Average fallback contribution equals escalation frequency times mean conditional fallback charge. Require observed worker misses to estimate escalation recall. Reject recall below the plan floor. Use pre-outcome predictions of final failure in basis points. The Brier score averages squared probability errors. Ten equal-width bins, with probability one in the last bin, give calibration error by summing absolute within-bin signed residual totals and dividing by sample count. Reject errors above the frozen ceiling. Small samples and coarse bins can hide miscalibration.

For loss L per failure, observed net equals fixed spend minus candidate spend plus L times fixed failures minus L times final failures. Replace final failures with summed predicted probabilities for a conditional sensitivity estimate against the observed baseline. Divide `expected_net_bp_units` by 10,000. Here spend falls from 40 to 36 but two 5% risks at loss 50 imply expected net −1. These two examples cannot validate a verifier.

## A9 · Excluded

No semantic reuse or automatic compression. Reconsider only in a separate proposal with licensed local evidence, correct version selection and complete critical recall. No savings credited.

## Before and after

Compared with [2e4a6c5](https://github.com/mertsurucu/agent-efficiency-doctor/commit/2e4a6c5d5f43c477d1c2a7627f6ad7eaf04807dc) on Python 3.15.2. Run `python3 -B benchmarks/compare.py` in each checkout for six rounds alternating which runs first. Values are medians of six process medians, each using 11 warm samples. Peak traced bytes exclude prebuilt inputs. Synthetic timings overlap across versions.

| Measurement | Before | After |
|---|---:|---:|
| Profile 5,000 events, ms | 4.564 | 4.5375 |
| Profile peak bytes | 2,213 | 2,213 |
| Ledger 2,500 requests, ms | 5.0335 | 4.993 |
| Ledger peak bytes | 315,508 | 315,508 |
| Ledger total tokens | 300,000 | 300,000 |
| Runtime snapshot, ms | 1.663 | 1.6515 |
| Snapshot peak bytes | 15,495 | 17,358 |
| Selected payload across six cases, bytes | 63,093 | 65,079 |
| Full payload across six cases, bytes | 137,622 | 141,594 |
| Static content assertions | 12/12 | 12/12 |

The two references add 62 and 48 tokens respectively in both cached tiktoken 0.14.0 encodings. Entry cost stays 305 o200k_base and 308 cl100k_base. No extra automatic reads. New operations have no baseline counterpart. Warm medians over 11 batches of 1,000 calls on the loaded examples were 7.46 µs for exposure, 16.29 µs for work and 5.41 µs for trial analysis, excluding file reads and pin checks.

[Independent tests](../tests/test_observations.py) enumerate 729 availability histories, 400 cost pairs and 400 risk pairs. These check arithmetic and rejection paths. They cannot establish production quality, causal effects or actual human savings. See the [experiment plan](research/benchmark-plan.md) before collecting external evidence. To roll back, omit the optional blocks and trial command or restore the baseline checkout. No data migration is needed.
