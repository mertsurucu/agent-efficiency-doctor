# Research evidence records

Accessed 2026-12-14. This is a targeted review with explicit counterexamples, not a systematic meta-analysis. First inspect the [baseline](gap-analysis.md), then read each identified paper's methods and results. Compare versions and primary tables, inspect relevant releases and selected open implementations. Exclude popularity, marketing rankings and unverified summaries from effect estimates. No raw research datasets were reanalyzed.

Each record joins bibliography, question and algorithm, dataset and comparator, result and uncertainty, boundary case, reproducibility, local overlap, effort and experiment by ID. Dates are first posting / latest inspected revision, identical for a single date. Unless qualified, publication status is arXiv preprint, identifier and version are in the title link, no separate DOI or venue is asserted. “Verified” means the source and cited passages were checked, never independent replication. Omitted implementation links and licenses are unverified, not evidence that none exist. Paper, dataset, model and code rights are separate. See [pinned projects](#implementation-provenance) for checked code licenses. [Decisions](integration-decisions.md) complete each record.

## H · HarnessTax: How Much Does the Harness Matter for Coding Agents?

[arXiv:2612.05657v1](https://arxiv.org/html/2612.05657v1) · 2026-12-03 · UC Berkeley and Arena. Melissa Z. Pan, Shuo Yang, Negar Arabzadeh, Wei-Lin Chiang, Ion Stoica, Matei Zaharia. [Implementation](https://github.com/HarnessTax/harnesstax).

**Question and method.** How much does harness choice matter given a fixed model? Pair task means and divide mean list-price cost per run. Compare success differences with sign flips, paired bootstrap and Holm adjustment.

**Observed evidence.** Eight models across Claude Code, Pi and Codex on SWE-bench Lite, TB2, TB4 and a six-model TB-Science subset. Table 1 covers 7,092 runs. Tables 13, 31 and 40 are reconstructed in [findings](research-findings.md). Section 4 reports detectable cost differences in 51/72 comparisons and success differences in 2/72 before Holm, 37 and zero respectively afterwards, excluding TB-Science.

**Limits and transfer.** Gateway translation, access method, refusals, caps and incomplete call logs limit attribution. A fixed price list excludes compute. A cheaper harness can fail on images. Code and data links exist, no rerun. Strong comparative preprint, weaker causal evidence outside ablations.

**Local mapping.** ledger + judge → paired contrasts and explicit residuals. E3/E6/E8, medium.

## M · MiniMax Code: Harness Engineering for Agent Efficiency

[arXiv:2612.13801v1](https://arxiv.org/html/2612.13801v1) · 2026-12-08 · MiniMax. MiniMax Code: Bowen Mao, Canyu Cai, Chenhao Zhang, Chunfu Zhou, Dian Li, Dongyang Lian, Fanjing Luo, Guang Zheng, Hanyu Wang, Haotian Long, Hezijian Xiao, Honglin Wang, Hongyan Li, Jiachen Yu, Jiahao Zheng, Jue Dong, Junjie Yan, Kewei Li, Li Xiong, Lirui Wang, Minlong Zhou, Peng Yu, Qihua Han, Qiyue Sun, Shijie Xie, Shuangyuan Wang, Sijie Tong, Tao He, Wenhui Gu, Xiaojie Wu, Xiaoyu Que, Xihao Song, Yan Zhang, Yixuan Diao, Yonghong Duan, Yuan He, Yuan Li, Yuping Guo, Yuting Tao, Zhen Wang, Zhixuan Li, Zijie Han. [Implementation](https://github.com/MiniMax-AI/minimax-code).

**Question and method.** Can a harness reduce token, attention and reuse costs? Compare weighted token sums, requests and accepted work. Defer schemas, batch tools, stabilize the prefix and retrieve older context.

**Observed evidence.** M4 checkpoint, Table 3. Across 200 pairs on 40 gradable tasks with 162 tools, search changed estimated weighted cost by −43.8% (95% interval −64.3 to −25.8%) and pass rate by +4.5 points (−0.5 to +10.5). Authors report noninferiority under their margins. Requests rose from 13.3 to 16.8 (`3, text preceding Table 3). See findings for Tables 6 and 15.

**Limits and transfer.** Vendor ablation, checkpoint and task selection matter. Small catalogs can lose from search. Main-request cost can omit background work. Open client alone cannot reproduce private checkpoints. Moderate mechanism evidence.

**Local mapping.** placement + routing → include search misses and cache effects. E2/E9, medium.

## F · Freehand: The Bitter Lesson Comes to Agent Harnesses

[arXiv:2612.02442v2](https://arxiv.org/html/2612.02442v2) · 2026-12-01 / 2026-12-09 · Microsoft FreeHand project and collaborators. Zezi Zeng, Yuke Zhao, Muzhao Tian, Yifan Yang, Qi Dai, Bei Liu, Kai Qiu, Zhaoxin Luo, Ji Li, Rao Fu, Carlos Castro, Shengyu Fu, Bohan Zhuang, Jihua Zhu, Chong Luo. [Implementation](https://github.com/microsoft/FreeHand).

**Question and method.** Does removing prescribed workflows improve outcomes? Compare mean official score, harmonized per-task cost and normalized runtime, varying control over tools, strategy and memory.

**Observed evidence.** Table 2 v2, Terminal-Bench 4, GPT-6-astra high, 63 tasks and five rounds. Freehand 57.1% and $3.34 vs Codex 54.6% and $6.13. Aggregate permutation results across settings report p<0.001 for score and cost versus comparator groups (text above Table 2). That p-value does not test this row alone.

**Limits and transfer.** Benchmark access and model autonomy are prerequisites. A restricted environment may need specialized tools. Implementation available. v1 and v2 cost numbers differ. Comparative preprint with ablations.

**Local mapping.** catalog + frontier → minimal allowed comparator, never remove safeguards. E4/E5, medium.

## R · RSI-Exam 1.0: Benchmarking Recursive Self-Improvement through Executable Research

[arXiv:2612.12838v1](https://arxiv.org/html/2612.12838v1) · 2026-12-08 · AIMING Lab at UNC and multi-institution collaborators. Xinyu Ye, Kaiwen Xiong, Haoqin Tu et al.. [Implementation](https://github.com/aiming-lab/RSI-Exam).

**Question and method.** Do visible improvements survive unseen evaluation? Freeze a runnable artifact, execute once on hidden inputs and normalize against task-specific anchors.

**Observed evidence.** Introduction, `3.5 and `5.4 Fig. 7. Across 80 tasks and 19 systems (1,520 rollouts), every system declined on hidden inputs. Mean relative decline 14.2%, range 8.1–20.4%. Descriptive aggregate. Starter, reference and ceiling map to 0, 60 and 100. Up to 12 hours per task.

**Limits and transfer.** A secure verifier must reflect the intended outcome. A flawed metric rewards shortcuts. Only a subset of tasks is public. Reproduction requires independent inputs. Strong design precedent, no local effect estimate.

**Local mapping.** judge → separate artifact identity, hidden oracle and provenance. E0, medium.

## A · Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?

[arXiv:2602.11988v3](https://arxiv.org/html/2602.11988v3) · 2026-02-12 / 2026-09-29 · ETH Zurich and LogicStar.ai. Thibaud Gloaguen, Niels Mündler-Sasahara, Mark Niklas Müller, Veselin Raychev, Martin Vechev.

**Question and method.** Do repository instructions help? Compare resolution proportions, steps and cost with generated, developer and absent files using a stratified test.

**Observed evidence.** `4.2 Fig. 3 and Tables 2–3. Four agent settings on SWE-bench and CTXbench. Generated context lowered resolution in five of eight comparisons. None versus generated p=0.87 and 0.37. CTXbench developer versus none p=0.21, developer versus generated p=0.038.

**Limits and transfer.** Results depend on existing documentation, repo selection and agent. Human instructions can help. Nominal p-values do not establish universal harm. Comparative evidence, use published tasks and matched files.

**Local mapping.** quick → preserve unique instructions, test redundant guidance. E4, low.

## O · The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for Agent Context Management

[arXiv:2508.21433v3](https://arxiv.org/html/2508.21433v3) · 2025-08-29 / 2025-10-27 · JetBrains Research and Technical University of Munich. Tobias Lindenbauer, Igor Slinko, Ludwig Felder, Egor Bogomolov, Yaroslav Zharov.

**Question and method.** Can older observations be masked cheaply? Compare rolling masking and LLM summaries to full history by solve rate and cost per instance.

**Observed evidence.** DL4C camera-ready version. `4 Table 1, SWE-agent on SWE-bench Verified, Qwen3-32B. Raw 17.0% at $1.12, masking 15.0% at $0.55 and summary 16.0% at $0.50. Authors mark the cost changes significant using bootstrap intervals. Solve-rate noninferiority remains unestablished.

**Limits and transfer.** Masking can hide a prior diagnostic. Summary calls can increase trajectory length. Reproduce with fixed runner and retention questions. Moderate transfer.

**Local mapping.** profile → reversible excerpt and rescue test. E9, medium.

## T · Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity

[arXiv:2507.09089v2](https://arxiv.org/html/2507.09089v2) · 2025-07-12 / 2025-07-25 · METR. Joel Becker, Nate Rush, Elizabeth Barnes, David Rein.

**Question and method.** Does access shorten implementation time? Randomize allowance by issue and compare time ratios with expert forecasts.

**Observed evidence.** `3 Figs. 1 and 5, Appendix D.5. Experienced maintainers completed 136 allowed and 110 disallowed issues. Estimated time increased 19% with access, mostly Cursor Pro and Claude 3.5/3.7 Sonnet. Use the paper's uncertainty analysis, no independent significance claim.

**Limits and transfer.** Familiar repositories and early tools. Human participants and original environments cannot be replayed exactly. A novice on a greenfield task may differ. Randomized evidence for that population.

**Local mapping.** efficiency → separate review, rework and elapsed time. E10, medium.

## B · AI Agents That Matter

[arXiv:2407.01502v1](https://arxiv.org/html/2407.01502v1) · 2024-07-01 · Princeton University. Sayash Kapoor, Benedikt Stroebl, Zachary S. Siegel, Nitya Nadgir, Arvind Narayanan.

**Question and method.** Can cheap baselines dominate complex agents? Minimize inference cost at a fixed accuracy, then inspect the nondominated set.

**Observed evidence.** `2.2 Fig. 1. Five runs over 164 HumanEval problems. Simple baselines improve the observed cost–accuracy frontier. `5.1 discusses WebArena overfitting. Descriptive comparison.

**Limits and transfer.** Repeated sampling can exploit test feedback. Fixed test sets and price lists age. Recreate comparisons on disjoint tasks. Methodological evidence.

**Local mapping.** frontier → include cheap baseline and charge retries. E8, low.

## D · Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters

[arXiv:2408.03314v1](https://arxiv.org/html/2408.03314v1) · 2024-08-06 · UC Berkeley and Google DeepMind. Charlie Snell, Jaehoon Lee, Kelvin Xu, Aviral Kumar.

**Question and method.** How should inference compute vary with difficulty? Allocate budget by estimated difficulty between revisions and verifier-guided search.

**Observed evidence.** MATH, PaLM 2-S* experiments, Figs. 1 and 3. Low-budget beam search can beat best-of-N, then lose the advantage at higher budgets. No coding-agent effect size inferred.

**Limits and transfer.** Requires calibrated difficulty and a capable verifier. Oracle difficulty is unavailable online. Checkpoint-specific replication. Indirect evidence.

**Local mapping.** routing → compare fixed effort before adaptive escalation. E7, high.

## L · RouteLLM: Learning to Route LLMs with Preference Data

[arXiv:2406.18665v4](https://arxiv.org/html/2406.18665v4) · 2024-06-26 / 2025-02-23 · UC Berkeley, Anyscale and Canva. Isaac Ong, Amjad Almahairi, Vincent Wu, Wei-Lin Chiang, Tianhao Wu, Joseph E. Gonzalez, M Waleed Kadous, Ion Stoica. [Implementation](https://github.com/lm-sys/RouteLLM).

**Question and method.** Can preferences route inexpensive queries? Threshold predicted strong-model advantage, compare quality against strong-call fraction and random routing.

**Observed evidence.** Tables 1–3. GPT-4 versus Mixtral-8x7B. Arena-trained ranking and matrix factorization help on MT-Bench. Arena-only transfer weakens on MMLU and GSM8K. Augmentation changes results. No general coding significance claimed.

**Limits and transfer.** Preferences can miss correctness. Actual resource savings depend on output length and fallback. Code and data linked by authors. Indirect evidence.

**Local mapping.** read + calibration → test worker routing under distribution shift. E7b, high.

## P · LLMLingua-2: Data Distillation for Efficient and Faithful Task-Agnostic Prompt Compression

[arXiv:2403.12968v2](https://arxiv.org/html/2403.12968v2) · 2024-03-19 / 2024-08-12 · Tsinghua University and Microsoft. Zhuoshi Pan, Qianhui Wu, Huiqiang Jiang, Menglin Xia, Xufang Luo, Jue Zhang, Qingwei Lin, Victor Rühle, Yuqing Yang, Chin-Yew Lin, H. Vicky Zhao, Lili Qiu, Dongmei Zhang.

**Question and method.** Can distillation compress arbitrary text? Train a binary keep/drop classifier and rank tokens under a budget.

**Observed evidence.** Findings of ACL 2024 per author record. `4 and Table 2. On LongBench the roughly threefold task-agnostic compression row reports 42.4 average against original 44.0, code 62.8 against 54.2. Descriptive, heterogeneous outcomes.

**Limits and transfer.** MeetingBank distillation and benchmark metrics do not protect mandatory constraints. A dropped negation may reverse a rule. Training and inference dependencies. Indirect evidence.

**Local mapping.** placement → test manual modularization first. E1, high for learned compression.

## S · SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks

[Li, Liu, Chen et al., arXiv:2602.12670v4](https://arxiv.org/html/2602.12670v4), 2026-02-13 / 2026-06-14. Multi-author project, lead institution unconfirmed. Compare curated resources with none by paired task pass-rate difference. Table 2, 87 tasks, Codex with GPT-5.5, 46.8% to 66.5% (+19.7 percentage points). Fig. 5 separates invocation from resolution. Descriptive for this configuration. Bundling scripts and procedural knowledge changes capability. This is no estimate of the effect of splitting the same text. Hold assets fixed and include a negative trigger. E1, medium, benchmark evidence.

## U · Can coding agents accelerate social science?

[Thomas Lyttelton, Maxim Massenkoff and Nathan Wilmers](https://www.anthropic.com/research/social-science-rct), MIT project with Anthropic, 2026-12-07. Research report, revision and DOI unverified. Does tool access improve research productivity? Estimate intention-to-treat differences with baseline adjustment. Introduction and `04, Figs. 5A and 6A. Randomized nonusers received two months of Claude Code access (400) or control (560). At six months, projects started rose 14%, papers submitted or posted rose an estimated 4% with an interval spanning zero. Automated quality change +0.02 SD also spans zero. Prior adopters were not randomized. Self-reports, optional papers, follow-up delay and an Opus 5.5 grader limit inference. No direct verification-time outcome. Study design is inspectable, exact cohort replication infeasible. Stronger for access than mechanism. Track accepted output and human burden separately in E10, medium.

## Implementation provenance

These are source inspections, not ports. Paths, line spans and versions identify the material consulted. No code, examples, datasets or weights were copied. Licenses were checked in the corresponding repository LICENSE at each revision. A repository license does not establish rights to underlying datasets. The project's [MIT license](../../LICENSE) stays unchanged.

| ID and owner | Exact revision and file | License | Observation and attribution category |
|---|---|---|---|
| H · HarnessTax | [README.md L17–24](https://github.com/HarnessTax/harnesstax/blob/98de03a45a9e3ad70293f48f361e0e8d8e3f9cf6/README.md#L17-L24) | Apache-2.0 | Local accounting overlaps existing functionality. Architectural comparison |
| M · MiniMax-AI | [README.md L53–54](https://github.com/MiniMax-AI/minimax-code/blob/787f87af8420e55fb7f3c51e254db696e6eb3ab2/README.md#L53-L54) | MIT | Tool orchestration and compaction as research hypotheses only |
| F · Microsoft | [README.md L139–152](https://github.com/microsoft/FreeHand/blob/a5e3ebefb17393649549ff855551e4fd74bccadc/README.md#L139-L152) | MIT | Single-tool comparator, no permission change. Architectural inspiration |
| R · AIMING Lab | [README.md L28–29](https://github.com/aiming-lab/RSI-Exam/blob/f3b92fa9c95e8351a91b5ad0799ce1d2859ba444/README.md#L28-L29) | MIT | Visible/hidden split as proposed evaluation adaptation |
| C · OpenAI | [protocol.rs L2626–2673](https://github.com/openai/codex/blob/50c90d2e9294930c2a5ee77eb106498f1e2a096e/codex-rs/protocol/src/protocol.rs#L2626-L2673) | Apache-2.0 | Data contract for cache writes, family IDs and usage scopes. Independent adapter proposed |
| Z · Zilliz | [GPTCache README.md L382–394](https://github.com/zilliztech/GPTCache/blob/a74ac654473f7bf4109118e8576945161616e17a/README.md#L382-L394) | MIT | Embedding distances can select near matches. Architectural counterexample, no measured benefit accepted. Similar text can name a different commit |

## Technical and statistical evidence

- **G**. [Agent Skills specification](https://agentskills.io/specification), Progressive disclosure, and [Codex skills](https://developers.openai.com/codex/skills/). Metadata precedes body loading. This is a contract, not a local token measurement. E1.
- **J**. Adam Jones and Conor Kelly, Anthropic, [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp), 2025-11-04, Progressive disclosure. Discover capabilities on demand and filter large results locally. Architectural examples only. No controlled quality estimate. Additional execution surfaces require isolation. E2.
- **K**. Prithvi Rajasekaran, Ethan Dixon, Carly Ryan and Jeremy Hadfield, Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 2025-09-29, long-horizon tasks. Compaction, notes and delegation can transfer state. Missing identifiers can invalidate recovery. Engineering hypotheses. E3/E9.
- **W**. [NIST Wilson interval](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) and [planning guidance](https://www.itl.nist.gov/div898/handbook/prc/section2/prc222.htm). Method references for rate uncertainty. Paired inference needs a different design.
- **Y**. Wassily Hoeffding, UNC, [Probability Inequalities for Sums of Bounded Random Variables](https://doi.org/10.1080/01621459.1963.10500830), JASA 1963, bounded independent sums. [Daniël Lakens, Equivalence Tests](https://doi.org/10.1177/1948550617697177), Social Psychological and Personality Science, 2017, TOST. Bibliography checked, see independent derivation in [math](mathematical-review.md). No source code used.
- **V**. Stephen Boyd and Lieven Vandenberghe, [Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/), Cambridge University Press, 2004, chapters 3–4. Convexity and constrained objectives. The discrete file model is independently derived.
- **E**. [OpenAI evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices), evaluation design. Use task-specific checks and independent labels, without assuming model grading accuracy.
- **C, CL, PI, GE, OR, OC, ME, CU**. Official product documentation, exact field names, release dates, cost caveats and status are kept in [the provider register](research-findings.md#provider-register) to avoid duplicating mutable facts. These establish documented interfaces only. Publication dates for continuously updated pages are unknown unless explicitly listed. No empirical significance, dataset or DOI applies to these contracts.

## Secondary and incomplete evidence

- [Yash Thakker, explainx, 2026-12-09](https://explainx.ai/blog/harnesstax-coding-agent-harness-cost-claude-code-codex-pi-berkeley-december-2026) summarizes H. It is not independent replication. Only the original paper supports the ratios used here.
- The [Managed Agents dashboard](https://aistudio.google.com/agent-dashboard) returned a login page. No private dashboard or account-level rates were inspected. The Google changelog is the evidence for features.
- A standalone Codex CLI telemetry URL did not resolve. Use the official advanced configuration page instead. The direct GitHub compare page was inaccessible through web retrieval. GitHub connector comparison and tagged source were available. No later stable release was established in the inspected release snapshots.
- The RSI-Exam author list was truncated by the index. Use the linked paper for complete credit. Some DOI redirects, the BMJ page and a PMC mirror were unavailable. No numerical or adoption decision depends on those pages. The [FDA noninferiority page](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/non-inferiority-clinical-trials) concerns clinical trials. Its domain-specific margins are out of scope.
- [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) was screened for positional effects only. No effect size or algorithm is imported. Full cross-provider comparability, exact private prompt lengths, realized billing and all local causal savings remain unverified.
