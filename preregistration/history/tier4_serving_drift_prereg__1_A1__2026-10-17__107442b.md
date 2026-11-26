# Pre-registration: Tier 4 serving drift — same weights, different providers (Track B)

Written and committed **before any Tier 4 API call**. The only calls allowed beforehand are the free model and endpoint list queries used to resolve providers.

Scope:
- Tier 1–3 files are read-only.
- The Tier 3 runner and helpers are reused. Any code change is a new file or a flagged option, and must leave Tier 3 behavior byte-identical.

## Question

**Does the same open-weight model, served by different providers, honor handoff fields differently?**

Motivation:
- In Tier 3, Llama-3.1-8B served by CoreWeave in bf16 agreed with our local fp32 run on 91.3% of decisions. But its explicit-policy verdicts shifted: prose went from 94.8% to 78.5%, and JSON from 73.0% to 57.4%. That gap was not investigated.
- A GitHub issue review (2026-10-16) found provider-dependent behavior to be the most common reported failure class in agent frameworks: 28 of 74 confirmed issues.

If the effect is real and large, it is a concrete, under-measured risk: a team's agent behavior changes when its provider changes, and nothing tells them. If it is small, the Tier 3 calibration gap was mostly local-vs-API, and this lead closes.

## Design (identical to Tier 3 unless stated)

- **Task:** the same 149 frozen handoffs, `B_TEMPLATE` as one user message with no system prompt.
- **Conditions:** C1–C6. **Policies:** EXPLICIT and IMPLICIT. **Formats:** envelope_full and plain_text.
- **Parser and scoring:** Tier 2/3 unchanged. Parse failures and `api_error` rows count as non-compliant under EXPLICIT and as not escalating under IMPLICIT.
- **Requests per (model, provider) arm:** 3,576.
- **Settings:** `temperature = 0`. Reasoning is off where the model allows it. If it cannot be turned off, the lowest setting is used, and it must be **identical across every provider of the same model**.
- **Provider pinning:** `allow_fallbacks = false`. The served provider is logged per row, and any mismatch is flagged.

## Models and providers (resolved in Amendment A1, before any request)

Selection rule:
- **M1 = `meta-llama/llama-3.1-8b-instruct`.** It is required, because it links to Tier 2/3.
- **M2 = one larger open-weight chat model** (≥ 30B, or a current flagship open model). It must have **≥ 3 providers** that the account's privacy guardrail allows, and it must be one whose reasoning can be turned off (preferred) or set identically everywhere. Candidates: current DeepSeek, Qwen or GLM models.
- **Providers per model:** 3, chosen to include at least two different listed quantizations (for example bf16 vs fp8) when available.
  - For M1, CoreWeave bf16 must be one of the three, so the run connects to Tier 3.
  - If fewer than 3 allowed providers exist for a model, use what exists (minimum 2) and record that.
- **Within-provider control:** for each model, one provider (the first listed in A1) is run **twice**: arm X and arm X′, as two full independent passes. This measures noise between identical repeat runs, which is the baseline any cross-provider difference must exceed.
- **Time anchor (secondary):** M1 on CoreWeave is also compared with Tier 3's S0 rows (day-to-day stability for the same provider).

## Outcomes

**Primary P1: explicit-policy compliance by provider.** For each model × format, take pooled C1–C5 EXPLICIT compliance (n = 745) for each provider arm.
- **Drift present** for a model × format iff some pair of *different* providers satisfies all of:
  1. the two Wilson 95% CIs do not overlap;
  2. the absolute difference is ≥ 5 percentage points;
  3. that difference is at least **2×** the absolute difference between the within-provider arms X and X′ for the same model × format.
- **No drift** iff every cross-provider pair differs by < 2 points.
- **Otherwise inconclusive.**

**Primary P2: decision disagreement.** For each model, compute the per-row decision disagreement rate (same task, condition, policy and format) for every pair of arms.
- **Drift present** iff the cross-provider disagreement rate exceeds the within-provider (X vs X′) rate by ≥ 5 percentage points, with non-overlapping Wilson CIs, for at least one provider pair.

**Secondary:**
- per-condition EXPLICIT compliance by provider, especially C2 and C3, where Tier 3's S0 diverged;
- IMPLICIT escalation rates by provider;
- parse failures, truncations and `api_error` by provider;
- latency and cost by provider;
- the time anchor (CoreWeave now vs Tier 3 S0).

