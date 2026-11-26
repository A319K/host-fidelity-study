# Pre-registration: Tier 6b, confirming the Llama-3.3-70B tool-calling split (pair-level claim)

Written and committed **before any Tier 6b generation request**.

Scope:
- Tier 1–6 files are read-only.
- The Tier 6 runner is reused (`fidelity_run.py`, T battery only); any change must go in a new flag or file.

## Why

In Tier 6 (2026-10-18), Llama-3.3-70B tool calling (battery T) split its hosts into two groups:

| group | hosts and T pass rate |
|---|---|
| L (lower) | CoreWeave fp16 (57.5%), Novita bf16 (59.2%) |
| U (upper) | DeepInfra turbo fp8 (99.2%), Groq (91.7%) |

Nearly all of L's failures were `args_schema_invalid`, with numeric arguments sent as JSON strings.

Tier 6's label rule only labels a host that differs from **every** peer, so this split could not be labeled or confirmed. Tier 6 is treated as the **discovery** data. This tier is the **confirmation**, with a claim format written for a two-group split.

## Design

- **Model:** `meta-llama/llama-3.3-70b-instruct`.
- **Battery:** T only, using the frozen `fidelity_items_v1.json` (sha256 `4fc5defc…5e2ad5`): 120 items, 96 tool and 24 no-tool, including the difficulty tags.
- **Hosts and settings:** the same pins and settings as Tier 6 A1:
  - `coreweave/fp16`, `novita/bf16`, `deepinfra/turbo` (fp8) and `groq`;
  - `allow_fallbacks: false`, the quantization filter where listed, `temperature: 0`, no system prompt;
  - `tools` with `tool_choice: "auto"`, `max_tokens` 1,024;
  - concurrency 2.
- **Repeat control on every host:** each host runs the full T battery **twice**, as arms H1 and H2, for 8 arms × 120 = 960 requests.
- **Order:** CW1, NV1, DI1, GQ1, then CW2, NV2, DI2, GQ2, so each host's two runs are separated in time.
- **Scoring:** Tier 6's T checker, unchanged. Primary scoring counts `api_error` as fail; sensitivity scoring excludes it.

## Pre-registered claim: "group split"

For each host h, pass rate p(h) = the mean of its two runs (240 requests), and noise n(h) = |p(h1) − p(h2)|.

The split is **CONFIRMED** iff, for **all four** cross-group pairs (CW–DI, CW–GQ, NV–DI, NV–GQ), **both** scorings give all of:
1. the Wilson 95% CIs (on 240 requests each) do not overlap;
2. the U host's rate is higher, by ≥ 5 percentage points;
3. the difference is ≥ 2 × max(n(A), n(B)).

Outcomes:
- **NOT CONFIRMED** iff any cross-group pair fails a criterion under either scoring.
- **Within-group pairs** (CW–NV, DI–GQ) are reported descriptively. No claim is made about them.

## Pre-registered descriptive measure: "numbers as strings"

For each tool call whose tool schema has at least one field of type `number` or `integer`, the call is flagged `numeric_as_string` iff any such field's value is a JSON string that parses as a number.

The rate is reported per host: flagged calls / calls with numeric fields. It is descriptive only and feeds no verdict. The report also gives the breakdown of failure reasons per host.

## Allowed public claim if CONFIRMED

> On 2026-10-18 (discovery) and [date] (confirmation), with the stated settings, Llama 3.3 70B Instruct tool calling through CoreWeave (fp16) and Novita (bf16) passed N–M points less often than through DeepInfra (fp8) and Groq, beyond each host's repeat noise. The observed failure pattern was numeric arguments returned as strings in X% / Y% of calls with numeric fields.

No cause is claimed (parser, template, engine and precision are not separable), and no intent. The claim does not extend to other dates, models or tasks.

## Pilot, budget, logging

- **Pilot:** 20 T items per arm, on the 4 first-run arms only. Gates are Tier 6's: 0 harness errors, 0 truncations, `api_error` < 50%.
  - If a host's pilot shows ≥ 50% `api_error`, STOP and report.
  - Otherwise continue **without** a human stop, because the design has no new choices.
- **Main log:** `results_log_fidelity_6b.jsonl`, using the Tier 6 row schema plus `arm_run` (1 or 2).
- **Budget:** hard stop at **\$3**. Expected spend is under \$1.
- **Key handling:** the API key is read from `.env` only.

## Report

- `consumption_v6b_report.md`, containing:
  - per-host pass rates for both runs, the noise and the CIs;
  - the four cross-group pair tests under both scorings, and the verdict;
  - the `numeric_as_string` rates and failure reasons;
  - a comparison with Tier 6's discovery numbers;
  - cost and time.
- If CONFIRMED, also add a "Llama 3.3 70B" section to `fidelity_table_public.md` using the allowed claim format, marked draft for disclosure.
- Then HOLD.
- **No changes after seeing data.**
