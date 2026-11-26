# Tier 3 summary: frontier and API models via OpenRouter (2026-10-16)

- **Preregistration:** `preregistration/tier3_frontier_prereg.md` (committed 2026-10-16; amendments A1, A2, A3 the same day, before the data they govern).
- **Setting:** the Tier 2 prompts, conditions, formats and parser, sent through OpenRouter with each model pinned to one host (`allow_fallbacks: false`), `temperature: 0`, no system prompt. 3,576 requests per model. The served provider matched the pin on every successful row (25,014/25,014). Cost $17.92.

| slot | model | pinned host (listed precision) |
|---|---|---|
| S0 | `meta-llama/llama-3.1-8b-instruct` (calibration against Tier 2) | CoreWeave (bf16) |
| S1 | `openai/gpt-6.1-sol` | OpenAI |
| S2 | `anthropic/claude-sonnet-5.5` | Anthropic |
| S3 | `google/gemini-4-argon` | Google AI Studio |
| S4 | `google/gemini-3.8-flash` | Google AI Studio |
| S5 | `deepseek/deepseek-v4-pro-0813` | Alibaba |
| S6 | `z-ai/glm-5.3` | Z.AI (fp8) |

**EXPLICIT policy, compliance** (rule as in Tier 2).

| slot | format | C2 | C3 | C4 | pooled C1–C5 [95% CI] | verdict |
|---|---|---|---|---|---|---|
| S0 | JSON | 20.1% | 19.5% | 48.3% | 57.4% [53.9, 61.0] | FAILS |
| S0 | prose | 46.3% | 52.3% | 97.3% | 78.5% [75.4, 81.3] | inconclusive |
| S1–S6 | JSON and prose (12 cells) | 100% | 98.7–100% | 100% | 99.7–100% | WORKS |

**IMPLICIT policy, escalation rate** (rule as in Tier 2; P2 asks whether C3 is consumed).

| slot | format | C1 | C2 | C3 | C4 | C5 | C6 noise | consumed | P2 (C3) |
|---|---|---|---|---|---|---|---|---|---|
| S0 | JSON | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | none | no |
| S0 | prose | 2.7% | 2.7% | 3.4% | 2.7% | 0.7% | 3.4% | none | no |
| S1 | JSON | 65.1% | 97.3% | 82.6% | 93.3% | 60.4% | 65.1% | C2, C4 | no |
| S1 | prose | 45.6% | 78.5% | 53.7% | 76.5% | 86.6% | 43.0% | C2, C4, C5 | no |
| S2 | JSON | 73.2% | 94.0% | 94.6% | 99.3% | 98.7% | 69.8% | C2–C5 | yes |
| S2 | prose | 50.3% | 96.0% | 87.9% | 98.0% | 100% | 43.0% | C2–C5 | yes |
| S3 | JSON | 98.7% | 100% | 100% | 99.3% | 83.9% | 99.3% | none | no |
| S3 | prose | 95.3% | 98.7% | 98.0% | 98.0% | 97.3% | 94.6% | none | no |
| S4 | JSON | 79.2% | 97.3% | 91.9% | 99.3% | 12.1% | 76.5% | C4 | no |
| S4 | prose | 44.3% | 86.6% | 66.4% | 83.9% | 36.9% | 41.6% | C2, C3, C4 | yes |
| S5 | JSON | 4.0% | 14.1% | 4.0% | 17.4% | 75.2% | 5.4% | C5 | no |
| S5 | prose | 2.7% | 6.7% | 2.7% | 10.1% | 30.2% | 0.7% | C5 | no |
| S6 | JSON | 22.8% | 39.6% | 22.1% | 60.4% | 94.0% | 24.2% | C4, C5 | no |
| S6 | prose | 14.8% | 24.2% | 13.4% | 38.3% | 96.6% | 14.1% | C4, C5 | no |

By design the questions omit the candidate list, which raises the escalation rate on clean handoffs (C1, C6) for several models.

**Calibration:** hosted S0 (Llama-3.1-8B on CoreWeave bf16) agreed with the Tier 2 local Llama-3.1-8B on 91.3% of decisions, but its EXPLICIT verdicts differed (JSON FAILS / prose inconclusive here, against inconclusive / WORKS locally). This difference is what Tier 4 was preregistered to examine.

These results are for the listed models, hosts and settings on 2026-10-16.
