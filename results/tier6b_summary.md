# Tier 6b summary: Llama 3.3 70B tool-calling split, first confirmation attempt (2026-10-20/21)

- **Preregistration:** `preregistration/tier6b_f2_split_prereg.md` (committed 2026-10-20 23:27 EDT, before any 6b request).
- **Setting:** `meta-llama/llama-3.3-70b-instruct`, T battery (120 items), pins `coreweave/fp16`, `novita/bf16`, `deepinfra/turbo` (fp8), `groq`; Tier 6 settings; concurrency 2. 8 arms × 120 = 960 requests, 2026-10-20 23:48 to 2026-10-21 00:32 EDT. Cost $0.40.
- **Claim tested:** CoreWeave and Novita (L) each below DeepInfra and Groq (U), on all four cross-group pairs: non-overlapping Wilson 95% CIs, gap ≥ 5 pt, gap ≥ 2× max repeat noise, under both scorings.

| host | primary mean (noise) | sensitivity mean (noise) |
|---|---|---|
| CoreWeave fp16 | 57.5% (0.0 pt) | 57.5% (0.0 pt) |
| Novita bf16 | 60.4% (0.8 pt) | 60.4% (0.8 pt) |
| DeepInfra turbo fp8 | 99.2% (0.0 pt) | 99.2% (0.0 pt) |
| Groq | 81.2% (20.8 pt) | 97.7% (2.3 pt) |

| pair (L–U) | primary diff / 2× noise | sensitivity diff / 2× noise | result |
|---|---|---|---|
| CW–DI | +41.7 / 0.0 | +41.7 / 0.0 | pass |
| CW–GQ | +23.8 / 41.7 | +40.2 / 4.7 | fail (primary, criterion 3) |
| NV–DI | +38.8 / 1.7 | +38.8 / 1.7 | pass |
| NV–GQ | +20.8 / 41.7 | +37.2 / 4.7 | fail (primary, criterion 3) |

**Verdict: NOT CONFIRMED.** Groq's first run had 34 API errors (32 upstream 429 rate limits, 2 upstream tool-call validation errors), against 6 in its second run, which set its primary-scoring repeat noise at 20.8 pt.

Numbers sent as strings: CoreWeave 82/82, Novita 73/82, DeepInfra 0/82, Groq 0/76.
