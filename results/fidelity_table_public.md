# Model × host fidelity table

> **Status: published after disclosure.** Under the preregistration's publication rules, the hosts concerned received these results and the method at least 7 days before publication: CoreWeave, Novita and DeepInfra by email on 2026-11-05, and OpenRouter through a support ticket opened 2026-11-05. No private contact was reached at Groq. The earliest permitted publication date was 2026-11-13. Host responses, as of 2026-11-20, are summarized in the top-level `README.md` ("Host responses"). The content below is unchanged from the version prepared for disclosure, apart from this header, the Llama 3.3 70B section header, file references, and one wording change in footnote 4.

## What this measures

We sent identical requests for the same model to different hosts through OpenRouter and scored the outputs with code (no LLM judges). Each host was pinned, with fallbacks off. Four batteries:

| battery | items | passes when |
|---|---|---|
| **H**: handoff policy | 1,788 | the reply states the required decision (Tier 2–5 task, explicit-policy prompts) |
| **T**: tool calling | 120 (96 need one tool call, 24 need none) | exactly one call, with the right tool and schema-valid arguments equal to the expected values; or no call when none is needed |
| **S**: structured output | 100 | after removing one surrounding code fence, the output is JSON that validates against the schema and has the expected values |
| **I**: instruction following | 120 | every constraint (1–3 per item, 10 checkable types) is met |

A host gets a label only if all of these hold:
1. It differs from **every** other eligible host of the same model, with non-overlapping 95% Wilson CIs, by ≥ 5 points, and by ≥ 2× the repeat noise. Repeat noise is the difference between two full runs on the same host.
2. The difference holds both with and without counting API errors as failures.
3. A **confirmation re-run** reproduces it.

## Results (2026-10-18; confirmation re-run 2026-10-19; re-checked 2026-10-28)

Only labels CONFIRMED by the re-run are shown. "—" means no confirmed host-level difference: the host is either indistinguishable from its peers, or the difference didn't meet every criterion.

The last column is the one-week stability check (Tier 7, 2026-10-28):
- **"stable"** means every re-checked battery's pass rate was within 5 points of 2026-10-18, with overlapping CIs, under both scorings.
- **"not re-checked"** means the model wasn't in that check.
- **Labels are the 2026-10-18 results.** Host behavior can change, so any label may have changed since its last re-check.

| model | host (listed precision) | H | T | S | I | re-checked 2026-10-28 |
|---|---|---|---|---|---|---|
| Llama 3.1 8B Instruct | CoreWeave (bf16) | **below peers** | **below peers**¹ ⁴ | — | — | H, T, S stable; H label persists; T label not re-testable⁴ |
| | DeepInfra (fp8) | — | not supported (as listed)² | — | — | H, T, S stable |
| | Groq (unlisted) | — | **above peers**¹ ⁴ | **above peers** | — | H, S stable; S label persists; T not rated on re-check⁴ |
| Llama 3.3 70B Instruct | CoreWeave (fp16) | — | —⁵ | — | — | T stable⁵ |
| | DeepInfra (turbo, fp8) | — | —⁵ | — | — | T stable⁵ |
| | Groq (unlisted) | — | —⁵ | — | — | T stable⁵ |
| | Novita (bf16) | — | —⁵ | — | — | T stable⁵ |
| DeepSeek V4.1 Flash | DeepInfra (fp8) | — | — | — | — | not re-checked |
| | CoreWeave (fp8) | not rated³ | not rated³ | not rated³ | not rated³ | not re-checked |
| | Alibaba (unlisted) | — | — | — | — | not re-checked |
| | Decart (fp4) | — | — | — | — | not re-checked |
| Claude Sonnet 5.5 | Anthropic | — | — | — | — | T, S, I stable (H not re-checked) |
| | Amazon Bedrock | — | — | — | — | T, S, I stable (H not re-checked) |
| | Google Vertex (global) | — | — | — | — | T, S, I stable (H not re-checked) |

¹ For Llama 3.1 8B on T, only two hosts were eligible, so CoreWeave "below" and Groq "above" are one comparison seen from both sides.
² DeepInfra's listing for this model did not advertise tool support at the time, so its T result is not rated.
³ Too many rate-limit errors to rate (30.6% of requests; the threshold was 10%).
⁴ **Re-check 2026-10-28: the T claim could not be re-tested, so under the preregistration it does not persist.** The reason it could not be re-tested was procedural (the error rule below); nothing observed shows a change in either host.
  - The re-check applied a stricter error rule than 2026-10-18: a host with more than 5% API errors is re-run once, and if the re-run is also over 5% that host is not rated.
  - Groq returned upstream tool-call rejections on 11 of 120 requests (9.2%), on the same 11 items in both runs. In most, the model called a tool that was not offered. On 2026-10-18 the same cell had 12.5% API errors.
  - That left no eligible pair to test.
  - Descriptively, the gap was unchanged: CoreWeave 0.8% (still sending duplicated argument JSON on 119/120 calls) vs Groq 85.8% (94.5% excluding API errors).
