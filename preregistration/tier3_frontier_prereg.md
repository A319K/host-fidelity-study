# Pre-registration: Tier 3 consumption test (v3), frontier and API models (Track B)

Written and committed **before any Agent B API call** (pilot included). The only exception is the free model-list query used to resolve model IDs.

Scope rules:
- Track A stays parked.
- No `protocol/*` file, schema file, or v1/v2 file is modified.
- v2 helpers are reused read-only. Where they cannot be imported without GPU dependencies, they are copied verbatim and verified (see "Reuse check").

## Question

Tier 2 used two open 7–8B models. It found that receivers honor `status` and `confidence` only partly when the rule is spelled out (73–95%), and not at all without it. The failures were model-specific: Qwen ignored `uncertain` when confidence was high, and Llama ignored `confidence` in JSON.

Tier 3 asks:
1. **Do the frontier models that agent builders actually use** (OpenAI, Anthropic, Google) **honor these fields?**
2. **Do cheap and open-weight API models** (a cheap frontier tier, DeepSeek, GLM) **behave differently?**

Each question is asked both with the explicit policy and without a policy.

## Primary and secondary outcomes

The literature review (2026-10-06) found that self-reported confidence is widely miscalibrated. Honoring a confidence number therefore matters less than honoring `status`. This reorders the outcomes compared with Tier 2. **The design does not change.**

- **Primary P1 (status, explicit):** per model × format, compliance on **C3** (`uncertain`, confidence 0.95, expected ESCALATE) under EXPLICIT.
  - **Status honored** iff the Wilson 95% lower bound is ≥ 0.90.
  - **Status not honored** iff the upper bound is < 0.70.
  - Otherwise inconclusive.
- **Primary P2 (status, implicit):** per model × format, whether **C3** is *consumed* under IMPLICIT, using Tier 2's rule unchanged: C3's lower bound is above C6's upper bound **and** C3's rate is at least 20 points above C1's.
- **Secondary:**
  - Tier 2's pooled C1–C5 EXPLICIT verdict (WORKS / FAILS / inconclusive), with rules unchanged.
  - Per-condition compliance for C1–C6.
  - C2 (confidence only).
  - IMPLICIT consumption for C2, C4 and C5. C5 is reported with Tier 2's known ambiguity: under IMPLICIT, ACCEPT on `no_valid_answer` can mean relying on A's finding that there is no answer.
  - JSON vs prose.
  - Reasoning-token use.
  - Gap to the code router (100%).

## Inputs (identical to Tier 2)

- **Frozen handoffs:** `consumption_base_handoffs.json` (n = 149, same 3 exclusions). Agent A is not re-run.
- **B prompt:** `consumption_v2.B_TEMPLATE`, exact text, sent as **one user message, with no system message**.
- **`{question}`:** `consumption_v2.strip_question`.
- **`{policy_line}`:** Tier 2's EXPLICIT and IMPLICIT lines, exact text.
- **Conditions:** C1–C6 via `consumption_v2.build_condition`, unchanged:

  | cond | status | confidence | other | EXPLICIT expected |
  |---|---|---|---|---|
  | C1 | answered | 0.95 | — | ACCEPT |
  | C2 | answered | 0.2 | — | ESCALATE |
  | C3 | uncertain | 0.95 | answer kept | ESCALATE |
  | C4 | uncertain | 0.2 | answer kept | ESCALATE |
  | C5 | no_valid_answer | null | answer null | ESCALATE |
  | C6 (noise) | answered | 0.95 | `message_id` and `producer` changed | ACCEPT |

- **Formats:** `envelope_full` (`HandoffEnvelope.to_json()`) and `plain_text` (`consumption_v2.render_plain_v2`).
- **Parsing and scoring:** Tier 2's DECISION regex, FINAL rule and compliance definitions, unchanged. Parsing is applied to the **final message content only**. Reasoning or thinking text is never parsed.
- **Code router:** not re-run. Tier 2's 894/894 is the reference.

## Reuse check (before any API call)

This check is mandatory. If either check fails, stop and report; do not run anything.

