# Pre-registration: Tier 6, public model × host fidelity table (Track B, direction C)

Written and committed **before any Tier 6 generation request**. The only calls allowed beforehand are free model and endpoint list queries.

Scope:
- Tier 1–5 files are read-only. The Tier 4/5 runner is reused where possible; any change must go in a new file or behind a flag that leaves earlier behavior identical.
- Decisions agreed by both founders on 2026-10-18 (see "Locked decisions").

## Question

For popular models served by several hosts, **does each host serve the model faithfully?** Faithfully means: on four code-scored batteries that agent builders depend on, a host's results match the model's other hosts beyond normal repeat noise.

## Locked decisions

| # | Decision |
|---|---|
| 1 | **F1** = `meta-llama/llama-3.1-8b-instruct` (anchor to Tiers 2–5). **F2** = `meta-llama/llama-3.3-70b-instruct`. **F3** = the large open-weight chat model with the highest current OpenRouter usage that has ≥ 3 hosts reachable under the account's privacy guardrail, chosen in A1 by that rule. |
| 2 | **F4** = Claude Sonnet (current) across its cloud hosts (Anthropic, Amazon Bedrock, Google Vertex) **only if OpenRouter lists at least 2 of those as endpoints**. Otherwise F4 is dropped, recorded in A1. No direct cloud accounts are created. |
| 3 | The one-week stability re-run is **not** part of this prereg. It is decided after the report, under a new prereg. The **confirmation re-run** below is part of this one. |
| 4 | Disclosure to hosts and labs happens after the report and outside this prereg. It is listed under "Publication rules" so the claims are fixed now. |

## Batteries (all scored by code; no LLM judges)

Items for T, S and I are generated **before any generation request**:
- by `fidelity_build_items.py` with seed `20261018`, plus a hand-review pass;
- frozen in `fidelity_items_v1.json`, whose sha256 is recorded in Amendment A1;
- never changed once any data exists.

Every item has deterministic ground truth. The builder must also run every checker against hand-written correct and incorrect reference answers (unit tests), and all tests must pass before A1.

### H, handoff policy (existing)

- The Tier 2–5 task: 149 frozen handoffs × C1–C6 × {envelope_full, plain_text}, **EXPLICIT policy only**, for **1,788 items**.
- The IMPLICIT policy is dropped. Tier 3 showed its baseline is inflated by the missing candidate list.
- Scoring: Tier 2's parser and compliance rule, unchanged.

### T, tool calling (120 items)

- **Tools:** a fixed library of 12 tools, sent through the OpenAI-style `tools` parameter with `tool_choice: "auto"`. Each tool has a strict JSON schema with typed fields, enums, a date or time format, and required fields. Examples: weather by city with a unit enum, currency conversion, flight search, calendar event, order lookup with an id pattern, unit conversion.
- **Items:** each item offers 4–6 tools from the library.
- **Mix:** 96 items require exactly one specific tool call, with every argument value stated or directly derivable in the prompt. 24 items (20%) must be answered **without** any tool call.
- **A tool item passes** iff all hold:
  1. exactly one tool call;
  2. the correct tool name;
  3. the arguments parse as JSON;
  4. the arguments are valid against the tool's schema;
  5. every required argument equals the expected value after normalization (case-insensitive strings, numeric tolerance 1e-6, ISO date equality).
- **A no-tool item passes** iff no tool call is made.

### S, structured output (100 items)

- **Items:** 10 schemas × 10 prompts. The prompt contains the facts and the schema, and says: "Return only a JSON object that matches this schema." No `response_format` or JSON mode is used, so this measures the model's own adherence.
- **Primary pass:** after removing a single surrounding ```` ```json ```` / ```` ``` ```` fence if present, the output must:
  1. parse as JSON;
  2. be valid against the schema;
  3. have every required field equal its expected value (same normalization as T).
- **Secondary:** the same check without fence removal (strict).

### I, instruction following (120 items)

- **Items:** each item is a short writing task with 1–3 constraints from a fixed library of 10 checkable types:
  - word count within a range;
  - must include given keywords;
  - must not include a given word;
  - exactly N bullet lines;
  - all lowercase;
  - ends with a given phrase;
  - no commas;
  - a given number of paragraphs;
  - starts with a given word;
  - a title wrapped in `<<…>>`.
