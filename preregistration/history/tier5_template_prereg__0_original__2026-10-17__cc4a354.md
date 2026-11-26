# Pre-registration: Tier 5, chat-template test (does the default system block explain serving drift?) (Track B)

Written and committed **before any Tier 5 API call**.

Scope:
- Tier 1–4 files are read-only.
- The Tier 4 runner is reused. Any change must go in a new file or behind a flag that leaves Tier 4 behavior byte-identical.

## Question

Tier 4 found robust serving drift for `meta-llama/llama-3.1-8b-instruct` across CoreWeave bf16, DeepInfra fp8 and Groq. A post-hoc observation:
- Groq's prompts were exactly 24 tokens longer than CoreWeave's on every row.
- Groq reproduced our Tier 2 local run, built with Hugging Face `apply_chat_template`, at 99.3% decision agreement.

**Hypothesis H:** Groq applies the Llama-3.1 template's default system block when no system message is sent, and CoreWeave and DeepInfra do not. That template difference explains most of the drift.

**Test:** send the default system block explicitly as a system message to all three providers. If H holds, the gap between Groq and the other two should largely close.

## Intervention (condition S)

Each request gets a **system message whose content is exactly the default block that the Llama-3.1 chat template inserts when no system message is given**. The user message is unchanged (`B_TEMPLATE`, Tier 2–4 text).

- **The text must be taken from the official template source, not from memory.** The template's `date_string` default is used verbatim.
  - Read it from the Hugging Face `tokenizer_config.json` chat template for `meta-llama/Llama-3.1-8B-Instruct` at revision `0e9e39f249a16976918f6564b8830bc894c89659`, the revision used in Tier 2.
  - If the official repo cannot be read without credentials, use the ungated `unsloth/Llama-3.1-8B-Instruct` mirror. Record which source was used.
- The exact system string, with its sha256, is recorded in Amendment A1 before any request.
- Expected form: `Cutting Knowledge Date: December 2023\nToday Date: <template default>\n\n` (or as the template renders it). The template is authoritative.

## Arms (`meta-llama/llama-3.1-8b-instruct` only)

| arm | provider pin | condition | role |
|---|---|---|---|
| CW_S | `coreweave/bf16` | S | |
| DI_S | `deepinfra/fp8` | S | |
| GQ_S | `groq` | S | |
| CW_S′ | `coreweave/bf16` | S | repeat control, run last |

- The order is CW_S → DI_S → GQ_S → CW_S′.
- Provider and quantization pins, `allow_fallbacks = false`, `temperature = 0`, no reasoning parameter, `max_tokens = 1024`, and concurrency 2 on every arm are all as in Tier 4 (A1/A2).
- The design is identical to Tier 4: 149 tasks × C1–C6 × EXPLICIT/IMPLICIT × JSON/prose = 3,576 requests per arm. Parser and scoring are unchanged.
- **Reference (no-system) data:** the Tier 4 M1 arms (`results_log_consumption_v4.jsonl`), used without re-running. CoreWeave was stable day to day (Tier 3 vs Tier 4: 99.4% agreement).

## Manipulation check (evaluated before outcomes)

Using `prompt_tokens` per row:
- Under S, the prompt lengths of all three providers must agree within ±1 token on ≥ 99% of paired rows.
- If Groq is still about 24 tokens longer than the others under S (meaning it adds its own default block on top of ours, or does not use our system message the same way), **the manipulation failed for Groq**. This is reported as such, with no H verdict for Groq pairs.
- The same check is reported against Tier 4: CW_S and DI_S should be about 24 tokens longer than their Tier 4 counterparts, and GQ_S should be about the same as Tier 4 Groq.

## Outcomes and decision rules

Let D4(pair) be the Tier 4 per-row decision-disagreement rate (P2) for a provider pair, and D5(pair) the same rate under S.

**Primary H1 (template explains the Groq gap):** for both pairs CW–GQ and DI–GQ:
1. D5 ≤ 0.5 × D4, a reduction of at least half; **and**
2. Tier 4's P1 drift rule (non-overlapping Wilson CIs, ≥ 5 points, ≥ 2× the CW_S/CW_S′ noise) is **not** met for that pair in either format.

- **H1 supported** iff both pairs pass.
- **H1 rejected** iff neither pair reaches even a 25% reduction (D5 > 0.75 × D4).
- **Otherwise partial.**

**Primary H2 (a non-template residual exists):** for the pair CW–DI under S, apply Tier 4's P1 and P2 rules unchanged, with CW_S/CW_S′ as the noise baseline.
- **Residual drift present** iff Tier 4's rules declare drift.
- Equal prompt lengths mean any such drift is attributed to something other than the template (precision, inference engine or sampling), **without** separating those.

**Secondary:**
- Per-condition EXPLICIT compliance (C2–C4 especially) by arm, against Tier 4 and Tier 2 local.
- Decision agreement of each S arm with Tier 2 local Llama.
- GQ_S vs Tier 4 Groq agreement, expected near 99% if Groq already applied the block.
- Parse failures, truncations, `api_error`, cost and time.
- The Tier 4 sensitivity scoring (served-only rows) is applied to H1 and H2 as well. A verdict is ROBUST only if it holds under both scorings.

## Pre-stated interpretation

| result | meaning |
|---|---|
| H1 supported, no H2 residual | Serving drift for this model is mostly providers formatting the prompt differently. The fix is to pin the system message explicitly. The risk class is "silent prompt formatting differences", which is cheap to detect and cheap to fix, and is a strong, concrete point for the write-up. |
| H1 supported, H2 residual present | Template explains the Groq gap, and a smaller numeric or engine effect remains between bf16 and fp8 providers. Two separate mechanisms. |
| H1 rejected | The template is not the main cause, and the 24-token difference was incidental. The drift remains unexplained (precision or engine). |
| H1 partial or manipulation failed | Report as-is. No follow-up without a new preregistration. |

## Pilot, budget, logging

- **Pilot:** 120 requests per arm (Tier 4 pilot spec), logged to `results_log_consumption_v5_pilot.jsonl`.
  - The pilot also runs the **manipulation check**. If it fails clearly in the pilot (Groq still about 24 tokens longer, or any provider ignores or rejects the system message), STOP and report before the main runs.
  - Gates 1 and 2 as in Tier 4; an arm with ≥ 50% `api_error` cannot pass.
  - STOP for human approval after the pilots.
- **Main log:** `results_log_consumption_v5.jsonl`, using the Tier 4 schema plus `condition_system` (the sha256 of the system string).
- **Robustness:** atomic 24-row task writes, `--resume`, and Tier 4 backoff and retries.
- **Budget:** a hard stop at **\$5** for Tier 5. The expected spend is under \$1.
- **Key handling:** the API key is read from `.env` only.

## Report and hold

- The report goes to `consumption_v5_report.md`. It covers:
  - the manipulation check;
  - the H1 and H2 verdicts, under primary and sensitivity scoring;
  - per-arm tables in Tier 4 layout;
  - comparisons against Tier 4 and Tier 2 local;
  - cost and time;
  - every deviation, with its amendment reference.
- Then **HOLD**.
- **No changes after seeing data.** Any fix goes into a dated amendment committed before the affected run.
