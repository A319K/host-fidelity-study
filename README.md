# Host fidelity study: same open-weight model, different hosts

By Aiden Kim and Leesung Dang · Probity (https://probityhq.dev)

We sent identical requests for the same model to different inference hosts through OpenRouter, with each request pinned to one host and fallbacks off, and scored the replies with code (no LLM judges). Over 2026-10-16 to 2026-10-28 (with re-runs of selected examples on 2026-11-05), some hosts serving the same listed model differed from one another by 82.5 points on tool calling for Llama 3.1 8B and 32–42 points for Llama 3.3 70B, by 8–13 points on a handoff-policy task, and by 18 points on structured output. The differences reproduced on confirmation re-runs and, where re-testable, on a one-week re-check. For Claude Sonnet 5.5 served by Anthropic, Amazon Bedrock and Google Vertex, no host-level difference was found on any battery.

Every result below is a **dated, setting-specific observation**. The design cannot separate precision, inference engine, chat template, tool-call parsing or routing behavior, so **no result identifies a cause, and none implies intent**. Host behavior can change at any time; a result says what we observed on the dates stated, with the settings stated.

- **Status (2026-11-30):** published 2026-11-30, after disclosure. CoreWeave, Novita and DeepInfra received the results and method on 2026-11-05; OpenRouter received them through a support ticket opened 2026-11-05; no private contact was reached at Groq. The preregistration required at least 7 days between disclosure and publication; the earliest permitted date was 2026-11-13. Responses received up to 2026-11-20 are under [Host responses](#host-responses).
- **Main table:** [`results/fidelity_table_public.md`](results/fidelity_table_public.md).

## Contents

| path | what it is |
|---|---|
| `README.md` | this write-up |
| `results/fidelity_table_public.md` | the model × host table, confirmed claims only, with the 2026-10-28 re-check |
| `results/tier1_summary.md` … `results/tier7_summary.md` | per-tier summary tables (Tiers 1–7, including 6b and 6c) |
| `results/fidelity_endpoints_snapshot_2026-10-18.json` | OpenRouter's public endpoint listings for the four models, queried 2026-10-18 |
| `preregistration/` | every tier's plan and dated amendment, with commit dates; `history/` has the exact text at each commit |
| `examples/` | the five disclosure bundles: request bodies, logged response fields, and 2026-11-05 re-run responses |
| `code/` | the frozen T/S/I item set, its builder, the deterministic checkers with their unit tests, and a script that re-scores the examples |
| `LICENSE` | CC BY 4.0, for all text and data; `code/LICENSE` is MIT, for the code |

Not included: raw result logs, the runner and analysis scripts, the H-battery items and scorer (they belong to the Tier 1–2 handoff code), or any credential. The T/S/I item set is `code/fidelity_items_v1.json`, sha256 `4fc5defc766c6106bc26932bf8ae1a62f76527b727432abeb5eb8108205e2ad5`; every request body behind the examples is in `examples/`.

## How the study was run

The study ran in tiers, each preregistered and committed before the data it governs (see `preregistration/README.md` for commit dates).

| tier | date | question | hosted? |
|---|---|---|---|
| 1 | 2026-10-05 | Does a receiving model act on individual fields of a structured agent handoff? | no (local Qwen2.5-7B) |
| 2 | 2026-10-05 | With an explicit or implicit policy, does it act on `status` and `confidence`? | no (local Qwen2.5-7B, Llama-3.1-8B) |
| 3 | 2026-10-16 | Same task, frontier and API models through OpenRouter | yes |
| 4 | 2026-10-17 | Same weights on different hosts: do decisions differ? | yes |
| 5 | 2026-10-17 | Does sending the Llama-3.1 default system block explicitly remove the Tier 4 differences? | yes |
| 6 | 2026-10-18/19 | Model × host table on four batteries, with a confirmation re-run | yes |
| 6b | 2026-10-20/21 | Pair-level test of a Llama 3.3 70B tool-calling split | yes |
| 6c | 2026-10-21 | The same test with a corrected noise rule, on new data | yes |
| 7 | 2026-10-28 | One-week stability re-check | yes |

Tiers 1–2 built and ran the handoff task locally; it later became battery H. Tier 3's calibration arm (Llama-3.1-8B on CoreWeave) did not reproduce the local Tier 2 verdicts, which led to Tiers 4–7.

**Settings for every hosted request (Tiers 3–7):** OpenRouter chat completions; one host per arm via `provider.order`, `allow_fallbacks: false`, and a `quantizations` filter where the host lists a precision; `temperature: 0` (dropped for Claude Sonnet 5.5, whose hosts do not list it); no system prompt except the Tier 5 test arms; single-turn. In Tiers 6–7, `max_tokens` was H 1,024, T 1,024, S 2,048, I 2,048; tools were sent as OpenAI-style `tools` with `tool_choice: "auto"`; no `response_format` or JSON mode; `provider.require_parameters` was not set. Across every served row in Tiers 6, 6-confirmation, 6c and 7, the response's `provider` field matched the pinned host (0 mismatches; `examples/openrouter/pin_table.md`).

**Batteries (Tiers 6–7):**

| battery | items | passes when |
|---|---|---|
| **H**: handoff policy | 1,788 | the reply states the required decision (the Tier 2–5 task, explicit-policy prompts) |
| **T**: tool calling | 120 (96 need one call, 24 need none) | exactly one call, right tool, schema-valid arguments equal to the expected values; or no call when none is needed |
| **S**: structured output | 100 | after removing one surrounding code fence, the output is JSON that validates against the schema and has the expected values |
| **I**: instruction following | 120 | every constraint (1–3 per item, 10 checkable types) is met |

**Label rule (Tier 6).** A host is labeled "below peers" or "above peers" only if it differs from **every** other eligible host of the same model with non-overlapping 95% Wilson CIs, by ≥ 5 points and by ≥ 2× the repeat noise (the difference between two full runs on the same host); the difference holds with API errors counted as failures and with them excluded; and a confirmation re-run reproduces it. A host whose endpoint listing did not advertise tool support was not rated on T.

**Total spend** on hosted requests across Tiers 3–7 and the 2026-11-05 re-runs: about $43.50 (Tier 3 $17.92, Tier 4 $2.55, Tier 5 $0.46, Tier 6 $17.48, 6b $0.40, 6c $0.47, Tier 7 $4.24, re-runs $0.002).

## Results

### Confirmed host-level claims (Tier 6, 2026-10-18; confirmation 2026-10-19)

These are stated in the only form the preregistration allows.

1. On 2026-10-18, with the settings above, **CoreWeave's** (bf16) pass rate for **Llama 3.1 8B Instruct** on **H** was **7.9 points below DeepInfra and 12.8 points below Groq** (73.5% vs 81.4% and 86.2%), beyond repeat noise (0.1 points). The re-run on 2026-10-19 confirmed it: 73.3% vs DeepInfra's 82.9%.
2. On 2026-10-18, with the settings above, **CoreWeave's** (bf16) pass rate for **Llama 3.1 8B Instruct** on **T** was **82.5 points below Groq** (0.0% vs 82.5%), beyond repeat noise (0 points). The re-run confirmed it: 0.0% vs 85.8%. What we observed: every tool call's `arguments` string held the JSON object twice (`{…}{…}`), so it did not parse. Only two hosts were eligible on this cell, so "CoreWeave below" and "Groq above" are one comparison seen from both sides.
3. On 2026-10-18, with the settings above, **Groq's** pass rate for **Llama 3.1 8B Instruct** on **S** was **18.0 points above CoreWeave and DeepInfra** (18.0% vs 0.0% and 0.0%), beyond repeat noise (0 points). The re-run confirmed it: 18.0% vs CoreWeave's 0.0%.

### Llama 3.3 70B tool-calling split (Tier 6 discovery 2026-10-18; Tier 6c confirmation 2026-10-21)

The per-host rule cannot label a split in which two hosts differ from two others, so this was tested with its own preregistered pair-level claim (Tier 6b, then 6c):

> On 2026-10-18 (discovery) and 2026-10-21 (confirmation), with the settings above, Llama 3.3 70B Instruct tool calling through **CoreWeave (fp16)** and **Novita (bf16)** passed **32–42 points less often** than through **DeepInfra (turbo, fp8)** and **Groq**, beyond each host's repeat noise. The observed failure pattern was numeric arguments returned as strings (for example `"party_size": "8"` where the schema declares an integer) in **100% / 90%** of calls with numeric fields.

| host | T pass rate, 2026-10-21 (mean of 2 runs) | repeat noise | numbers sent as strings |
|---|---|---|---|
| CoreWeave (fp16) | 57.5% | 0.0 pt | 82/82 calls (100%) |
| Novita (bf16) | 60.0% | 1.7 pt | 74/82 calls (90%) |
| DeepInfra (turbo, fp8) | 99.2% | 0.0 pt | 0/82 |
| Groq (unlisted) | 92.1% (96.9% excluding API errors) | 0.9 pt | 0/83 |

**The first attempt did not confirm.** Tier 6b (2026-10-20) measured repeat noise with API errors counted as failures; a burst of upstream rate-limit errors on Groq's first run set its noise at 20.8 points, so the two Groq pairs failed the 2×-noise criterion and the claim was NOT CONFIRMED. The rule was changed (noise on served replies only; an arm with more than 5% API errors is re-run once) and preregistered before Tier 6c, which used new data only. In 6c both Groq arms sat exactly at the 5.0% threshold; one more error in either arm would have changed the outcome.

### One-week re-check (Tier 7, 2026-10-28)

Same settings, pins and items, with 6c's error rule applied to every cell.

| claim | result on 2026-10-28 |
|---|---|
| 1. Llama 3.1 8B H, CoreWeave below peers | **persists**: 73.5% vs DeepInfra 82.0% and Groq 86.9% |
| 2. Llama 3.1 8B T, CoreWeave below Groq | **does not persist (not re-testable)**: Groq's T cell had 11/120 API errors (9.2%) in the run and in its re-run, on the same 11 items, all upstream tool-call rejections, so it was not rated and no eligible pair remained. Descriptively: CoreWeave 0.8% (duplicated argument JSON on 119/120 calls) vs Groq 85.8% (94.5% excluding API errors) |
| 3. Llama 3.1 8B S, Groq above peers | **persists**: 18.0% vs 0.0% and 0.0% |
| Llama 3.3 70B T split | **persists**, all four pairs: CoreWeave 58.3%, Novita 59.2%, DeepInfra 99.2%, Groq 93.3%; numbers as strings CoreWeave 41/41, Novita 38/41, DeepInfra and Groq 0 |

21 of 22 re-checked cells were STABLE (within 5 points of the reference, overlapping CIs, both scorings), none CHANGED; the largest move was 1.7 points. The remaining cell is Groq's Llama 3.1 8B T cell, descriptive only under the error rule.

### Where no host-level difference was found

- **Claude Sonnet 5.5** (Anthropic, Amazon Bedrock, Google Vertex global): matched peers on H, T, S and I on 2026-10-18, and T, S and I were stable on 2026-10-28.
- **DeepSeek V4.1 Flash** (DeepInfra fp8, Alibaba, Decart fp4): no labeled cell on 2026-10-18; H and T were 100% on every eligible host. CoreWeave fp8 was not rated (30.6% of requests returned rate-limit errors; threshold 10%).
- **Llama 3.3 70B on H, S and I**: no host-level difference on 2026-10-18.

### Other observations (descriptive; not rated claims)

- **Llama 3.1 8B through DeepInfra (fp8), requests with `tools`.** On 2026-10-18 and again on 2026-10-28, requests that included `tools` were answered with HTTP 200 and no tool call (96 of 96 items that need a call got none). Reported prompt-token counts were a median of 23 (range 16–42) across the 120 T items, against medians of 1,075 on CoreWeave and 790 on Groq for the identical requests. OpenRouter's endpoint listing for this endpoint did not include `tools` in its supported parameters on 2026-10-18 or on 2026-11-05, so the T battery was not rated for it. Our requests did not set `provider.require_parameters`. OpenRouter has confirmed that ignoring unsupported parameters is its documented default behavior, which `provider.require_parameters` turns off. The response body carried no field indicating that a parameter had been ignored (re-run response, 2026-11-05: `examples/deepinfra/example_a/`). We describe this as **documented default behavior with no in-response warning**.
- **Groq upstream tool-call validation.** For both Llama models, some Groq requests ended in an upstream error passed through by OpenRouter rather than a reply, e.g. "tool call validation failed: attempted to call tool 'brave_search' which was not in request.tools". These recurred on the same items across runs. On other hosts, a reply calling an unoffered tool was returned and scored (e.g. `examples/coreweave/example_b/`).
- **Llama 3.1 8B through CoreWeave, no-tool items.** All 24 items that need no tool received a tool call on 2026-10-18 and 2026-10-28, in one example to `multiply`, which was not offered.
- **Novita endpoint.** On 2026-11-05, re-sending the Novita examples returned HTTP 404 "No endpoints found for the request with quantization: bf16"; OpenRouter's public listing for Llama 3.3 70B no longer included Novita at any precision.

### Background tiers (1–5)

Full tables: `results/tier1_summary.md` to `results/tier5_summary.md`.

- **Tiers 1–2 (2026-10-05, local models).** A receiving model reliably acted on a handoff's `answer` field, but under an implicit policy neither Qwen2.5-7B nor Llama-3.1-8B acted on `status` or `confidence`. Under an explicit policy, local Llama-3.1-8B in prose met the preregistered bar (94.8% [92.9, 96.1]); the other three model × format cells were inconclusive.
- **Tier 3 (2026-10-16).** Six frontier and API models all met the explicit-policy bar in both formats (99.7–100%). The Llama-3.1-8B calibration arm on CoreWeave (bf16) gave FAILS (JSON, 57.4%) and inconclusive (prose, 78.5%), against inconclusive and WORKS locally.
- **Tier 4 (2026-10-17).** Llama-3.1-8B on CoreWeave (bf16), DeepInfra (fp8) and Groq: per-row decisions disagreed across hosts on 7.6–10.7% of 3,576 requests, against 0.3% for CoreWeave with itself; explicit-policy compliance on JSON was 57.9% on CoreWeave vs 72.6% and 73.3%. DeepSeek V4 Pro (Alibaba, Baidu fp8) showed no drift, at a 99.5–100% ceiling.
- **Tier 5 (2026-10-17).** Sending the Llama-3.1 default system block explicitly to CoreWeave and DeepInfra reduced their disagreement with Groq only from 7.9% to 6.7% and from 7.6% to 6.1% (preregistered hypothesis rejected); with the block on both, CoreWeave and DeepInfra still disagreed on 8.7% of rows, against 0.1% for CoreWeave with itself.

## Host responses

As of 2026-11-20. All dates are 2026. Responses are summarized, not quoted.

- **CoreWeave:** acknowledged the report on Nov 10. On Nov 19, CoreWeave support (via Weights & Biases) confirmed that all reported issues had been raised as bugs with their engineers. No fix had been reported to us as of Nov 20.
- **Novita:** replied on Nov 6 that the behavior was a model limitation (`json_schema` not supported). Our test was of tool calling, not `json_schema` output, and two other hosts (DeepInfra and Groq) returned schema-valid numeric arguments for the same model and the same requests. The Novita endpoint for this model was no longer listed on OpenRouter by Nov 5.
- **DeepInfra:** automatic acknowledgement on Nov 9. No substantive reply as of Nov 20.
- **OpenRouter:** confirmed that ignoring unsupported parameters is documented default behavior, controlled by `provider.require_parameters`. Our suggestion of a warning in the response was linked to their existing issue on that topic.
- **Groq:** no private contact was reached, so no response.

Any later responses or fixes are not reflected here; a host's current behavior may differ from what is reported above.

## Limits

- **Dated and setting-specific.** Every number holds for its stated date(s), model, host pin, listed precision and settings (temperature 0, no system prompt, single-turn, OpenRouter with fallbacks off). Nothing here extends to other dates, settings, models, tasks or access paths (for example, calling a host directly rather than through OpenRouter).
- **No cause, no intent.** Precision, inference engine, chat template, tool-call parsing and routing cannot be separated by this design. Output patterns (duplicated argument JSON, numbers as strings, missing tool calls) are described, not attributed.
- **Listed, not verified, precision.** No host reported the served quantization; the `quantizations` filter in the request is the only evidence of precision.
- **Small batteries on T, S and I** (100–120 items); CIs are reported throughout. On the original runs only selected response fields were logged, not full HTTP bodies; full bodies exist only for the 2026-11-05 re-runs in `examples/`.
- **Threshold sensitivity.** Several outcomes sat at a preregistered threshold (Groq's 5.0% API-error rate in 6c and in Tier 7's Llama 3.3 70B cell); they are reported as they fell.

## Reproduce

Everything below runs locally; nothing in this section sends a request or needs a key. Python 3.10+.

```sh
cd code
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # jsonschema only
.venv/bin/python test_fidelity_checkers.py     # checker unit tests + consistency sweep over the frozen items
.venv/bin/python check_examples.py             # re-score every example in ../examples/ with check_T
.venv/bin/python fidelity_build_items.py       # optional: regenerate the items from seed 20261018
shasum -a 256 fidelity_items_v1.json           # should print 4fc5defc…5e2ad5
```

- `test_fidelity_checkers.py` should end with `ALL TESTS PASSED`.
- `check_examples.py` reads each example's logged reply and its 2026-11-05 re-run body, scores both with the study's tool-calling checker, and reports any disagreement with the result logged on the original run (0 of 13 on 2026-11-30). Re-runs that returned no reply (the Novita HTTP 404s, the Groq upstream error) are listed as not scored.
- `fidelity_build_items.py` overwrites `fidelity_items_v1.json`; on 2026-11-30 it regenerated a byte-identical file.

`fidelity_checkers.py`, `test_fidelity_checkers.py`, `fidelity_build_items.py` and `fidelity_items_v1.json` are the files as committed on 2026-10-18 before any main-run data. `check_examples.py` was written for this publication on 2026-11-30. Their docstrings use working-repository names: `consumption_v6_fidelity_prereg.md` is `preregistration/tier6_fidelity_prereg.md` here, `consumption_v3_helpers` (the H items) and the runner are not included, and `.venv-api/` was the local virtualenv.

**Re-running against hosts.** No request script is included. To re-send a request, POST an `examples/*/request_body.json` unchanged to `https://openrouter.ai/api/v1/chat/completions` with your own OpenRouter API key in the Authorization header, as OpenRouter's API documentation describes. Keep the key in an environment variable (for example `OPENROUTER_API_KEY`), never in a file you commit. Host behavior may have changed since the dates above, and a re-run's result describes only the date it was sent.

## License

- **Text and data** (all Markdown and JSON files, including `code/fidelity_items_v1.json`): [CC BY 4.0](LICENSE).
- **Code** (the Python files and `requirements.txt` in `code/`): [MIT](code/LICENSE).

Copyright (c) 2026 Aiden Kim and Leesung Dang.
