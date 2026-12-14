# Evaluating a candidate

## Freeze the design

Before collecting results, record the baseline, candidate, evaluator and dataset hashes, model, tools, seed, randomized order, initial input, repository state, cache conditions, budget and stopping rule. Keep development, validation and sealed confirmation tasks separate. Include simple, complex, long, cross-skill, multi-reference, rare, adversarial and failure cases. Aggregate repeats within each independent task. Retain failures and retry costs. Analyze warm and cold runs separately. Avoid interim significance checks.

Use [policy.json](../config/policy.json). Score each dimension by the fraction of applicable checks passed or a prespecified weighted equivalent.

| Dimension | Evidence |
| --- | --- |
| Correctness | Executable fixtures or expert answers |
| Completion | Distinct requirements met |
| Compliance | Instruction assertions |
| Math | Independent derivations and boundary tests |
| Evidence | Authenticity, relevance, entailment, independence and date |

Assign each defect one primary dimension. Record check IDs, sources and minima. Exclude inapplicable checks only by prior design. Leave unmeasured checks unknown. Blind reviewers to the arm and expected gain, swap order, control length and calibrate against independent labels. Agreement can hide common bias. Count evaluation costs.

## Supply paired data

Use a JSON object with `plan` and `pairs`. Before seeing results, save the plan alone in a private file and compute its pin from the checkout.

```sh
PYTHONPATH=scripts python3 -B -c 'import json,sys,judge; print(judge.digest([json.load(sys.stdin),judge.POLICY]))' < plan.json
```

Store the pin and signed evidence outside optimizer write access. The hash identifies the plan and policy but cannot authenticate the reviewer. Run `python3 -B scripts/doctor.py evaluate pairs.json --pin HASH` with that pin. See `test_confirm` in [the test suite](../tests/test_core.py) for synthetic data.

- `plan.ids` lists unique tasks in order. Supply `floor` for every score, tolerated losses `epsilon` and `success_margin`, absolute `min_success`, practical `saving_min`, per-task cost ceiling `cap` and number of `candidates`. Choose `critical` dimensions in advance. All are critical by default.
- An independent reviewer must substantiate `independent`, `fixed_sample`, `powered`, `heldout`, `comparable` and `reviewed`. These flags are declarations. The code cannot detect leakage or verify provenance.
- Each pair contains `id`, `old` and `new`. Both arms provide `scores` keyed by policy weights, Boolean `success`, inclusive `cost` and all policy `gates` marked `PASS`, `FAIL` or `INCONCLUSIVE`. Missing evidence blocks acceptance.

## Interpret the decision

For $M$ candidates use one-sided error $a=0.05/(4M)$. The four lower bounds must strictly exceed their thresholds.

| Endpoint | Range width | Threshold |
| --- | --- | --- |
| New minus old quality | 2 | Negative quality margin |
| New minus old success | 2 | Negative success margin |
| Old minus new cost | Twice the cap | Minimum saving |
| New success | 1 | Minimum success |

Critical mean declines and per-task floor violations require revision. A failed candidate gate rules out acceptance. Quality superiority requires a separate positive lower bound above a prespecified meaningful margin. No verdict authorizes changes.

For endpoint width $w$, separation $d>0$ and allocated type II error $b$, plan at least $\lceil w^2(\sqrt{-\log a}+\sqrt{-\log b})^2/(2d^2)\rceil$ independent pairs. Allow slack for strict inequalities. Allocate error across joint endpoints and take the largest requirement. Correlated tasks require a new design. See [derivations](proofs.md).

Report first and eventual success, retry and critical error rates, median, standard deviation, worst case, fifth percentile quality and 95th percentile latency and tokens. Nearest-rank tails are descriptive. Group failures by cause. For optional composite scores freeze weights, direction and reference intervals, clip to [0, 1], invert cost axes and scale by 100. Without a justified scale report the underlying measures.

For a worked separation of visible checks and hidden execution see [RSI-Exam §5.4](https://arxiv.org/html/2612.12838v1). For equivalence and distinct retention claims see [Lakens (2017)](https://doi.org/10.1177/1948550617697177). The CLI does not authenticate independent review.

Deep `work` separates elapsed seconds, exclusive child charges and active human minutes. Compare independent and coupled tasks separately. Missing review time stays unknown. Only report incremental success per added cost above zero within budget. External effort trials never change policy.
