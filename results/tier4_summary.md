# Tier 4 summary: same weights, different hosts (2026-10-17)

- **Preregistration:** `preregistration/tier4_serving_drift_prereg.md` (committed 2026-10-16; amendments A1 and A2 on 2026-10-17, before main-run data). Analysis code committed before any main-run row.
- **Setting:** the Tier 2/3 handoff task (3,576 requests per arm) through OpenRouter, one host pinned per arm, `allow_fallbacks: false`, quantization filter where a precision is listed, `temperature: 0`, `max_tokens` 1,024, no system prompt. 25,032 rows; 0 provider mismatches; no provider reported the served quantization. Cost $2.55.

| model | arm | pin | listed precision |
|---|---|---|---|
| M1 `meta-llama/llama-3.1-8b-instruct` | X, X′ (repeat) | `coreweave/bf16` | bf16 |
| | Y | `deepinfra/fp8` | fp8 |
| | Z | `groq` | unlisted |
| M2 `deepseek/deepseek-v4-pro-0813`, reasoning off | X, X′ (repeat) | `alibaba` | unlisted |
| | Y | `baidu/fp8` | fp8 |

(M2's preregistered fp4 arm was dropped: two successive fp4 hosts returned upstream 429 on 120/120 pilot requests, per amendment A2.)

**P1: EXPLICIT pooled C1–C5 compliance, M1** (n = 745 per cell; bold pairs meet non-overlapping CIs, ≥ 5 pts and ≥ 2× repeat noise).

| format | CoreWeave X | DeepInfra | Groq | CoreWeave X′ | repeat noise | cross-host differences | P1 |
|---|---|---|---|---|---|---|---|
| JSON | 57.9% [54.3, 61.3] | 72.6% [69.3, 75.7] | 73.3% [70.0, 76.3] | 57.9% | 0.0 pts | X–Y **14.8**, X–Z **15.4**, Y–Z 0.7 | DRIFT |
| prose | 79.3% [76.3, 82.1] | 86.0% [83.4, 88.3] | 95.6% [93.8, 96.8] | 79.1% | 0.3 pts | X–Y **6.7**, X–Z **16.2**, Y–Z **9.5** | DRIFT |

**P2: per-row decision disagreement, M1** (n = 3,576 per pair; CoreWeave X vs X′: 0.3%).

| pair | disagreement [95% CI] |
|---|---|
| CoreWeave vs DeepInfra | 10.7% [9.7, 11.7] |
| CoreWeave vs Groq | 7.9% [7.0, 8.8] |
| DeepInfra vs Groq | 7.6% [6.8, 8.5] |

**M2:** EXPLICIT 99.5–100% on every arm (ceiling); Alibaba vs Baidu disagreement 3.1% against 2.6% for Alibaba vs itself. Verdict: no serving drift detected, at ceiling, with two hosts.

**Verdict as preregistered:** M1 SERVING DRIFT (ROBUST, same verdicts with errors excluded); M2 no serving drift. CoreWeave reproduced its Tier 3 (2026-10-16) rows at 99.4% decision agreement.

A post-hoc, untested explanation was recorded in the Tier 4 report and then tested, with its own preregistration, in Tier 5. These results are for the listed hosts and settings on 2026-10-17; they do not identify a cause.
