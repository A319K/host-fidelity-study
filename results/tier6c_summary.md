# Tier 6c summary: Llama 3.3 70B tool-calling split, corrected noise rule (2026-10-21)

- **Preregistration:** `preregistration/tier6c_f2_split_prereg.md` (committed 2026-10-21 01:40 EDT, before any 6c request; new data only).
- **Rule changes fixed in advance:** repeat noise measured on served replies only; an arm with > 5% API errors is re-run once in full and the re-run replaces it (if the re-run is also > 5%, that host is descriptive only); Groq at concurrency 1. Scoring, CIs and the ≥ 5 pt and ≥ 2× noise criteria are unchanged from 6b.
- **Setting:** as Tier 6b. Main run 2026-10-21, 01:45–02:43 EDT. 1,080 rows. Cost $0.47.

| arm | API errors | outcome |
|---|---|---|
| GQ1 | 7/120 (5.8%) | over 5%, re-run |
| GQ1 re-run | 6/120 (5.0%) | not over 5%, Groq eligible; replaces GQ1 |
| GQ2 | 6/120 (5.0%) | not over 5%, no re-run |
| all other arms | 0 | |

Both Groq values sit exactly on the threshold; one more error in either arm would have changed the outcome.

| host | primary mean [95% CI] | sensitivity mean | served-only noise |
|---|---|---|---|
| CoreWeave fp16 | 57.5% [51.2, 63.6] | 57.5% | 0.0 pt |
| Novita bf16 | 60.0% [53.7, 66.0] | 60.0% | 1.7 pt |
| DeepInfra turbo fp8 | 99.2% [97.0, 99.8] | 99.2% | 0.0 pt |
| Groq | 92.1% [88.0, 94.9] | 96.9% | 0.9 pt |

| pair (L–U) | primary diff / 2× noise | sensitivity diff / 2× noise | result |
|---|---|---|---|
| CW–DI | +41.7 / 0.0 | +41.7 / 0.0 | pass |
| CW–GQ | +34.6 / 1.8 | +39.4 / 1.8 | pass |
| NV–DI | +39.2 / 3.3 | +39.2 / 3.3 | pass |
| NV–GQ | +32.1 / 3.3 | +36.9 / 3.3 | pass |

**Verdict: CONFIRMED.**

| host | numbers sent as strings | failure reasons (both runs) |
|---|---|---|
| CoreWeave | 82/82 (100%) | `args_schema_invalid` 100, `unexpected_tool_call` 2 |
| Novita | 74/82 (90.2%) | `args_schema_invalid` 86, `unexpected_tool_call` 10 |
| DeepInfra | 0/82 | `unexpected_tool_call` 2 |
| Groq | 0/83 | `api_error` 12 (all upstream `tool_use_failed`), `unexpected_tool_call` 7 |

Groq's upstream tool-call validation errors: 14 of 16 logged messages name the tool, and each names `brave_search`, which was not offered. They recur on the same items across runs.

| host | Tier 6 (2026-10-18) | 6b (2026-10-20) | 6c (2026-10-21) |
|---|---|---|---|
| CoreWeave | 57.5% | 57.5% | 57.5% |
| Novita | 59.2% | 60.4% | 60.0% |
| DeepInfra | 99.2% | 99.2% | 99.2% |
| Groq | 91.7% | 81.2% | 92.1% |