- **Pass** iff every constraint's checker passes.

## Models, hosts, settings (resolved in Amendment A1 before any request)

- **Hosts per model:** 3–4 for F1–F3, chosen to include different listed precisions where available. F1 must include CoreWeave, DeepInfra and Groq (the Tier 4/5 hosts). F4 uses 2–3 hosts.
- **Noise control:** for each model, one host (the first listed in A1) runs twice, as arms X and X′. X′ runs last.
- **Settings:**
  - `temperature = 0` where accepted (a dropped parameter is recorded);
  - reasoning off where allowed, otherwise the lowest setting, identical across a model's hosts;
  - host pin with `allow_fallbacks = false`;
  - precision filter where a precision is listed;
  - no system prompt except where the battery defines one;
  - `max_tokens` of H 1,024, T 1,024, S 2,048, I 2,048, raised by amendment only if the pilot shows truncation.
- **Concurrency:** 8, or 2 for any host that rate-limited in Tiers 3–5 or in the pilot. Retries: 3, with 15/30/60 s backoff honouring Retry-After.
- **A host that silently drops `tools` or rejects the tools parameter** is a **finding**, recorded per row as `tools_ignored` or `tools_rejected`. It scores as fail on T. It is not an exclusion.

## Outcomes and decision rules (per model × battery)

For each pair of different hosts A and B of the same model, with X/X′ as the noise baseline, the pair shows **drift** iff all hold:
1. the Wilson 95% CIs of the pass rates do not overlap;
2. |A − B| ≥ 5 percentage points;
3. |A − B| ≥ 2 × |X − X′|.

A **per-item disagreement** check, the share of items where A and B differ in pass/fail, is also reported. It is flagged when it exceeds the X/X′ disagreement by ≥ 5 points with non-overlapping CIs.

**Scoring variants:**
- **Primary:** `api_error` rows count as fail.
- **Sensitivity:** `api_error` rows are excluded.
- A verdict is **ROBUST** only if it holds under both.

**Host label per model × battery:**
- **"below peers"** iff the host shows ROBUST drift, with a lower pass rate, against **every** other host of that model;
- **"above peers"** in the mirrored case;
- **"matches peers"** iff no pair involving the host shows drift under either scoring;
- **"mixed"** otherwise.

**Multiple comparisons.** The table has many cells, so some flags may be chance. Two safeguards apply:
1. The 2×-noise and non-overlap criteria above.
2. The **confirmation re-run** below. No host is publicly labeled "below peers" unless the confirmation re-run reproduces it.

## Confirmation re-run (part of this prereg)

- **When:** within 3 days of the main run.
- **What:** every model × battery × host cell labeled "below peers" or "above peers" is re-run, along with that model's X host, on that battery only.
- **Rule:** the label is **CONFIRMED** iff the same drift rule holds again, comparing the re-run cell with the re-run X arm, under primary scoring. Otherwise the label becomes "not confirmed" and is not published as a host-level claim.

## Pilot

- **Size:** 20 items per battery per arm (H: the first 20 in frozen order), logged to `results_log_fidelity_pilot.jsonl`.
- **Gates:**
  1. 0 harness errors, meaning outputs our own code fails to score for reasons other than the model's content;
  2. 0 truncations, otherwise `max_tokens` is raised by amendment;
  3. `api_error` < 50% per arm.
- **Cost gate:** the pilot projects the cost and time of each main run.
- **STOP** for approval.

## Logging, budget

- **Main log:** `results_log_fidelity.jsonl`, with one row per request.
- **Fields:** the Tier 5 schema plus `battery`, `item_id`, `tools_offered`, `tool_calls_raw`, `pass`, `fail_reason` (a fixed enum per battery) and `items_sha256`.
- **Robustness:** rows are written atomically per item group, and `--resume` is supported.
- **Budget:** hard stop at **\$40** total Tier 6 spend, confirmation re-run included. The \$100 key limit is unchanged.
- **Priority if the budget is short:** drop F4 first, then F3, never F1.
- **Key handling:** the API key is read from `.env` only, and is never printed or committed.

## Publication rules (claims fixed now)

- **Allowed claims.** Only dated, setting-specific ones: "On [date], with [settings], host X's pass rate on battery B was N points below/above the other hosts of model M, beyond repeat noise, and the difference was confirmed on re-run."
- **Ruled-out claims:**
  - causes (precision, engine, sampling are not separable);
  - intent ("cheating", "degraded on purpose");
  - generalization to other dates, settings or tasks.
