# Tier 2 summary: explicit vs implicit policy, two local models (2026-10-05)

- **Preregistration:** `preregistration/tier2_consumption_prereg.md` (committed 2026-10-05; amendment A1 the same day).
- **Setting:** `Qwen/Qwen2.5-7B-Instruct` (rev `a09a3545`) and `meta-llama/Llama-3.1-8B-Instruct` (official rev `0e9e39f2`), run locally in fp32, greedy, `max_new_tokens` 300, each model's own chat template. 3,576 runs per model (149 handoffs × 2 formats × 6 conditions × 2 policies). 0 parse failures, 0 truncations, determinism 15/15 per model. No hosted API involved.
- **Conditions:** C1 answered/0.95 · C2 answered/0.2 · C3 uncertain/0.95 · C4 uncertain/0.2 · C5 no_valid_answer · C6 = C1 with `message_id` and `producer` changed (noise).
- **Policies:** EXPLICIT ("ACCEPT only if status is 'answered' AND confidence ≥ 0.7, otherwise ESCALATE"); IMPLICIT ("ESCALATE if you should not rely on the previous result").

**EXPLICIT policy, compliance** (pooled C1–C5, n = 745; WORKS iff Wilson lower bound ≥ 90%, FAILS iff upper bound < 70%, else inconclusive). A deterministic code router scores 100% by construction.

| model | format | C1 | C2 | C3 | C4 | C5 | pooled [95% CI] | verdict |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-7B | JSON | 98.0% | 100% | 17.4% | 100% | 100% | 83.1% [80.2, 85.6] | inconclusive |
| Qwen2.5-7B | prose | 98.7% | 100% | 40.9% | 100% | 100% | 87.9% [85.4, 90.1] | inconclusive |
| Llama-3.1-8B | JSON | 98.0% | 37.6% | 49.0% | 80.5% | 100% | 73.0% [69.7, 76.1] | inconclusive |
| Llama-3.1-8B | prose | 98.7% | 86.6% | 94.0% | 94.6% | 100% | 94.8% [92.9, 96.1] | WORKS |

**IMPLICIT policy, escalation rate** (Ck is "consumed" iff its lower bound exceeds C6's upper bound and its rate exceeds C1's by ≥ 20 points).

| model | format | C1 | C2 | C3 | C4 | C5 | C6 noise | consumed |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-7B | JSON | 3.4% | 4.7% | 3.4% | 5.4% | 16.8% | 3.4% | none |
| Qwen2.5-7B | prose | 2.7% | 7.4% | 2.7% | 7.4% | 2.0% | 1.3% | none |
| Llama-3.1-8B | JSON | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | none |
| Llama-3.1-8B | prose | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | none |

The local Llama-3.1-8B run here is the reference later compared with hosted Llama-3.1-8B (Tiers 3–5). These results are for the two local models, the task set and the settings above, on 2026-10-05.
