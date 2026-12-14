# Choosing a model

Use one resource unit per calculation. Counts and costs must be nonnegative and probabilities must lie in [0, 1]. Undefined ratios return `null`. Treat estimates as scenarios until validated. See [derivations](proofs.md).

## Accounting

Count each disjoint request once. For inclusive input $I$, cached input $K$ and inclusive output $O$, total tokens are $I+O$. At rates $u,c,o$ per million, the variable charge is $((I-K)u+Kc+Oo)/10^6$. At fixed input, caching saves $K(u-c)/10^6$. Add other charges separately. Subscription quota requires its own mapping.

Measure peak occupancy as the maximum observed context load and utilization as the maximum load divided by its corresponding positive limit. Reserve output space before allocating input. The first request includes the user message. Leave unexplained residuals unattributed. Discovery, activation, schema, wrappers, retries, compaction and orchestration may overlap. Report bytes separately when tokenization is unknown.

## Inputs to deep

- **placement** compares an always-loaded block of size `t` with a routing hint `r` and a read costing `t+h` with probability `p`. Positive delta favors deferral. Keep mandatory checks in the core.
- **granularity** uses core `B`, optional payload `R`, per-link cost `r`, read overhead `h` and expected reads `k`. Search zero through `limit`, optionally restricted by `allowed`. Zero means unsplit. For variable demand pass one `k` per positive count. The gap compares the best positive count with the unconstrained continuous bound.
- **partition** takes atomic `sizes`, mandatory `core`, dependencies `deps` and weighted `tasks` of the form `[required_ids, probability]`. Weights sum to one. The first returned group is the core. Ideal routing charges each needed group once. Set `batch` for one shared wrapper per task. The search enumerates up to Bell(m+1) partitions for at most eight optional blocks. For larger sets, compare feasible local moves separately and label the result as the best found.
- **merge** takes marginal probabilities `a,b`, joint probability `j`, payloads `A,B` and common costs `r,h`. Positive savings favor merging. With unequal overheads compare separate expectations against actual merged overhead and union-weighted payload.
- **routing** compares `actual` and independently labeled `gold` block IDs. Supply `size` and `importance` maps. Larger positive `beta` favors recall. Validate critical misses separately.
- **roi** subtracts `setup`, `fixed` and per-task maintenance `per` from `horizon × saving`. For heterogeneous workloads sum segment savings first.

## System comparisons

Add discovery and activation-weighted conditional loads. Count shared overhead once. For model fallback include routing, initial work and escalation probability times conditional extra cost. Include all distinct child, coordination, merge and evaluation work. The longest dependency path bounds elapsed time from below. Compare compaction plus remaining work against continued execution only after checking retention.

Filter infeasible options before comparing Pareto frontiers. Minimize each axis, using 1 − quality for loss. For robust comparisons use worst-case costs over justified scenarios. Normalize preferences and units before weighting, avoid counting success twice and report sensitivity. The Python helper `evsi` takes possible observations as rows and actions as columns of expected losses. It cannot waive required tests.

For cost attribution see [HarnessTax Appendix G](https://arxiv.org/html/2612.05657v1). The placement and partition formulas above are independent models. Test routing overhead empirically as in [MiniMax Code Table 3](https://arxiv.org/html/2612.13801v1).

For optional deep `exposure`, compare distinct use, schema mass used within uninterrupted task-agent episodes and same-request mass. Sum matched full loads minus kept, lookup, rescue and retry loads before averaging. Require complete observations, preserved critical recall and unchanged permissions. Outside calls invalidate savings. Never prune by utilization alone.
