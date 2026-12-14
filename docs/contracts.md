# Measurement and review contracts

The CLI reads local files. Keep private records and key material outside the checkout. The examples below use synthetic data. Coverage always refers to supplied records. No schema can detect a request omitted by every source.

## Accounting

The original ledger array still supports disjoint physical requests or cumulative streams. Version 2 uses an object with `version: 2` and a nonempty `requests` array. Use [the complete example](../benchmarks/usage-v2.json) as a template. Never wrap raw session logs in this format.

| Field | Contract |
|---|---|
| scope, origin | Literal `request` and an opaque source identifier. Exclude thread and parent aggregates |
| id, task, attempt | Globally unique request key, task key and positive attempt number. A retry is a distinct request |
| agent, parent | Agent key and parent agent key within the task. Use null for roots. Reuse an agent key only for one parent. Missing parents and cycles invalidate totals |
| input_mode | `inclusive` includes reads and writes in input. `exclusive` counts fresh input only |
| input_tokens, cached_input_tokens, writes | Nonnegative counts. Map each write tier to a disjoint count. Supply an empty map only for known zero writes |
| cache_write_input_tokens | Optional total for checking the tier sum. Never added again |
| output_tokens, reasoning_output_tokens | Inclusive output and optional subset. Missing reasoning makes total reasoning unknown |
| total_tokens | Independently reported inclusive input plus output. Do not invent a total to make a record pass |
| sku, date, extras | Needed for pricing. Freeze provider, region, model, service and retention in the SKU. Date is the billing day. Allocate tool, sandbox and storage charges exactly once in the same currency |

The parser rejects unknown row fields. IDs and commands never appear in the report. An identical record counts once. A conflicting ID or unknown input convention suppresses usage totals. For CLI logs, `observed_exits` and `identified_calls` give denominators. A null repeat count means no usable command keys.

