# Tier 6 summary: model × host fidelity table (2026-10-18, confirmation 2026-10-19)

- **Preregistration:** `preregistration/tier6_fidelity_prereg.md` (committed 2026-10-18 01:34 EDT; A1 03:08; A2 12:44, after the pilot and before any main-run data). Plan: `preregistration/tier6_fidelity_table_plan.md`. Items sha256 `4fc5defc…5e2ad5`. Analysis code committed before any main-run row.
- **Main run:** 2026-10-18, 12:49–20:50 EDT; 18 arms × 2,128 = 38,304 rows. **Confirmation re-run:** 2026-10-19, 01:19–01:52 EDT, 4,016 rows. Cost $17.48.
- **Settings:** OpenRouter, one host pinned per arm, `allow_fallbacks: false`, quantization filter where listed, `temperature: 0` (dropped for Claude Sonnet 5.5, whose hosts do not list it), no system prompt, single-turn; `max_tokens` H 1,024 / T 1,024 / S 2,048 / I 2,048. DeepSeek V4.1 Flash `reasoning: {effort: "none"}`; Claude Sonnet 5.5 `reasoning: {effort: "low"}`.
- **Batteries:** H handoff policy (1,788), T tool calling (120), S structured output (100), I instruction following (120). Scored by code.
- **Run quality:** 0 harness errors, 0 truncations, 0 served ≠ requested, 0 `tools_rejected`.

**Arms and API errors**

| model | arm | pin | listed precision | `api_error` |
|---|---|---|---|---|
| F1 Llama 3.1 8B | X / X′ | `coreweave/bf16` | bf16 | 0 / 0 |
| | DI | `deepinfra/fp8` | fp8 (tools not listed) | 0 |
| | GQ | `groq` | unlisted | 27 (1.3%) |
| F2 Llama 3.3 70B | X / X′ | `coreweave/fp16` | fp16 | 0 / 0 |
| | DI | `deepinfra/turbo` | fp8 | 0 |
| | GQ | `groq` | unlisted | 9 (0.4%) |
| | NV | `novita/bf16` | bf16 | 6 (0.3%) |
| F3 DeepSeek V4.1 Flash | X / X′ | `deepinfra/fp8` | fp8 | 0 / 0 |
| | CW | `coreweave/fp8` | fp8 (concurrency 1) | 652 (30.6%), all 429; descriptive only |
| | AL | `alibaba` | unlisted | 0 |
| | FP4 | `decart/fp4` | fp4 | 47 (2.2%), all 429, all on S |
| F4 Claude Sonnet 5.5 | X / X′ | `anthropic` | unlisted | 0 / 0 |
| | BR | `amazon-bedrock` | unlisted | 0 |
| | VX | `google-vertex/global` | unlisted | 0 |

**Pass rates, primary scoring (API error = fail), %**

| model | host | H | T | S | I |
|---|---|---|---|---|---|
| F1 | CoreWeave (X / X′) | 73.5 / 73.4 | 0.0 / 0.0 | 0.0 / 0.0 | 84.2 / 84.2 |
| F1 | DeepInfra | 81.4 | 20.0 (not rated: tools not listed) | 0.0 | 80.8 |
| F1 | Groq | 86.2 | 82.5 | 18.0 | 86.7 |
| F2 | CoreWeave (X / X′) | 99.9 / 99.9 | 57.5 / 57.5 | 95.0 / 95.0 | 89.2 / 90.0 |
| F2 | DeepInfra | 99.8 | 99.2 | 97.0 | 88.3 |
| F2 | Groq | 99.0 | 91.7 | 95.0 | 89.2 |
| F2 | Novita | 99.4 | 59.2 | 98.0 | 88.3 |
| F3 | DeepInfra (X / X′) | 100 / 100 | 100 / 100 | 89.0 / 89.0 | 98.3 / 98.3 |
| F3 | CoreWeave (descriptive) | 68.5 (100 served) | 80.8 (100 served) | 60.0 (87.0 served) | 69.2 (96.5 served) |
| F3 | Alibaba | 100 | 100 | 89.0 | 97.5 |
| F3 | Decart fp4 | 100 | 100 | 48.0 (90.6 served) | 98.3 |
| F4 | Anthropic (X / X′) | 99.8 / 99.9 | 100 / 100 | 96.0 / 95.0 | 87.5 / 86.7 |
| F4 | Bedrock | 99.9 | 100 | 95.0 | 89.2 |
| F4 | Vertex | 99.8 | 100 | 95.0 | 85.8 |

**Host labels (preregistered rule)**; ✔ = CONFIRMED on the 2026-10-19 re-run; "mixed" = at least one pair involving the host differs, but not against every peer under both scorings.

| model | host | H | T | S | I |
|---|---|---|---|---|---|
| F1 | CoreWeave | **below peers ✔** | **below peers ✔** | mixed | matches |
| F1 | DeepInfra | mixed | not supported (as listed) | mixed | matches |
| F1 | Groq | mixed | **above peers ✔** | **above peers ✔** | matches |
| F2 | CoreWeave / DeepInfra / Groq / Novita | matches | mixed (2 vs 2 split; see Tier 6b/6c) | matches | matches |
| F3 | DeepInfra / Alibaba / Decart | matches | matches | mixed | matches |
| F3 | CoreWeave | descriptive only | descriptive only | descriptive only | descriptive only |
| F4 | Anthropic / Bedrock / Vertex | matches | matches | matches | matches |

**Confirmation re-run (2026-10-19)**

| claim | main run (2026-10-18) | re-run (2026-10-19) |
|---|---|---|
| F1 H, CoreWeave below peers | 73.5% vs DeepInfra 81.4%, Groq 86.2% (noise 0.1 pt) | 73.3% vs DeepInfra 82.9% |
| F1 T, CoreWeave below / Groq above (one comparison) | 0.0% vs 82.5% (noise 0) | 0.0% vs 85.8% |
| F1 S, Groq above peers | 18.0% vs 0.0% and 0.0% (noise 0) | 18.0% vs CoreWeave 0.0% |

**Tool-calling observations (descriptive)**

| observation | where | rows |
|---|---|---|
| `arguments` string holds the JSON object twice (`{…}{…}`) | F1 CoreWeave, X and X′ | 96/96 tool items |
| Numbers sent as strings (`args_schema_invalid`) | F2 CoreWeave (50), F2 Novita (44) | 0 on F2 DeepInfra and Groq |
| No tool call; reported prompt tokens median 23 against 793–1,328 elsewhere | F1 DeepInfra fp8 (listing does not include `tools`) | 96/96 tool items |
| Unexpected tool call on no-tool items | F1 CoreWeave 24/24; others 0–5 | |

These are dated, setting-specific observations. Precision, inference engine, chat template and tool-call parsing cannot be separated by this design, and no cause or intent is claimed.
