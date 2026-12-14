# Sources and scope

- The [Agent Skills specification](https://agentskills.io/specification) defines the entry point and progressive disclosure. Verify installation and activation separately for [Codex](https://developers.openai.com/codex/skills/), [Claude Code](https://code.claude.com/docs/en/skills) and [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills).
- [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) describes prefix reuse. Check provider-specific usage semantics and pricing before calculating costs. [Evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices) informs test design.
- [NIST on binomial intervals](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm), [sample size](https://www.itl.nist.gov/div898/handbook/prc/section2/prc222.htm), [Hoeffding on bounded sums](https://doi.org/10.1080/01621459.1963.10500830) and [Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/) give mathematical background. The [derivations](proofs.md) state the assumptions specific to this tool.

For offline static counts, set `TIKTOKEN_CACHE_DIR` to a trusted cache containing both `o200k_base` and `cl100k_base` dictionaries. Run `python3 -B scripts/tokens.py` in an environment with tiktoken installed. The helper blocks socket access. Encoding counts cannot establish a model's serialization, context occupancy or billing.

Label findings by evidence type. Distinguish conditional proofs, controlled measurements, statistical estimates, models, heuristics, assumptions, hypotheses and unknowns. Record the method and limits of each claim.

## Evidence by decision

[Harness comparisons](https://arxiv.org/html/2612.05657v1), [tool deferral](https://arxiv.org/html/2612.13801v1), [minimal orchestration](https://arxiv.org/html/2612.02442v2) and [hidden execution](https://arxiv.org/html/2612.12838v1) motivate experiments. Effects depend on workload. Compare [Codex](https://github.com/openai/codex/blob/50c90d2e9294930c2a5ee77eb106498f1e2a096e/codex-rs/protocol/src/protocol.rs#L2626-L2673), [Claude](https://code.claude.com/docs/en/monitoring-usage) and [Gemini](https://ai.google.dev/gemini-api/docs/caching) before combining counters. The checkout keeps full attribution and limitations in `docs/research/`.