Verify field semantics against the [Codex protocol](https://github.com/openai/codex/blob/50c90d2e9294930c2a5ee77eb106498f1e2a096e/codex-rs/protocol/src/protocol.rs#L2626-L2673) and [Claude Code monitoring](https://code.claude.com/docs/en/monitoring-usage). Raw Claude and Pi sessions need an independently validated conversion. No collector is installed.

### Pricing

Supply a trusted local `tariffs` array of effective rows, each with a source label, a three-letter currency and a non-overlapping interval [from, until) per SKU. Only include applicable effective schedules. Check [announced changes](https://ai.google.dev/gemini-api/docs/caching) separately. Use full rates per million tokens, including full write rates. Convert a surcharge to its full rate first. Supply exact decimal strings for money. Do not charge a separate reasoning line or re-add retries, child calls or evaluation already represented by requests.

For each record, multiply fresh input, reads, tier writes and output by their rates. Divide their sum by one million and add extras. The sample gives (50 + 4 + 12.5 + 80) / 1,000,000 = 0.0001465 USD. The optional receipt is compared by subtraction. A missing rate, mismatched currency or overlapping epoch yields UNKNOWN billing while valid usage remains available. The tariff digest identifies supplied data and cannot authenticate prices. This is a list-price estimate, never a quota calculation.

For `deep.roi` use decimal strings for exact input boundaries. The helper computes the first nonnegative return by exact rational arithmetic. Legacy floating inputs tolerate one representable step at recovery to absorb expressions such as 0.1 + 0.2. Net and ROI are returned as JSON numbers. Strings preserve a genuine one-step difference. Zero investment leaves ROI undefined.

## Paired reports

Run `python3 -B scripts/doctor.py evaluate pairs.json --pin HASH`. The [existing plan](../references/validation.md) remains valid. Each arm can additionally include `latency_ms` and `attributed` (the measured, non-overlapping part of inclusive cost). Unmeasured attribution is unknown. A failed gate still charges the attempt. Missing costs suppress complete comparisons while observed subtotals stay visible. A comparison is descriptive even when a plan pin fails.

- `htr` divides candidate total by baseline total. `hec` averages candidate minus baseline cost. `cr` divides total savings by baseline total. A zero baseline leaves both ratios undefined.
- `cps` divides all costs by verified successes. `qae` divides successful quality by all costs. The latter is eta1000 divided by 1000. Unknown validity blocks these estimates unless failure is known.
- For a signed harness comparison set `plan.controls.old` and `plan.controls.new` to equal maps of opaque string identifiers for model, endpoint, effort, tools, cache, pricing, retry, environment, repository, instructions, window and budget. Any mismatch keeps the configuration label. Even a match cannot prove causal attribution.

This directed comparison differs from the ordered ratio conditional on similar success in [HarnessTax §3](https://arxiv.org/html/2612.05657v1). See [mathematical review](research/mathematical-review.md).

## Independent review

Legacy `decision` is a statistical result. Only check `verified_acceptance` for the additional evidence requirements. Neither authorizes automatic deployment. For this optional path install `cryptography` in a separate trusted Python environment (tested with 50.0.2). Without the library, signed evidence cannot pass. Signing belongs to an independent custodian. The verifier only receives a public key.

1. Outside optimizer access, stage the immutable artifacts as baseline.bin, candidate.bin, workload.bin, rubric.bin and oracle.bin. Each must be a regular file up to 64 MB. Use the actual artifacts or separately verified content manifests. Keep hidden inputs inaccessible to the optimizer. Run verification on the custodian side. A manifest hash alone cannot verify files referenced inside it.
2. In the reviewed checkout, set `plan.review.artifacts` to the result of `control.evidence_hashes(directory)` using `PYTHONPATH=scripts`. This includes the evaluator fingerprint. Add integer `version` 1, ordered `families` aligned with task IDs, disjoint `development_families` and an `expected` map of planned quality change, success change, absolute success and saving under keys `quality`, `success`, `success_abs`, `saving`. Use one row per independent family. Freeze `judge.digest([plan, judge.POLICY])` externally **before** collecting outcomes.
3. The four original lower tests retain alpha/(4 × candidates). For each endpoint compute the [bounded planning requirement](../references/validation.md) with beta 0.20/4. The verifier uses the maximum plus one for strict inequality. Power is conditional on the specified alternatives and independent clusters. It does not certify external validity, critical gates or the additional proposed six-endpoint study. Do not split an oversized study into separate acceptance tests to evade the 8 MB input cap.
4. After independent hidden testing, supply top-level `attestation` with Boolean `sealed`, `no_leakage` and `independent_review`. The custodian uses [Ed25519](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/) to sign the raw 32 bytes from `bytes.fromhex(judge.digest(["aed-review-v1", pin, pairs, attestation]))`. Add the hex signature as `signature`. Canonicalization uses the local judge.digest implementation. Obtain the raw hex public key and plan pin through a trusted channel independent of results.
5. In an approved data directory run the following command using the trusted script path.

```sh
python3 -B "$DOCTOR/scripts/doctor.py" evaluate pairs.json --pin "$PIN" \
  --review-key "$PUBLIC_KEY_HEX" --artifacts "$REVIEW_DIRECTORY"
```

See [the disposable test fixture](../tests/test_evidence.py) for exact serialization. The test generates its own key and does not constitute real independent review. Authentication can detect changed bytes or a wrong key. It cannot prove the signer was honest, independently assigned task families or kept the challenge set hidden. Preserve external custody and audit records.

## Replay

The first pin covers an explicit runtime list. The second covers routes and expected blocks. Freeze both before comparisons. Pass both to `scripts/bench.py` for eight routes, including cleanup and no activation. Pass only the runtime pin for the original six routes. Historical pins require their original checkout. The expected list must be reviewed separately from the routes. These tests check static containment and the negative trigger only. They do not measure host activation, savings or answer quality.

`python3 -B scripts/bench.py --release` hashes every file listed in [the release inventory](../benchmarks/release.json), including the inventory itself. Compare this list with the Git tree before publication. Research edits change release integrity without changing the runtime pin. Neither digest is an authentication mechanism.