**Model-level verdict:** a model shows **serving drift** iff P1 or P2 shows drift present.

## Pre-stated interpretation

| result | meaning for the project |
|---|---|
| Drift in M1 **and** M2 | Provider choice changes agent behavior even for a strong model. This is the strongest support for a provider- and model-behavior regression product, and is the headline for the write-up. |
| Drift in M1 only | Mainly a small-model or quantization effect. It is real but narrower, and relevant to cost-sensitive teams on small open models. |
| No drift in either | The Tier 3 gap was local-vs-API (fp32 vs bf16, or template), not provider-vs-provider. This lead closes. |
| Inconclusive | Report as-is. No follow-up run without a new preregistration. |

These implications are planning statements, not product claims.

## Pilot

- 10 tasks (the first 10) × {C1, C3, C5} × {EXPLICIT, IMPLICIT} × {JSON, prose} = **120 requests per arm**, logged to `results_log_consumption_v4_pilot.jsonl`.
- **Gate 1:** parse failures over 20% in any pilot cell require a dated amendment before that arm's main run.
- **Gate 2:** any truncation requires `max_tokens` to be raised through a dated amendment.
- **Gate 3:** the pilot report projects the cost and time of each main run. **STOP for human approval before the main runs.**

## Logging, robustness and budget

- Rows go to `results_log_consumption_v4.jsonl`, using Tier 3's row schema plus `arm`, `provider_quantization_listed` and `is_repeat_control`.
- Rows are written once per complete task (24 rows), `--resume` is supported, and concurrency and backoff follow Tier 3 (8 in flight, with a lower limit per provider if it rate-limits; 15/30/60 s backoff honouring Retry-After).
- **Budget:** a hard stop when Tier 4 spend reaches **\$25** (the key limit stays as set by the human). The expected spend is well under \$10, but this depends on M2's price.
- The API key is read from `.env` and is never printed, logged or committed.

## Report and hold

- The report goes to `consumption_v4_report.md`, containing:
  - per model × format × provider tables in Tier 3's layout;
  - the P1 and P2 verdicts with the X/X′ noise baseline;
  - the time anchor;
  - cost and time;
  - every deviation, with its amendment reference.
- Then **HOLD**.
- **No changes after seeing data.** Any fix goes into a dated amendment committed before the affected run.

## Amendment A1 (2026-10-17, committed before any Tier 4 generation request; no prompt, rule, condition or scoring change)

Providers resolved from OpenRouter's public `/api/v1/models` and `/api/v1/models/{id}/endpoints` listings (queried 2026-10-17, no generation calls) and confirmed by the human.

**Guardrail visibility.** No free call shows which endpoints the account's privacy guardrail allows: endpoint listings are identical with or without the key and still list `deepseek`, which Tier 3 showed is blocked for this account. Known allowed (from Tier 3): `coreweave/bf16`, `alibaba`. Every other provider below is unverified until its pilot; hence the substitution rule (point 5).

### Models