⁵ Llama 3.3 70B T has a separate pair-level claim; see its section below.

### The confirmed claims, in the only form the preregistration allows

1. On 2026-10-18, with the settings below, **CoreWeave's** pass rate for **Llama 3.1 8B Instruct** on **H** was **7.9 points below DeepInfra and 12.8 points below Groq** (73.5% vs 81.4% and 86.2%), beyond repeat noise (0.1 points). The re-run on 2026-10-19 confirmed it: 73.3% vs DeepInfra's 82.9%.
2. On 2026-10-18, with the settings below, **CoreWeave's** pass rate for **Llama 3.1 8B Instruct** on **T** was **82.5 points below Groq** (0.0% vs 82.5%), beyond repeat noise (0 points). The re-run confirmed it: 0.0% vs 85.8%. What we observed: every tool call's `arguments` string held the JSON object twice, so it did not parse.
3. On 2026-10-18, with the settings below, **Groq's** pass rate for **Llama 3.1 8B Instruct** on **S** was **18.0 points above CoreWeave and DeepInfra** (18.0% vs 0.0% and 0.0%), beyond repeat noise (0 points). The re-run confirmed it: 18.0% vs CoreWeave's 0.0%.

**Re-checked on 2026-10-28** (Tier 7), on new data, using each claim's original rule and both scorings:

| claim | re-checked 2026-10-28 | result on 2026-10-28 |
|---|---|---|
| 1. CoreWeave H below | **persists** | 73.5% vs DeepInfra 82.0% and Groq 86.9% (−8.6 and −13.4 pt) |
| 2. CoreWeave T below Groq | **does not persist: not re-testable**⁴ | 0.8% vs 85.8% (94.5% excluding API errors), descriptive only |
| 3. Groq S above | **persists** | 18.0% vs 0.0% and 0.0% (+18.0 pt) |

These are dated, setting-specific observations. They do not identify a cause (precision, inference engine, chat template and tool-call parsing cannot be separated by this design), imply intent, or extend to other dates, settings or tasks.

## Llama 3.3 70B: tool-calling group split

The main table's per-host rule can't label a split where two hosts differ from two others, so this split was tested with its own preregistered pair-level claim.
- **Tier 6 (2026-10-18):** discovery.
- **Tier 6b (2026-10-20):** not confirmed (see below).
- **Tier 6c (2026-10-21):** confirmation.

**The claim, in the only form the preregistration allows:**

> On 2026-10-18 (discovery) and 2026-10-21 (confirmation), with the settings below, Llama 3.3 70B Instruct tool calling through **CoreWeave (fp16)** and **Novita (bf16)** passed **32–42 points less often** than through **DeepInfra (fp8)** and **Groq**, beyond each host's repeat noise. The observed failure pattern was numeric arguments returned as strings in **100% / 90%** of calls with numeric fields.

| host | T pass rate, 2026-10-21 (mean of 2 runs) | repeat noise | numbers sent as strings |
|---|---|---|---|
| CoreWeave (fp16) | 57.5% | 0.0 pt | 82/82 calls (100%) |
| Novita (bf16) | 60.0% | 1.7 pt | 74/82 calls (90%) |
| DeepInfra (turbo, fp8) | 99.2% | 0.0 pt | 0/82 |
| Groq (unlisted) | 92.1% (96.9% excluding API errors) | 0.9 pt | 0/83 |

**Re-checked on 2026-10-28 (Tier 7): the claim persists.**
- **The pairs:** all four cross-group pairs passed again under both scorings, with gaps of 34–41 pt with errors counted (39–41 pt excluding them).
- **Per-host rates:** CoreWeave 58.3%, Novita 59.2%, DeepInfra 99.2% and Groq 93.3% (98.2% excluding API errors). Each is within 1.3 pt of 2026-10-21.
- **Numbers sent as strings:** CoreWeave 41/41 (100%), Novita 38/41 (93%), DeepInfra and Groq 0.