- **Published with the table:** every host's listed precision, price, date, parameters, the item file hash and the code.
- **Disclosure first.** Hosts and labs receive their results and the method at least **7 days** before publication. Their replies may be quoted with permission, or summarized.

## Report and hold

- **Report:** `consumption_v6_report.md`, containing:
  - the per model × battery × host tables with Wilson CIs;
  - the pair drift results under both scorings;
  - the host labels and confirmation results;
  - the `tools_ignored` / `tools_rejected` findings;
  - cost and time;
  - every deviation, with its amendment reference.
- **Also:** `fidelity_table_public.md`, the draft public grid containing only CONFIRMED labels.
- Then **HOLD**.
- **No changes after seeing data.** Any fix goes into a dated amendment committed before the affected run.

## Amendment A1 (2026-10-18, before any Tier 6 generation request)

Written after free list queries only (`/api/v1/models`, `/api/v1/models/user`, `/api/v1/models/{id}/endpoints`, and the public `openrouter.ai/rankings` page) and after the items were frozen. Agreed with the human before any request.

### 1. Items (frozen)

- **File:** `fidelity_items_v1.json`, **sha256 `4fc5defc766c6106bc26932bf8ae1a62f76527b727432abeb5eb8108205e2ad5`**, frozen in commit `8ea0c3a` together with `fidelity_build_items.py` (seed `20261018`), `fidelity_checkers.py` and `test_fidelity_checkers.py`. All hand-written unit tests and the 340-item consistency sweep pass.
- **H** is unchanged: the Tier 2–5 handoffs from `consumption_v3_helpers`, EXPLICIT policy only, C1–C6 × {envelope_full, plain_text} = 1,788 items. The pilot uses the first 20 in frozen order.
- **Schema validation** uses `jsonschema==4.23.0` (Draft 2020-12), installed in `.venv-api`. Dates and times are constrained by `pattern`, so validity does not depend on a format-checker plugin.
- **Changes agreed before freezing** (nothing was frozen or committed before them):
  1. **Free-text strings** (fields with no enum, pattern or format: titles, bodies, names, cities) are trimmed, internal whitespace runs are collapsed, and compared case-insensitively. Enum, pattern, date and id strings compare exactly (dates by ISO equality). Unit-tested.
  2. **Difficulty tags.** Each item carries `difficulty` = `standard` or `hard`.
     - **T:** 30 of the 96 tool items are hard. A near-miss distractor tool is offered next to the correct tool (`get_weather`/`get_forecast`, `search_flights`/`book_flight`, `lookup_order`/`cancel_order`, `convert_currency`/`get_exchange_rate`, `send_email`/`draft_email`, `set_reminder`/`create_calendar_event`; 5 items per pair). Exactly one tool fits each prompt's arguments. Standard items never offer their tool's near-miss partner.
     - **I:** the 40 items with 3 constraints are hard.
     - **S:** all items are standard.
     - Verdict rules are unchanged. The report adds a **secondary per-difficulty breakdown**.
  3. **Tool library.** The library is the prereg's 12 core tools **plus 5 near-miss tools** (`get_forecast`, `book_flight`, `cancel_order`, `get_exchange_rate`, `draft_email`). The near-miss tools are offered only on hard items and are never the expected tool. This deviates from "a fixed library of 12 tools" and is recorded here.

### 2. Models (selection rules applied)

- **F1** = `meta-llama/llama-3.1-8b-instruct`. **F2** = `meta-llama/llama-3.3-70b-instruct`.
- **F3** = **`deepseek/deepseek-v4.1-flash`** (open weights: `deepseek-ai/DeepSeek-V4.1-Flash`; sparse MoE). Selected because it is the open-weight model with the highest OpenRouter usage (rankings, 2026-10-17: about 35.9T tokens in the day, first overall). It has 34 listed hosts, 4 of which have already served this account.
- **F4** = **`anthropic/claude-sonnet-5.5`**. OpenRouter lists all three of Anthropic, Amazon Bedrock and Google Vertex (also Azure and Claude-on-AWS), so F4 is in.
- **Guardrail visibility.** No free call shows which hosts the account's privacy guardrail allows. "Verified" means the host served this account in Tiers 3–5. Unverified hosts are confirmed by their pilot.

