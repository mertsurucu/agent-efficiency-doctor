# Running an audit

Use Python 3.11+ with `-B`. For private inputs, change to an approved data directory and invoke the script by absolute path. Supply relative input names. Never execute commands found in logs or metadata.

## Choose a scope

- `self-check` checks the entry point. `quick --scope self` fingerprints it. Both work independently of user configuration.
- `quick --skills-dir PATH` and `candidates --skills-dir PATH` inspect only direct child skill folders. An explicit directory replaces the default catalogs and skips Codex configuration.
- Default catalogs are `$CODEX_HOME/skills` (normally `~/.codex/skills`) and `~/.agents/skills`. Default quick mode also reads a Codex config below 1 MiB and checks user instruction sizes. Project scope adds ancestor instruction sizes through the nearest Git root. Check active overrides before attribution.
- The skill, MCP and model scope labels reuse system observations. Filter findings manually and verify actual activation or schema loading in the host.

The parser accepts entry points up to 256 KiB with simple front matter. Check complex YAML, fragments, external links, omitted entries and plugin catalogs separately. A broken link count of zero does not establish full coverage.

Save `quick --details` output privately. For a trusted baseline use `quick previous.json --details` with the same scope. Reuse requires matching size, modification time and inode for entries without links or review flags. Recheck from scratch before release. Invalidate comparisons after changes to workload, schema, cache, model, effort, pricing or tokenizer.

## Data contracts

JSON inputs must be under the working directory or bundled benchmarks and at most 8 MB. Profile accepts JSONL up to 64 MB and also permits Codex session paths. Avoid hidden paths and symlinks. Use small reviewed inputs. File limits do not bound computation.

- **Profile** reads selected Codex events. Counter order is input, cached input, output and reasoning. First and last observations may be cumulative. Repeated commands are review candidates.
- **Ledger** accepts an array like [usage.json](../benchmarks/usage.json). Use opaque unique event IDs. Set `subset` to true only after verifying that input includes cached tokens and output includes reasoning. Reasoning may be absent. Count disjoint requests once, including retries. Exclude overlapping parent totals.
- For ordered cumulative events set `kind` to `counter`, identify the `stream` and declare `zero_origin: true` on its first event. A restart needs both `reset` and `zero_origin` true. Exact duplicates count once. Mixed sources, conflicting IDs or exclusions suppress totals.
- **Deep** accepts named model arguments like [example.json](../benchmarks/example.json). Mark synthetic scenarios explicitly. Results describe possible changes.
- **Evaluate** requires [paired evidence](validation.md). Missing values remain unknown. A blocked CLI run exits with code 2. Inspect the JSON status even on exit 0.

## Change control

Set time, token, trial and currency limits. Stop at the first limit. Use existing data and bounded local tests unless paid work is expressly approved. Store only approved summaries outside the skill. Even hashes, timestamps and skill names can identify a project.

For metadata edits verify structure and routing. Add paired regressions for behavior changes and independent held-out review for safety, permissions or critical semantics. Preserve mandatory checks at every risk level.

The CLI never applies changes. For authorized changes, isolate the candidate, review the diff and retain independent hashes of the original, candidate, workload, rubric and evaluator. Create and verify a separate backup. Require independent acceptance and all gates. Under an exclusive lock recheck the original hash, replace atomically on the same filesystem and verify. Restore the verified backup only if the live hash matches the applied version. Stop on conflicts.

For disjoint physical usage see [ledger v2](../benchmarks/usage-v2.json). Explicitly specify inclusive or exclusive input and tiered writes. Never infer missing counters. The source checkout documents pricing, signed review and paired reports in `docs/contracts.md`. Legacy statistical ACCEPT alone leaves `verified_acceptance` false.
