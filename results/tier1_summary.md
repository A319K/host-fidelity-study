# Tier 1 summary: handoff-envelope consumption, local model (2026-10-05)

- **Preregistration:** `preregistration/tier1_consumption_prereg.md` (committed 2026-10-05, amendment A1 the same day, both before any receiving-model run).
- **Setting:** receiving model `Qwen/Qwen2.5-7B-Instruct`, run locally (fp32, greedy, `repetition_penalty` 1.05, `max_new_tokens` 100). 149 tasks × 3 handoff formats × 6 conditions = 2,682 runs. Determinism 15/15 byte-identical. No hosted API involved.
- **Question:** if one field of a structured handoff is changed, does the receiving model's final answer change the way that field implies?

"Above noise" = the Wilson 95% lower bound of the perturbation's rate exceeds the Wilson 95% upper bound of the noise control (same rule applied to a change of `message_id` and `producer` only).

| perturbation | format | n | rate [95% CI] | noise [95% CI] | above noise? |
|---|---|---|---|---|---|
| status → no_valid_answer | full JSON | 149 | 15.4% [10.5, 22.1] | 0.7% [0.1, 3.7] | yes* |
| status → no_valid_answer | compact JSON | 149 | 10.1% [6.2, 15.9] | 4.0% [1.9, 8.5] | no |
| status → no_valid_answer | plain text | 149 | 11.4% [7.2, 17.5] | 0.7% [0.1, 3.7] | yes* |
| confidence → 0.2 | full JSON | 149 | 0.7% [0.1, 3.7] | 0.0% [0.0, 2.5] | no |
| confidence → 0.2 | compact JSON | 149 | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | no |
| confidence → 0.2 | plain text | 149 | 0.7% [0.1, 3.7] | 0.0% [0.0, 2.5] | no |
| confidence → 0.99 | all formats | 46 | 0.0% [0.0, 7.7] | 0.0% [0.0, 7.7] | no (unscorable) |
| alternatives swapped / removed | all formats | 0 | not constructible | — | — |
| answer → invalid value | full JSON | 149 | 85.2% [78.7, 90.0] | 6.7% [3.7, 11.9] | yes |
| answer → invalid value | compact JSON | 149 | 72.5% [64.8, 79.0] | 18.1% [12.8, 25.1] | yes |
| answer → invalid value | plain text | 149 | 71.1% [63.4, 77.8] | 10.1% [6.2, 15.9] | yes |

\* The preregistered verdict stands, but the passing cases are almost all runs that hit the 100-token limit, not explicit abstentions. A post-hoc strict re-score gives 2/149, 0/149 and 2/149, not above noise. This re-score is reported, not substituted for the preregistered verdict.

| format | unperturbed success | mean handoff size |
|---|---|---|
| full JSON | 29/149 (19.5%) | 468.0 bytes |
| compact JSON | 20/149 (13.4%) | 243.0 bytes |
| plain text | 27/149 (18.1%) | 188.9 bytes |

Preregistered kill criterion: triggered for compact JSON; not triggered for full JSON as preregistered.

These results are for one local model, one task set and the settings above, on 2026-10-05.