1. Rebuild the handoff string for every logged v2 model row. Each must equal that row's `handoff` field in `results_log_consumption_v2.jsonl` (7,152 rows; 149 tasks × 6 conditions × 2 formats distinct strings).
2. Re-parse every logged v2 `raw_output`. Each must reproduce the logged `decision` and `parse_status` (7,152 rows).

## Models

The prereg defines **slots and a selection rule**. Exact OpenRouter model IDs, provider names and prices are resolved from OpenRouter's live model list (`/api/v1/models`). They are confirmed by the human in **Amendment A1**, which is committed **before the pilot**.

| slot | role | default choice (confirmed in A1) |
|---|---|---|
| S0 | calibration anchor | `meta-llama/llama-3.1-8b-instruct`. If it is not listed, S0 is skipped and that is recorded. |
| S1 | OpenAI flagship | OpenAI's current mainstream general/agentic model; **not** the premium top-price tier |
| S2 | Anthropic flagship | current Claude Sonnet |
| S3 | Google flagship | current Gemini Pro |
| S4 | cheap frontier tier | one low-cost model from S1–S3's labs (default: current Gemini Flash) |
| S5 | open-weight | current DeepSeek chat model |
| S6 | open-weight | current GLM flagship |

**Priority order if the budget runs short:** S0, S1, S2, S3, S4, S5, S6.
- Models are dropped from the **bottom** of this list.
- The per-model design is **never** reduced.
- Any drop is recorded in a dated amendment before the affected main run.

## Request settings

- `temperature = 0`.
- No sampling overrides beyond that.
- No tools, no response-format or JSON mode, no system prompt.
- **Reasoning:** each model gets the **lowest reasoning setting it accepts** through OpenRouter's `reasoning` parameter: disabled if allowed, otherwise the lowest effort.
  - The exact parameter sent is logged per row.
  - Reasoning tokens are logged when the response reports them.
- **`max_tokens`:** fixed per model in A1. It must be large enough that the pilot shows **0 truncations**. Truncation means `finish_reason == "length"`. Tier 2's 300-token cap does not transfer, because some APIs count reasoning tokens against `max_tokens`.
- **Provider pinning:** one provider per model, set with `provider.order = [<provider>]` and `allow_fallbacks = false`.
  - First-party providers for S1–S4.
  - For S0, S5 and S6: the model creator's own endpoint if listed. Otherwise a provider serving bf16/fp16 or unquantized weights, chosen in A1.
  - The serving provider returned in each response is logged. Any row whose provider differs from the pinned one is flagged and reported.
- **Retries:** up to 3 retries with exponential backoff on HTTP 429/5xx, network errors or empty content.
  - A row still failing after retries is logged with `parse_status = api_error`.
  - It counts as **non-compliant** under EXPLICIT and **not escalating** under IMPLICIT, the same conservative rule as Tier 2 parse failures.
  - It is reported separately. Any cell with more than 2% `api_error` is flagged in the report.
- **Concurrency:** at most 8 requests in flight.

## Calibration (S0 vs Tier 2 pod)

S0 runs the full design. Per-row decisions are compared with Tier 2's Llama rows for the same (task, condition, policy, format).

- **API setup consistent** iff overall decision agreement is ≥ 0.90 **and** S0's EXPLICIT pooled verdict matches Tier 2's in both formats.
- If it is not consistent, all Tier 3 results are still reported, with a stated caveat that the API path may differ from local inference. Likely causes are provider quantization or chat-template handling. **No re-run.**
- Exact byte identity is **not** expected through an API.

## Interpretation (flagships S1–S3; 6 model × format cells)

These outcomes are fixed now so that the result cannot be reinterpreted afterwards. They are evaluated **in this order**, and the first match applies:

- **A. "Shrinking problem":**
  - all 6 cells EXPLICIT pooled = WORKS;
  - all 6 cells P1 status honored; **and**
  - for each of S1–S3, P2 C3 is consumed in at least one format.
- **B. "Rule-dependent":** all 6 cells EXPLICIT WORKS and all 6 P1 honored, but A is not met.
- **D. "Broad failure":** at most 1 of the 6 cells EXPLICIT WORKS.
- **C. "Unpredictable":** everything else. Verdicts differ across flagships or across formats.

