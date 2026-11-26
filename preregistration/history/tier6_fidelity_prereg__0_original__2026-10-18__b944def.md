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
