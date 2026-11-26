# Pinned host requested vs host that served (`provider.order` with `allow_fallbacks: false`)

## All served rows, Tier 6, 6 confirmation, 6c and 7

Counts every logged reply that came back from a host (API errors with no `provider` field are not counted). `provider_served` is the response body's `provider` field.

| model | pin requested | provider_served | served rows | mismatches |
|---|---|---|---|---|
| anthropic/claude-sonnet-5.5 | `amazon-bedrock` | Amazon Bedrock | 2,468 | 0 |
| anthropic/claude-sonnet-5.5 | `anthropic` | Anthropic | 4,596 | 0 |
| anthropic/claude-sonnet-5.5 | `google-vertex/global` | Google | 2,468 | 0 |
| deepseek/deepseek-v4.1-flash | `alibaba` | Alibaba | 2,128 | 0 |
| deepseek/deepseek-v4.1-flash | `coreweave/fp8` | CoreWeave | 1,476 | 0 |
| deepseek/deepseek-v4.1-flash | `decart/fp4` | Decart | 2,081 | 0 |
| deepseek/deepseek-v4.1-flash | `deepinfra/fp8` | DeepInfra | 4,256 | 0 |
| meta-llama/llama-3.1-8b-instruct | `coreweave/bf16` | CoreWeave | 8,272 | 0 |
| meta-llama/llama-3.1-8b-instruct | `deepinfra/fp8` | DeepInfra | 5,924 | 0 |
| meta-llama/llama-3.1-8b-instruct | `groq` | Groq | 4,416 | 0 |
| meta-llama/llama-3.3-70b-instruct | `coreweave/fp16` | CoreWeave | 4,616 | 0 |
| meta-llama/llama-3.3-70b-instruct | `deepinfra/turbo` | DeepInfra | 2,488 | 0 |
| meta-llama/llama-3.3-70b-instruct | `groq` | Groq | 2,574 | 0 |
| meta-llama/llama-3.3-70b-instruct | `novita/bf16` | Novita | 2,482 | 0 |

## The rows in these five bundles, with generation IDs

| bundle example | run | model | pin requested | provider_served | generation_id |
|---|---|---|---|---|---|
| coreweave_a | original 2026-10-28 | meta-llama/llama-3.1-8b-instruct | `coreweave/bf16` | CoreWeave | `gen-1793166500-e9GqBMC7woO98A8xcCNl` |
| coreweave_a | re-run 2026-11-05 | meta-llama/llama-3.1-8b-instruct | `coreweave/bf16` | CoreWeave | `gen-1793924809-ejWv0KYCUUcaWUYuC4us` |
| coreweave_b | original 2026-10-28 | meta-llama/llama-3.1-8b-instruct | `coreweave/bf16` | CoreWeave | `gen-1793166502-w5VjQ1h07xiyxuctBQ1Q` |
| coreweave_b | re-run 2026-11-05 | meta-llama/llama-3.1-8b-instruct | `coreweave/bf16` | CoreWeave | `gen-1793924810-2lNNiFcWxHHoQtTeFSF1` |
| coreweave_c | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `coreweave/fp16` | CoreWeave | `gen-1793168596-ooLz9TN3kXP4XVuS2jLM` |
| coreweave_c | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `coreweave/fp16` | CoreWeave | `gen-1793924810-LiEnnFZAvsEZl0ZiSAgg` |
| deepinfra_a | original 2026-10-28 | meta-llama/llama-3.1-8b-instruct | `deepinfra/fp8` | DeepInfra | `gen-1793167214-tj6jeeJVz41h45QeSqpB` |
| deepinfra_a | re-run 2026-11-05 | meta-llama/llama-3.1-8b-instruct | `deepinfra/fp8` | DeepInfra | `gen-1793924811-1XLQTL5lJ7qlaTDlI8Zg` |
| deepinfra_b | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `deepinfra/turbo` | DeepInfra | `gen-1793168896-d6LRLJ1CSDlo51molpb3` |
| deepinfra_b | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `deepinfra/turbo` | DeepInfra | `gen-1793924814-1g7eHBGR7hIwFUFou1aS` |
| deepinfra_c | original 2026-10-18 | deepseek/deepseek-v4.1-flash | `deepinfra/fp8` | DeepInfra | `gen-1792357097-E0ntWGl2PxF6NNIW8ORa` |
| deepinfra_c | re-run 2026-11-05 | deepseek/deepseek-v4.1-flash | `deepinfra/fp8` | DeepInfra | `gen-1793924815-9TC0hA9fqZ7DXw8pDIN4` |
| groq_a | original 2026-10-28 | meta-llama/llama-3.1-8b-instruct | `groq` | Groq | `gen-1793168128-8lF308xEhVi4sgz7R1h5` |
| groq_a | re-run 2026-11-05 | meta-llama/llama-3.1-8b-instruct | `groq` | Groq | `gen-1793924816-bsEygcUScTGDoOvQfzsP` |
| groq_b | original 2026-10-28 | meta-llama/llama-3.1-8b-instruct | `groq` | — (error, none) | `— (not logged)` |
| groq_b | re-run 2026-11-05 | meta-llama/llama-3.1-8b-instruct | `groq` | — (error, none) | `gen-1793924816-ibQZs9RDLUIrMAzOpJR4` |
| groq_c | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `groq` | Groq | `gen-1793169085-xwi63qAcNnG0wpMBgMED` |
| groq_c | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `groq` | Groq | `gen-1793924817-d0lmApkfsLnMCHTCX5mJ` |
| novita_a | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | Novita | `gen-1793168748-yd692mtWPqTWgVZuTIAq` |
| novita_a | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | — (error, none) | `— (none returned)` |
| novita_b | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | Novita | `gen-1793168749-isO5KggJn39bmAXNZGGy` |
| novita_b | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | — (error, none) | `— (none returned)` |
| novita_c | original 2026-10-28 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | Novita | `gen-1793168655-44yXNhiYsOxFDo9bdJiG` |
| novita_c | re-run 2026-11-05 | meta-llama/llama-3.3-70b-instruct | `novita/bf16` | — (error, none) | `— (none returned)` |