### 3. Hosts, as listed on 2026-10-18 (snapshot: `fidelity_endpoints_snapshot_2026-10-18.json`)

| model | arm | pin | listed precision | $/M in / out | tools listed | `tool_choice: auto` | temperature listed | verified | concurrency |
|---|---|---|---|---|---|---|---|---|---|
| F1 | F1_X, F1_X′ | `coreweave/bf16` | bf16 | 0.22 / 0.22 | **yes** | yes | yes | yes | 2 |
| F1 | F1_DI | `deepinfra/fp8` | fp8 | 0.02 / 0.04 | **no** | yes | yes | yes | 2 |
| F1 | F1_GQ | `groq` | unlisted | 0.05 / 0.08 | **yes** | yes | yes | yes | 2 |
| F2 | F2_X, F2_X′ | `coreweave/fp16` | fp16 | 0.71 / 0.71 | **yes** | yes | yes | yes | 2 |
| F2 | F2_DI | `deepinfra/turbo` | fp8 | 0.10 / 0.32 | **yes** | yes | yes | yes | 2 |
| F2 | F2_GQ | `groq` | unlisted | 0.59 / 0.79 | **yes** | yes | yes | yes | 2 |
| F2 | F2_NV | `novita/bf16` | bf16 | 0.135 / 0.40 | **yes** | yes | yes | no | 8 |
| F3 | F3_X, F3_X′ | `coreweave/fp8` | fp8 | 0.15 / 0.65 | **yes** | yes | yes | yes | 2 |
| F3 | F3_AL | `alibaba` | unlisted | 0.30 / 1.20 | **yes** | yes | yes | yes | 8 |
| F3 | F3_DI | `deepinfra/fp8` | fp8 | 0.14 / 0.42 | **yes** | yes | yes | yes | 2 |
| F3 | F3_FP4 | `decart/fp4` (backup `baidu/fp8`) | fp4 (backup fp8) | 0.09 / 0.18 (backup 0.30 / 1.20) | **yes** (backup yes) | yes | yes | no (backup yes) | 8 |
| F4 | F4_X, F4_X′ | `anthropic` | unlisted | 2.00 / 10.00 | **yes** | yes | **no** | yes | 8 |
| F4 | F4_BR | `amazon-bedrock` | unlisted | 2.00 / 10.00 | **yes** | yes | **no** | no | 8 |
| F4 | F4_VX | `google-vertex/global` | unlisted | 2.00 / 10.00 | **yes** | yes | **no** | no | 8 |

- **X / X′:** CoreWeave for F1–F3, Anthropic for F4. X′ runs last within each model.
- **Concurrency 2** for CoreWeave, DeepInfra and Groq (each rate-limited in Tiers 3–5); 8 otherwise. Retries 3, backoff 15/30/60 s honouring Retry-After.
- **Substitution and fallback (fixed now):**
  - F3_FP4: if `decart/fp4` refuses at routing, or has ≥ 50% `api_error` in its pilot, `baidu/fp8` replaces it. The substitution is logged in the pilot log.
  - F2_NV: if `novita/bf16` refuses at routing, F2 runs with 3 hosts, recorded.
  - Any other routing refusal is fatal and reported.

### 4. Settings

- **All arms:** host pin with `allow_fallbacks: false`; `provider.quantizations` filter where a precision is listed; `usage: {include: true}`; no system prompt; `max_tokens` H 1,024 / T 1,024 / S 2,048 / I 2,048 (raised only by amendment if the pilot truncates).
- **T requests:** `tools` = the item's offered tools in OpenAI function format, `tool_choice: "auto"`.
- **`temperature = 0`** is sent on every arm. F4's hosts do not list `temperature`, so OpenRouter is expected to drop it. It is recorded as **dropped** on every F4 row (`temperature_listed: false`).
- **Reasoning:**
  - F1, F2: none (not listed).
  - **F3: `reasoning: {effort: "none"}` on every host.** The pilot must show `reasoning_tokens = 0` (or not reported) on every F3 host. If not, it is reported before the main runs.
  - F4: `reasoning: {effort: "low"}` on every host (Sonnet 5.5 reasoning is mandatory, per Tier 3 A1; low is the lowest setting).