How the claim was tested:
- **Each pair test:** all four cross-group pairs (CoreWeave and Novita each against DeepInfra and Groq) needed non-overlapping 95% Wilson CIs on 240 requests per host, a gap of ≥ 5 points, and a gap of ≥ 2× either host's repeat noise. This had to hold both with API errors counted as failures and with them excluded.
- **The ranges:** "32–42 points" is the range of the four pair gaps with errors counted as failures. With errors excluded the gaps are 37–42 points.

**Tier 6b did not confirm, and why:**
- **The first attempt (Tier 6b, 2026-10-20) was NOT CONFIRMED.** Its repeat-noise measure counted API errors as failures. Groq's first run hit a burst of upstream rate-limit errors, which inflated its "noise" to 20.8 points, so the two Groq pairs failed the 2×-noise criterion.
- **The rule was corrected and preregistered before Tier 6c was run:**
  - repeat noise is measured on served replies only;
  - an arm with more than 5% API errors is re-run once.
- **6c used new data only.** One Groq arm (5.8% errors) was re-run under that rule, and the re-run had 5.0%. The other hosts reproduced their Tier 6 and 6b rates within 1.2 points.

**Also observed (descriptive, not part of the claim):**
- Groq rejected 12 of 240 analyzed replies with an upstream "tool call validation failed" error. In every error message that named a tool, the model had called `brave_search`, a tool that was not offered.
- On other hosts such a reply would be returned and scored.

Again, this is a dated, setting-specific observation:
- It does not identify a cause; parser, chat template, inference engine and precision cannot be separated by this design.
- It does not imply intent.
- It does not extend to other dates, models or tasks.

Settings are as below, except that this section's runs used concurrency 2 (Groq 1). Preregistrations: `preregistration/tier6b_f2_split_prereg.md` and `preregistration/tier6c_f2_split_prereg.md`. Summary tables: `results/tier6b_summary.md` and `results/tier6c_summary.md`.

## Settings and provenance

- **Requests:** OpenRouter, one host pinned per arm, `allow_fallbacks: false`, a quantization filter where a precision is listed, `temperature: 0`, no system prompt, single-turn.
- **`max_tokens`:** H 1,024, T 1,024, S 2,048, I 2,048.
- **Tools** were sent as OpenAI-style `tools` with `tool_choice: "auto"`. No `response_format` or JSON mode was used.
- **DeepSeek V4.1 Flash:** `reasoning: {effort: "none"}`. Reasoning tokens were 0 on every row.
- **Claude Sonnet 5.5:** `reasoning: {effort: "low"}`, the lowest available. `temperature` isn't listed by these hosts and was dropped.
- **Hosts, listed precision and price** (per million input / output tokens, as listed on 2026-10-18):

| model | host | precision | $/M in / out |
|---|---|---|---|
| Llama 3.1 8B | CoreWeave | bf16 | 0.22 / 0.22 |
| | DeepInfra | fp8 | 0.02 / 0.04 |
| | Groq | unlisted | 0.05 / 0.08 |
| Llama 3.3 70B | CoreWeave | fp16 | 0.71 / 0.71 |
| | DeepInfra (turbo) | fp8 | 0.10 / 0.32 |
| | Groq | unlisted | 0.59 / 0.79 |
| | Novita | bf16 | 0.135 / 0.40 |
| DeepSeek V4.1 Flash | DeepInfra | fp8 | 0.14 / 0.42 |
| | CoreWeave | fp8 | 0.15 / 0.65 |
| | Alibaba | unlisted | 0.30 / 1.20 |
| | Decart | fp4 | 0.09 / 0.18 |
| Claude Sonnet 5.5 | Anthropic, Amazon Bedrock, Google Vertex | unlisted | 2.00 / 10.00 |

- **Items:** `code/fidelity_items_v1.json`, sha256 `4fc5defc766c6106bc26932bf8ae1a62f76527b727432abeb5eb8108205e2ad5`. H items come from the Tier 2–5 handoff set.
- **Code:** the item builder and the checkers with their unit tests are in `code/`. The runner and analysis were kept in the study's private working repository and are not part of this publication; the analysis was committed there before any main-run data. Preregistration with amendments A1 and A2: `preregistration/tier6_fidelity_prereg.md`.
- **Endpoint listing snapshot:** `results/fidelity_endpoints_snapshot_2026-10-18.json` (OpenRouter's public endpoint listings, queried 2026-10-18).
- **Re-check (2026-10-28):**
  - Preregistration `preregistration/tier7_stability_prereg.md`, committed before any request.
  - Summary tables `results/tier7_summary.md`.
  - Same settings, pins and items. Concurrency 2, Groq 1.
