# Tier 5 summary: explicit default system block (2026-10-17)

- **Preregistration:** `preregistration/tier5_template_prereg.md` (committed 2026-10-17; amendment A1 the same day, before main-run data). Analysis code committed before any main-run row.
- **Question (preregistered H1):** if the Llama-3.1 default system block (`'Cutting Knowledge Date: December 2023\nToday Date: 26 Jul 2024\n\n'`) is sent explicitly to CoreWeave and DeepInfra, does their Tier 4 disagreement with Groq close? **H2:** with that block on both, do CoreWeave and DeepInfra still differ?
- **Setting:** `meta-llama/llama-3.1-8b-instruct`, the Tier 4 M1 pins and settings, 4 arms × 3,576 = 14,304 rows. Groq was sent no system message (its reported prompt length already matched the block). Manipulation check: PASS on 3,565/3,565 paired rows (prompt-token counts within one token of the expected values). Cost $0.46.

| arm | pin | system message |
|---|---|---|
| CW_S | `coreweave/bf16` | the block |
| DI_S | `deepinfra/fp8` | the block |
| GQ_N | `groq` | none |
| CW_S′ | `coreweave/bf16` | the block (repeat control) |

**H1** (needed D5 ≤ 0.5 × D4 and no P1 drift for both pairs; D = per-row disagreement):

| pair | Tier 5 (D5) | Tier 4 (D4) | D5 / D4 | result |
|---|---|---|---|---|
| CW_S vs GQ_N | 6.7% [5.9, 7.6] | 7.9% [7.0, 8.8] | 0.85 | gap not closed |
| DI_S vs GQ_N | 6.1% [5.4, 6.9] | 7.6% [6.8, 8.5] | 0.80 | gap not closed |

**H1 REJECTED (ROBUST).**

**H2:** CW_S vs DI_S disagreement 8.7% [7.8, 9.7], against 0.1% [0.1, 0.3] for CW_S vs CW_S′.

| format | CW_S | DI_S | difference | repeat noise | P1 rule met |
|---|---|---|---|---|---|
| JSON | 58.1% [54.5, 61.6] | 72.8% [69.4, 75.8] | 14.6 pts | 0.0 pts | yes |
| prose | 84.7% [81.9, 87.1] | 85.4% [82.6, 87.7] | 0.7 pts | 0.4 pts | no |

**RESIDUAL DRIFT PRESENT (ROBUST).** GQ_N reproduced Tier 4 Groq at 99.9% decision agreement.

This test shows that, on 2026-10-17 with these settings, adding the default system block did not remove the host differences. The design cannot separate the remaining candidates (precision, inference engine, sampling, or residual single-token prompt differences), and no cause is claimed.