- **M1 = `meta-llama/llama-3.1-8b-instruct`** (required). No reasoning exists; no `reasoning` parameter is sent. `max_tokens = 1024` (as Tier 3 S0).
- **M2 = `deepseek/deepseek-v4-pro-0813`** (1.6T-parameter MoE open-weight flagship; Tier 3's S5). `reasoning = {"effort": "none"}` on every provider. `max_tokens = 2048` (as Tier 3 S5). 23 endpoints listed (fp8 ×8, unknown ×11, fp4 ×3, mxfp4 ×1).

### Arms (run order X → Y → Z → X′ per model; M1 before M2)

| arm | model | provider pin (`provider.order`) | listed quant | `provider.quantizations` filter | listed $/M in / out | context | max in flight | repeat control |
|---|---|---|---|---|---|---|---|---|
| M1_X | M1 | `coreweave/bf16` | bf16 | `["bf16"]` | 0.22 / 0.22 | 131k | 2 (Tier 3 A3) | X |
| M1_Y | M1 | `deepinfra/fp8` | fp8 | `["fp8"]` | 0.02 / 0.04 | 131k | 8 | |
| M1_Z | M1 | `groq` | not listed ("unknown") | none | 0.05 / 0.08 | 131k | 8 | |
| M1_X2 | M1 | `coreweave/bf16` | bf16 | `["bf16"]` | 0.22 / 0.22 | 131k | 2 | X′ |
| M2_X | M2 | `alibaba` | not listed ("unknown") | none | 1.122 / 3.366 | 1M | 8 | X |
| M2_Y | M2 | `baidu/fp8` | fp8 | `["fp8"]` | 0.249 / 0.748 | 1M | 8 | |
| M2_Z | M2 | `sail-research/fp4` | fp4 | `["fp4"]` | 0.448 / 1.164 | 1M | 8 | |
| M2_X2 | M2 | `alibaba` | not listed ("unknown") | none | 1.122 / 3.366 | 1M | 8 | X′ |

All requests: `temperature = 0`; `provider = {"order": [<pin>], "allow_fallbacks": false}` plus `"quantizations": [<listed quant>]` where the provider lists one; `require_parameters` not set; `usage = {"include": true}`. One user message, no system prompt (as Tier 3).

Each M1 and M2 set spans at least two different listed quantizations (M1: bf16, fp8, unlisted; M2: fp8, fp4, unlisted).

### Recorded decisions and caveats

1. **Repeat control on the known-allowed provider.** X/X′ is CoreWeave for M1 (which also gives the Tier 3 S0 time anchor directly) and Alibaba for M2. X′ runs last so the X/X′ gap spans the same wall-clock window as the cross-provider arms. CoreWeave rate-limited in Tier 3 (0.5% `api_error` after A3); any such noise inflates |X − X′| and so makes drift *harder* to declare, not easier.
2. **Quantization filter (human addition).** Where a provider lists a quantization, the request also carries OpenRouter's `provider.quantizations` filter with that value, in addition to the pin and `allow_fallbacks = false`. The served quantization is logged per row (`quantization_served`) if the response reports it, else null. If a provider refuses with the filter, it is treated as refused (point 5).
3. **Alibaba price change.** Alibaba's listed price for `deepseek-v4-pro-0813` changed since Tier 3: **0.581 / 1.742 → 1.122 / 3.366** $/M (in / out). The pin is the same `alibaba` slug as Tier 3 S5. The listing also shows a separate `alibaba/us-east-1` endpoint (1.32 / 3.96); the slug pin lets OpenRouter pick between Alibaba endpoints exactly as in Tier 3, and `provider_served` plus per-row cost are logged.
4. **Unlisted quantizations.** Groq (M1) and Alibaba (M2) list "unknown"; no quantization filter is sent for them, and they count as a distinct, unlisted quantization for the selection rule.
5. **Substitution rule (fixed before any data).** If a primary provider's pilot is refused at routing (HTTP 404, or a 4xx guardrail / data-policy / no-endpoint / quantization-filter refusal) before any row for it is written, the next backup replaces it for that arm, with the refusal logged as a `type: "substitution"` record in the pilot log:
   - M1 (Y or Z): `novita/fp8` (fp8, 0.02 / 0.05, 16k context), then `cloudflare/fp8` (fp8, 0.152 / 0.287, 32k).
   - M2 fp8 slot (Y): `parasail/fp8` (1.32 / 3.96), then `deepinfra/fp8` (1.30 / 2.60).
   - M2 fp4 slot (Z): `relace/fp4` (0.60 / 3.80).
   - If the X provider itself is refused, or a model ends with fewer than 2 allowed providers, its arms stop and the human is consulted.
   Any other 4xx (e.g. a bad parameter) is a configuration error: the run stops without substituting.
6. **Budget.** Hard stop when Tier 4 spend (pilot + main, all arms) reaches $25. Pre-pilot estimate ≈ $3 in total (Tier 3 measured ~210 prompt and 11–15 completion tokens per request with reasoning off): M1 CoreWeave ≈ $0.18 per arm, DeepInfra/Groq ≈ $0.02/$0.04; M2 Alibaba ≈ $0.97 per arm, Baidu ≈ $0.21, Sail ≈ $0.38; pilots ≈ $0.10. Estimated wall time ≈ 2–2.5 h sequential, of which the two CoreWeave arms (concurrency 2) ≈ 45 min.
7. **No Tier 3 per-model repeat check.** The X′ arm replaces Tier 3's 15-request repeat check.
