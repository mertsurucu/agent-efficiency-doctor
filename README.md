# Agent Efficiency Doctor

A local, read-only [Agent Skill](https://agentskills.io/specification) and Python CLI for answering a practical question **Which changes reduce context or cost while preserving verified task outcomes?**

Inspect skill catalogs, reconcile token counts, model when to split instructions and compare paired runs. The core uses Python 3.11+ with no third-party packages, API keys or model calls. Signed review and static token counting are optional extras.

## Try it in a minute

```sh
git clone https://github.com/mertsurucu/agent-efficiency-doctor.git
cd agent-efficiency-doctor
python3 -B scripts/doctor.py self-check
python3 -B scripts/doctor.py deep benchmarks/example.json | python3 -B scripts/review.py
```

The first command after checkout checks the entry point and local links. The second runs three independent synthetic examples. Look for an optimal split of **20**, a partition cost of **485**, and a net return of **−55**. The report stays `INCONCLUSIVE` because a model alone cannot establish production quality.

## Check the cost of a shortcut

Run `python3 -B scripts/doctor.py deep benchmarks/observations.json | python3 -B scripts/review.py` from the checkout. The sample uses half the available tools by count but only 1% by schema mass. Recovery turns a projected saving into a loss. The same report separates elapsed time from child and human work.

See the [observation contracts and offline trial](docs/observations.md) for paired examples, formulas, benchmarks and limits. These analyses cannot change the active model or grant permissions.

## Why splitting can help

Suppose a skill has $B$ mandatory tokens and $R$ optional tokens. Split the latter into $N$ equal references. Each link costs $r$ tokens on every activation. Each read adds $h$ tokens of overhead. If a task reads an average of $k$ distinct references, its expected load is

$$C(N) = B + Nr + k(R/N + h).$$

More files reduce irrelevant payload but add routing text. With fixed $k$ and positive $r,k,R$, the continuous minimum occurs at $N^*=\sqrt{kR/r}$. The CLI compares feasible integers with the unsplit cost $B+R$.

In the example, $B=500$, $R=12000$, $r=60$, $h=100$ and $k=2$. At 20 files, the model predicts **3,100** tokens instead of **12,500**. If every task needs every file, splitting adds overhead. Use measured demand and dependencies before changing anything. See the [derivation](references/proofs.md) and [model guide](references/models.md).

A shorter run can still be worse. For task quality $Q_i$ in $[0,1]$, verified success indicator $V_i$ and inclusive cost $C_i$, the reported efficiency is

$$\eta_{1000}=1000\frac{\sum_i V_iQ_i}{\sum_i C_i}.$$

Failures still consume resources. The evaluator separately checks quality, success and savings with simultaneous lower bounds. [Evaluation protocol](references/validation.md) explains why an attractive ratio alone cannot justify adoption.

## Install as a skill

Review the checkout first. From its root, choose **one** unused destination for your host. This POSIX example installs a copy without Git history.

```sh
dest="$HOME/.agents/skills/agent-efficiency-doctor"
mkdir -p "$(dirname "$dest")" && mkdir "$dest" &&
  cp -R SKILL.md scripts references config benchmarks tests LICENSE "$dest/"
```

| Host | Personal destination | Verify in a fresh session |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/agent-efficiency-doctor` | Mention `$agent-efficiency-doctor` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/agent-efficiency-doctor` | Invoke `/agent-efficiency-doctor` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) | `~/.copilot/skills/agent-efficiency-doctor` or the shared Codex path | Run `/skills get agent-efficiency-doctor` |

For another client, point it to [SKILL.md](SKILL.md) or use the CLI directly. Host permissions and automatic discovery vary. To uninstall, move the installed folder outside the discovery path and restart the session.

> Audit the skills in this project's .agents/skills directory. Report broken links and possible duplicates. Estimate which references are worth splitting. Keep all changes pending review.

## Practical audits

Run these commands from the checkout. Supply a directory containing one subfolder per skill.

```sh
python3 -B scripts/doctor.py quick --skills-dir "$HOME/.claude/skills"
python3 -B scripts/doctor.py candidates --skills-dir "$HOME/.copilot/skills"
python3 -B scripts/doctor.py ledger benchmarks/usage.json
```

The [sample ledger](benchmarks/usage.json) records 100 input tokens including 40 cached, and 20 output tokens including 5 reasoning tokens. Total usage is **120**. For other providers, normalize their records to this contract before comparison.

| Command | What it tells you |
| --- | --- |
| `quick --details` | Catalog fingerprints and metadata for a later comparison |
| `candidates sessions.csv` | Skills to review using optional session hits |
| `profile session.jsonl` | Observed Codex counters, repeated calls and command output sizes |
| `deep benchmarks/example.json` | Estimated placement, partition or investment outcomes |
| `evaluate pairs.json --pin HASH` | Whether paired evidence clears a frozen policy |

Without `--skills-dir`, catalog commands use Codex and shared user paths. Only `profile` decodes native session logs, currently for selected Codex events. See [input formats and privacy](references/operations.md) and the [optimization checklist](references/optimization.md). Keep reports private. Never submit real logs in issues.

## Verify measurements

```sh
python3 -B scripts/doctor.py ledger benchmarks/usage-v2.json
python3 -B scripts/bench.py --release
```

The versioned example reconciles cached reads, tiered writes and a synthetic receipt. Paired reports keep failures in cost totals. Optional Ed25519 verification binds the plan, artifacts and results to a trusted reviewer. Legacy ACCEPT is statistical only. Check `verified_acceptance` separately. See [contracts and examples](docs/contracts.md) and [local benchmark results](docs/benchmark.md).

## Development

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/bench.py
```

Run `python3 -B scripts/bench.py PIN DESIGN_PIN` with both printed digests for eight synthetic routes. Passing only PIN replays the original six. This checks delivered bytes and reference coverage. It cannot measure model quality or billing. Optional `scripts/tokens.py` needs `tiktoken` (tested with 0.14.0) and cached dictionaries for both encodings. See [sources and limits](references/sources.md).

Released under the [MIT License](LICENSE).

## Research notes

The [evidence inventory](docs/research/research-inventory.md) and [integration decisions](docs/research/integration-decisions.md) separate published findings from proposed changes. Start with the [local audit](docs/research/gap-analysis.md) or the [benchmark design](docs/research/benchmark-plan.md). The archive stays outside the skill installation.