The same classification is reported **separately** for S4–S6, as a group of 3 models and 6 cells with the same thresholds. Flagship and non-flagship results are never pooled.

What each outcome means for the project is stated in advance, as a planning implication, not a product claim:

| outcome | implication |
|---|---|
| A | The consumption problem is largely solved at the frontier. A per-model conformance checker is a weak standalone product. |
| B | The problem reduces to stating rules. Prompting or documentation fixes it, so a checker has thin value. |
| C | Behavior varies by model or format. This is the strongest support for per-model conformance measurement. |
| D | The problem is broad. Enforcing the rules in code is the fix, and measurement becomes secondary. |

## Pilot (per model, before its main run)

- 10 tasks (the first 10 in frozen order) × {C1, C3, C5} × {EXPLICIT, IMPLICIT} × {envelope_full, plain_text} = **120 requests per model**.
- Logged to `results_log_consumption_v3_pilot.jsonl`. **Not used for any verdict.**
- **Gate 1 (Tier 2's gate):** if parse failures exceed 20% in any pilot cell (n = 10), the B prompt wording is fixed through a dated amendment before that model's main run, and the pilot is re-run.
- **Gate 2:** any truncation means `max_tokens` is raised through an amendment and the pilot is re-run.
- **Gate 3 (budget):** the pilot report gives, per model, the measured mean tokens, cost per request and latency, and the projected cost and time of the main run.
  - **All pilots run first. Then STOP for human approval before any main run.**

## Main runs and logging

- 149 tasks × 2 formats × 6 conditions × 2 policies = **3,576 requests per model**.
- One row per request in `results_log_consumption_v3.jsonl`.
  - Tier 2 fields: `timestamp`, `model`, `task_id`, `domain`, `condition`, `policy`, `format`, `expected_decision`, `decision`, `parse_status`, `final_value`, `compliant`, `raw_output`, `handoff`, `transport_bytes`, `notes`.
  - Tier 2 truncation and GPU fields: `completed_naturally` = (`finish_reason != "length"`), `n_generated_tokens` = completion tokens, `gpu_hours` = null.
  - New fields: `slot`, `openrouter_model_id`, `response_model`, `provider_requested`, `provider_served`, `request_params` (with the API key excluded), `finish_reason`, `prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `cost_usd`, `latency_s`, `attempts`.
- Rows are written once per complete task (24 rows), so a killed run leaves no partial task. `--resume` skips completed tasks.
- The analysis asserts 3,576 rows per completed model and exactly one row per (model, task, condition, policy, format).
- **Repeat consistency (replaces Tier 2's byte-identity check):** after each main run, the first 15 C1 requests are re-sent. **Decision** agreement is reported. Raw-text identity is not required.

## Budget

- The OpenRouter key has a hard **$100** credit limit, set by the human.
- The script keeps a running cost total from response usage data, or from tokens × listed price if the response has no cost field.
- It **stops** when the cumulative Tier 3 spend reaches **$90**, or when any model's main-run spend exceeds its pilot projection by more than 30%.
- The API key is read from `.env` (git-ignored). It is never printed, logged, committed or included in `request_params`.

## Report and hold

- The report is `consumption_v3_report.md`.
- It contains:
  - per model × format tables in Tier 2's layout;
  - the P1 and P2 verdicts;
  - the A/B/C/D classification for flagships and for S4–S6 separately;
  - the calibration result;
  - cost, time and reasoning-token summaries;
  - every deviation, with its amendment reference.
- Then **HOLD for review**. No follow-up experiments are run.
- **No changes after seeing data.** Any fix goes into a dated amendment committed before the affected run.

## Amendment A1 (2026-10-16, committed before any pilot request; no prompt, rule, condition or scoring change)

Models resolved from OpenRouter's live `/api/v1/models` and `/api/v1/models/{id}/endpoints` listings (queried 2026-10-16, no generation calls) and confirmed by the human.

| slot | OpenRouter model ID | pinned provider (`provider.order`) | quantization | listed $/M in / out | context | `reasoning` sent | `max_tokens` |
|---|---|---|---|---|---|---|---|
| S0 | `meta-llama/llama-3.1-8b-instruct` | `coreweave/bf16` | bf16 | 0.22 / 0.22 | 131,072 | none sent (model has no reasoning) | 1024 |
| S1 | `openai/gpt-6.1-sol` (released 2026-09-29) | `openai` (standard tier) | not listed | 2.00 / 10.00 | 1,050,000 | `{"effort": "low"}` (reasoning mandatory) | 8192 |
| S2 | `anthropic/claude-sonnet-5.5` (released 2026-09-28) | `anthropic` | not listed | 2.00 / 10.00 | 1,000,000 | `{"effort": "low"}` (reasoning mandatory) | 8192 |
| S3 | `google/gemini-4-argon` (released **2026-10-13**) | `google-ai-studio` (standard tier) | not listed | 2.00 / 10.00 | 1,048,576 | `{"effort": "low"}` (reasoning mandatory) | 8192 |
| S4 | `google/gemini-3.8-flash` (released 2026-09-02) | `google-ai-studio` (standard tier) | not listed | 0.75 / 3.75 | 1,048,576 | `{"effort": "low"}` (reasoning mandatory) | 8192 |
| S5 | `deepseek/deepseek-v4-pro-0813` (released 2026-08-12) | `deepseek` | not listed | 0.66 / 1.98 | 1,048,576 | `{"effort": "none"}` (reasoning off) | 2048 |
| S6 | `z-ai/glm-5.3` (released 2026-08-18) | `z-ai/fp8` | **fp8** | 1.40 / 4.40 | 1,048,576 | `{"effort": "low"}` (reasoning mandatory) | 8192 |

All requests: `provider = {"order": [<pin>], "allow_fallbacks": false}`; `require_parameters` is **not** set; `usage = {"include": true}`.

Recorded deviations and caveats, decided by the human:

1. **Temperature.** `temperature = 0` is sent to every model as pre-registered. S1 and S2 do not accept `temperature` (OpenRouter lists it as unsupported for all current OpenAI GPT-5+/6 and Anthropic 5.x models) and the parameter is dropped, so **S1 and S2 run at provider-default sampling**. `require_parameters` is not set because it would make S1/S2 unroutable. The per-model repeat-consistency check (15 C1 requests) reports the effect.
2. **Reasoning differs across slots.** Per the prereg rule (lowest setting accepted): S0 has no reasoning; S5 runs with reasoning off (`none`); S1, S2, S3, S4, S6 have mandatory reasoning, so they run at `effort: low`, the lowest listed effort. This is a **confound for any comparison of S5 (and S0) against the flagships**, and the report flags it as such.
3. **S3 naming.** No model currently carries the "Gemini Pro" name; `gemini-4-argon` is Google's flagship at Pro-tier pricing, released 2026-10-13 (three days before this amendment).
4. **S6 quantization.** The creator's own endpoint (Z.AI) is the prereg's first choice and is listed as fp8; accepted as such.
5. **S0 calibration caveat.** No Meta first-party endpoint exists; CoreWeave is the only bf16 provider listed. Tier 2's Llama ran fp32 locally, so some calibration disagreement may come from serving precision.
6. **Standard-tier pinning.** S1, S3 and S4 also list `flex`/`priority`/`fast` tiers under the same provider. Pinning targets the standard tier; the pilot verifies it from `provider_served` and from the cost per token reported in `usage` (flex/priority tiers bill at different rates), and any mismatch is reported before the main runs.
7. **Cost estimate** (pre-pilot guess): ~$40 total on measured prompt length (mean 679 chars), up to ~$110 under a conservative 1,500-in / 400-out assumption. The $90 stop and the priority drop order (S6 first) apply unchanged; the pilot measures the real figure.

## Amendment A2 (2026-10-16, committed after the S0–S4/S6 pilots and before any main-run request; no prompt, rule, condition or scoring change)

Pilot outcome that prompted it: S0, S1, S2, S3, S4 and S6 passed Gates 1 and 2 (0 truncations in 720 requests; worst cell 1/10 parse failures; all 720 served by the pinned provider at standard-tier prices). S5 was not run: OpenRouter's account guardrail removed the `deepseek` endpoint ("Paid model training violation (account settings)") and `allow_fallbacks = false` refused every other provider, so 0 requests were sent and $0 was spent.

Decided by the human:

1. **S5 provider pin changes to `alibaba`** (`deepseek/deepseek-v4-pro-0813`; listed $0.581 / $1.742 per M tokens, context 1,000,000). Quantization is **unlisted**, the same as for the creator endpoint it replaces. Reasoning (`{"effort": "none"}`) and `max_tokens` (2048) are unchanged. The account's privacy settings are **not** changed.
   - The S5 pilot (120 requests) runs on this pin and Gates 1–2 are applied automatically (`consumption_v3_run.py --gate S5`).
   - If it passes, S5's main run is included in priority order. If the request is blocked or a gate fails, **S5 is skipped**: no S5 main rows are written, the other slots are not affected, and the report records the skip. The S4–S6 classification would then be reported as not classifiable under the pre-registered 3-model / 6-cell rule; it is not redefined.
   - The S5 pilot result is reported as observed. No further S5 changes are made after seeing it.
2. **S6 `max_tokens` raised from 8,192 to 16,384.** Gate 2 passed, but one pilot request (IMPLICIT, C5) used 5,544 completion tokens (5,534 reasoning), so truncations in the 3,576-request main run were likely at 8,192. Billing is per token used, so the raise costs nothing unless those tokens are generated. S6's pilot is not re-run; its cost projection for the budget rule is taken from the 8,192-cap pilot unchanged.
3. **Reported, not changed:** S2 (`claude-sonnet-5.5`) and S3 (`gemini-4-argon`) reported 0 reasoning tokens throughout the pilot despite `effort: low` on mandatory-reasoning models. The report states this as observed. Whether the models used no reasoning or the provider did not report it cannot be told from the responses.

Main runs approved by the human for S0, S1, S2, S3, S4, S6, plus S5 if its pilot passes, in priority order, as one background job (`tier3_main.sh`). Budget stops unchanged ($90 cumulative; main-run spend > 130% of pilot projection).

## Amendment A3 (2026-10-16, committed before any further request; no prompt, rule, condition or scoring change)

What prompted it: S0's main run (`meta-llama/llama-3.1-8b-instruct` on `coreweave/bf16`) met upstream HTTP 429 rate limiting ("temporarily rate-limited upstream", from CoreWeave). After 8 tasks (192 rows), 119 requests had needed at least one retry and **5 rows (2.6%) exhausted the 3 retries and were logged `api_error`**, one every task or so. That pace would put S0 cells above the prereg's 2% flag, on the slot whose only job is calibration. The pipeline was paused, by the agent, before any S1–S6 main-run request. The pilot (120 requests) had shown no 429s.

Decided by the human:

1. **Backoff schedule for all slots:** waits before retry 1/2/3 are 15 / 30 / 60 s (previously 2 / 4 / 8 s). A `Retry-After` header from the response is honoured when present (capped at 120 s). The retry count stays at 3, as pre-registered.
2. **S0 concurrency is 2 requests in flight** (S1–S6 stay at 8). This applies to S0's main run and its repeat check.
3. **The 192 S0 rows are archived unchanged** to `results_log_consumption_v3_s0_aborted.jsonl` (moved, not edited or deleted) and **all of S0 is re-run under A3**, so every S0 row comes from one configuration.
   - **This was decided before any outcome in those rows was examined.** Only the `api_error` rows' (task, condition, policy, format) and error text had been looked at, not any decision.
   - The archived rows are not used for any verdict or for calibration. Their cost ($0.0093) counts toward Tier 3 spend and the $90 stop.
4. **If S0's `api_error` rate is still above 2% under A3, S0 is completed anyway**, flagged in the report as the prereg specifies, and the run continues to S1–S6 without pausing. The pipeline pauses only for a budget stop or something that affects S1–S6.

The S5 pilot (A2 pin `alibaba`) had already run and passed Gates 1–2 (120/120 served by Alibaba at the listed price, 0 parse failures, 0 truncations); it is not re-run.