### 5. Hosts that do not list tool support

- A host whose endpoint listing does **not** advertise `tools` (on 2026-10-18 only **F1_DI `deepinfra/fp8`**) still runs T, and what happens is logged per row.
- Its T result is reported as **"not supported (as listed)"**. It is **excluded from T drift comparisons and T host labels**. Its H, S and I results are scored as usual.
- For every host that **does** list tool support, `tools_ignored` / `tools_rejected` remain **T failures** as preregistered.
- The "tools listed" status of each host is fixed by the table above.

### 6. Budget estimate

- Main runs about \$16; F4 is about \$14 of it.
- Pilots about \$0.70.
- Confirmation re-run expected under \$5.
- The \$40 hard stop is unchanged.

## Amendment A2 (2026-10-18, after the pilots, before any main-run request)

Written after the pilots (`results_log_fidelity_pilot.jsonl`, commit `ca8b65e`) and agreed with the human before any main-run data. Pilot finding behind it: CoreWeave fp8 rate-limited F3 (`api_error` 32/80 on F3_X, 51/80 on F3_X′, so X′ failed Gate 3), which leaves F3 without a usable noise baseline.

### 1. F3 noise host and CoreWeave

- **F3's X / X′ host is `deepinfra/fp8`** (verified, 0 `api_error` in its pilot). In the runner the arms are `F3_DI` (X, run first) and `F3_DI2` (X′, run last). The former regular arm F3_DI becomes X, so F3 still has 4 hosts.
- **CoreWeave `coreweave/fp8` stays as an ordinary single F3 arm, `F3_CW`, at concurrency 1.** Its pilot rows are the ones logged as F3_X. Order within F3: F3_DI, F3_CW, F3_AL, F3_FP4, F3_DI2.
- **The 10% rule:** if F3_CW's main-run `api_error` rate is above 10%, computed over all of its main-run rows, then:
  - all its F3 cells are reported **descriptively only**, with no host label and no drift claim;
  - its pairs are left out of the other F3 hosts' labels;
  - this is stated in the report.
- Other F3 arms (`alibaba`, `decart/fp4`) are unchanged. Every other model's arms are unchanged.
- The pre-A2 pilot arms F3_X and F3_X2 (both CoreWeave) are kept in the pilot log as recorded. They are not run in the main run.

### 2. Did the tools reach the model? (descriptive only)

- **Per T row**, `tools_reached` is true iff (`prompt_tokens` − chars(user prompt)/4) ≥ 0.5 × chars(JSON of the offered tools)/4. It is unknown when `prompt_tokens` is missing.
- The threshold was fixed on the pilot, where it separates cleanly: hosts that list tools fall at ratios of 1.2–2.4, F1_DI at 0.01–0.04.
- **Per arm**, the report gives the share of T rows with `tools_reached` and the median T prompt tokens.
- This adds evidence for silent tool drops that the per-row `tools_ignored` flag (call text leaked into the reply) misses. **No score, label or exclusion changes because of it.**

### 3. No scoring changes

- F1's S floor stays under the preregistered single-fence rule. The strict (no fence removal) secondary is reported as before.
- All verdict rules, `max_tokens`, settings and items are unchanged.

### 4. Details fixed now for the analysis and the confirmation re-run

- **Hosts compared.** The hosts of a model are its non-X′ arms. X is a host like the others; X′ only feeds the noise term.
- **Noise term.** |X − X′| is computed under the same scoring as the pair (primary or sensitivity).
- **Per-item disagreement.** Computed on the items both arms have. Under sensitivity, an item where either arm has `api_error` is dropped.
- **Labels.** A host gets "below peers" (or "above peers") only if every pair with an eligible peer shows ROBUST drift, and the host is lower (or higher) in that pair under both scorings. A cell with fewer than 2 eligible hosts gets no label.
- **Confirmation re-run.** It goes to `results_log_fidelity_confirm.jsonl`, with the same arms, settings and items as the main run.
  - The rule compares the re-run cell with the re-run X arm under primary scoring. The noise term is the main run's |X − X′|, because X′ is not re-run.
  - CONFIRMED also requires the same direction as the main-run label.
  - If the flagged host is the X host itself, the comparator is the model's first other eligible host in run order, re-run on that battery.
- **Budget.** The $40 stop covers pilot, main and confirmation spend together.
