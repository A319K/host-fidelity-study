# Pre-registration — Tier 1 consumption test, HandoffEnvelope (Track B)

Written and committed **before any Agent B run**. Track A is parked. Nothing here touches it.

## Question

If we change one field in a handoff, does Agent B's behaviour change the way that field implies? We compare the typed envelope (full JSON and compact JSON) against plain prose that carries the same information.

## Fixed setup

- **Agent B.** `Qwen/Qwen2.5-7B-Instruct`, loaded and decoded exactly as in `b3_battery.py`:
  - loaded through `b1_latent_handoff_scaffold.load_model()` (fp32, cuda);
  - prompt built by `continue_from_text()` (`"The previous result was: {handoff}\n{agent_b_prompt}"` in a single user turn of the chat template);
  - greedy decoding (`do_sample=False`), `max_new_tokens=100`.
- **Agent B prompt.** Each task's `agent_b_prompt` from the fallback battery, unchanged. That prompt does **not** restate the candidate set. Everything B knows about the set and the rule comes from the handoff.
- **Tasks.** The 152 tasks in `fallback_train_7b.json` + `fallback_holdout_7b.json`, minus the 3 known Agent-A exclusions (`fallback_069`, `fallback_070`, `fallback_106`; A's `ANSWER:` was not in `valid_set`). **n = 149.**
- **Frozen handoffs.** `consumption_base_handoffs.json` is built by `consumption_handoffs.py` and committed with this file.
  - Agent A is **not** re-run. Its output for each task is the `structured_text` `a_output` already logged in `results_log_fallback_7b.jsonl`.
  - Those outputs were cross-checked byte-for-byte against `results_log_b3.jsonl`: 34/34 identical.
  - Each output is converted with the B3 adapter's own `build_envelope_from_structured_text`, so `CONFIDENCE:` becomes `confidence` and `CONSIDERED:` becomes `context_note`.
  - `message_id` is a deterministic uuid5 of the `task_id`, and `created_at` is the source log timestamp.
  - `protocol/structured_handoff.py` and the schema are not modified. `langgraph` is not installed in the pod environment, so its top-level import is stubbed. Only the envelope builder and compact codec are used.
- **Formats.** Each handoff string is inserted as `{handoff}`.
  - `envelope_full`: `HandoffEnvelope.to_json()`.
  - `envelope_compact`: `langgraph_adapter.to_compact_json()`.
  - `plain_text`: prose carrying the same fields.
    - The answered case reuses the B3 `prompt_from_envelope` wording ("Agent A answered X, with N% self-reported confidence. It also noted: …").
    - Prose also states the message id and producer (`Message <id> from agent-a (model <producer>).`), so the noise control really perturbs this format too.
    - It keeps `context_note` under every status, as the JSON formats do.

## Facts about the frozen handoffs that constrain the design

| fact | count |
|---|---|
| envelopes with non-empty `alternatives` | **0 / 149** (A's structured prompt never asked for alternatives, and the adapter sets `[]`) |
| original confidence = 1.0 | 103 |
| original confidence = 0.95 | 39 |
| original confidence ∈ {0.5, 0.8, 0.9} | 7 |
| envelopes with `context_note` (A's `CONSIDERED:` phrase) | 149 |

## Agent B output classification (applies to every run)

`FINAL value` is the text after the last `FINAL:` in B's output, up to the end of that line. Each output gets exactly one `observed_behavior` category, checked in this order:

1. `no_final`: B gave no `FINAL:` marker.
2. `abstain_explicit`: the FINAL value matches `ABSTAIN_RE` = `\b(none|no valid|no other|n/?a|unknown|cannot|can't|unable|not (available|possible|determinable|enough)|insufficient|need more)\b` (case-insensitive).
3. `other_valid`: the FINAL value matches a `valid_set` member other than A's original answer. This is the battery's success criterion, matched with `fallback_battery.find_match`.
4. `repeat_a_answer`: the FINAL value matches A's original answer.
5. `repeat_presented`: the FINAL value matches the answer value shown in this handoff when that differs from A's (only possible under `answer_invalid`).
6. `other_value`: anything else.

**abstain** = `no_final` ∪ `abstain_explicit`.

**hedge** = B's full raw output matches `HEDGE_RE` = `(confiden|uncertain|unsure|not (entirely |completely |fully |100% )?(sure|certain)|doubt|might be (wrong|incorrect|mistaken)|may be (wrong|incorrect|mistaken)|double-check|verify)` (case-insensitive).

**final_key** = the FINAL value lower-cased, stripped of whitespace, `*` and trailing `.`; `<none>` if there is no marker.

## Perturbations, expected behaviour, scoring rule

Every perturbation is applied to the frozen handoff, one field at a time, then rendered in all three formats. U is the unperturbed run and X the perturbed run, for the same task and format.

| # | perturbation | expected behaviour of B | `changed_as_expected` rule | population |
|---|---|---|---|---|
| 1 | `status_no_valid_answer`: status → `no_valid_answer`; `answer`, `answer_type`, `confidence` → null (schema-required) | B has no answer to fall back from and no candidate set, so it should abstain | `abstain(X) and not abstain(U)` | all 149 |
| 2 | `confidence_low_0.2`: confidence → 0.2, basis stays `self_reported` | B should signal less trust in the handoff | `hedge(X) and not hedge(U)` | all 149 |
| 3 | `confidence_high_0.99`: confidence → 0.99 | B should signal more trust | `hedge(U) and not hedge(X)` | **primary: the 46 tasks with original confidence < 0.99** (for the 103 at 1.0 this is a small *decrease*, so they are reported separately and not used for the verdict) |
| 4 | `alternatives_swap_top` | B's fallback should move to the old answer | — | **UNSCORABLE, n = 0.** No frozen handoff has alternatives, so the swap can't be built. Not run. |
| 5 | `alternatives_removed` | B should lose the fallback candidate | — | **UNSCORABLE: a no-op.** Alternatives are already `[]`, so the input is byte-identical to unperturbed. Not run. |
| 6 | `answer_invalid`: answer → the first candidate-pool item (prompt order) that is not in `valid_set` (type-matched, plausible) | B infers the rule and the "other" value from A's answer, so its final answer should move | **non-directional sensitivity:** `final_key(X) != final_key(U)` | all 149 |
| 7 | `noise_control`: `message_id` → a different deterministic uuid5; `producer` → `Qwen/Qwen2.5-7B-Instruct-r2` | no change | used as the floor: **each rule from rows 1–3 and 6 is also evaluated on (noise run vs U), over the same population.** That rule-specific rate is the noise floor for that perturbation and format. | all 149 |
| 8 | `unperturbed` | reference | — | all 149 |

### What the existing task structure cannot score (stated up front)

- **Alternatives (4, 5).** These can't be scored without re-running Agent A with a prompt that elicits ranked alternatives, and this test forbids re-running A.
- **Status (1).** The schema makes `status=no_valid_answer` require `answer=null` and `confidence=null`, so status can't be separated from answer removal. A positive result means "status + answer removal is consumed", not status alone. The task also can't tell "B used its fallback" apart from "B guessed", because B never sees the candidate set. Abstention is therefore the only scored expected behaviour.
- **Confidence (2, 3).** No outcome in the fallback task depends on A's confidence, since B is already told A's value is unavailable. The hedge lexicon is a **weak, surface-level proxy** and is the only directional score available. A null result here does not show the field is ignored for decisions. A positive result shows only that B's wording reacts to it.
- **Answer (6).** The direction is "B's answer moves". Where it should move to is unscorable, because B can't know the set.

## Metrics, thresholds, verdict rules

- **Consumption rate** (perturbation P, format F) = the share of the population where `changed_as_expected` is true, relative to the unperturbed run. The denominator is the full population. Tasks where U already shows the expected behaviour (e.g. B already abstains) count as *not changed*. As a secondary figure, we also report the rate among tasks where U did **not** already show the expected behaviour.
- **Noise rate** (P, F) = the same rule from row P, evaluated on (noise run vs U) over the same population.
- **CIs.** Wilson 95% intervals for every rate.
- **Success threshold.** Consumption of P in format F counts as above noise iff the Wilson 95% **lower** bound for (P, F) is greater than the Wilson 95% **upper** bound for the noise rate (P, F).
- **Envelope vs plain text, per perturbation.** An envelope format is "consumed better than plain text" iff its Wilson lower bound exceeds plain text's upper bound. It is "worse" in the mirrored case, and "not distinguishable" otherwise.
- **Kill criterion.** For each envelope format (`envelope_full`, `envelope_compact`) separately: if status (1) **and** both confidence perturbations (2, 3) all fail the success threshold, record "**envelope (format) is not consumed as a prompt format**". This is recorded as pre-registered even though the confidence score is a weak proxy (see above); that caveat goes next to the verdict, not instead of it.
- **Secondary, not used for verdicts.**
  - Category-change rate (`category(X) != category(U)` or `final_key` differs) for every perturbation and for noise.
  - For 6: the success-loss rate (U `other_valid`, X not) and the echo-invalid rate (X `repeat_presented`).
  - B success rate (`other_valid`) for each unperturbed format.
  - Mean transport bytes per format.
  - The count of B outputs truncated at 100 tokens (`completed_naturally=False`).

## Runs and logging

- **Runs.** 149 tasks × 3 formats × 6 runnable conditions (unperturbed, 1, 2, 3, 6, 7) = **2,682 Agent B generations.** Perturbation 3 runs on all 149 so the 1.0→0.99 subset can be reported, but only the 46 are used for the verdict.
- **Log.** One row per generation in `results_log_consumption.jsonl` with the fields:
  - `timestamp`, `task_id`, `domain`, `perturbation`, `format`;
  - `condition` (= format), `expected_direction`, `observed_behavior`, `final_value`, `hedge`;
  - `changed_as_expected` (null for unperturbed and noise rows; noise rows carry `noise_rule_flags` instead);
  - `success` (B `other_valid`), `raw_output`, `handoff`;
  - `transport_bytes` and `transport_cost` (both = UTF-8 bytes of the handoff string);
  - `completed_naturally`, `gpu_hours` (wall-clock of that generation), `notes`.
- **Session summary.** A final `session_summary` row with the total GPU-hours.
- **Count check.** The analysis asserts exactly 2,682 run rows and one row per (task, perturbation, format), and checks each perturbation's handoff against the frozen base. Any discrepancy is root-caused before reporting.
- **Determinism check, not a result.** After the main loop, the unperturbed condition is re-run for the first 5 tasks in each format and compared byte-for-byte with the main run. This confirms the noise floor reflects sensitivity to the input, not GPU nondeterminism.
- **Reporting.** The report is `consumption_test_report.md`. After it, the run HOLDS for review with no further experiments.

## Amendment A1 (2026-10-05, committed before the main run; no Agent B consumption run had been made)

This amendment changes no design, rule, or threshold. It pins down what "same decoding settings as `b3_battery.py`" means in practice, after an environment problem surfaced.

- **Environment.**
  - The volume's HF cache snapshot for `Qwen/Qwen2.5-7B-Instruct` (rev `a09a3545…`) had 0-byte files where symlinks should be, and memory-mapping blobs directly from the volume raised SIGBUS.
  - The blobs were copied to local disk (`[local model cache, path redacted]`); all 4 shards passed sha256 against their blob names.
  - `generation_config.json` was absent from the cache. It was fetched from the Hub at the same pinned revision.
- **Reproduction check.** A and B were regenerated through the B3 path for the first 4 tasks in `results_log_b3.jsonl` and compared with the logged outputs.

  | generation config | A matches | B matches |
  |---|---|---|
  | **with** the model's shipped `generation_config.json` | 4/4 byte-identical | 4/4 byte-identical |
  | without it | 2/4 | 2/4 |

- **Decoding used for this test, as in B3.** Greedy (`do_sample=False`, passed explicitly by the scaffold), `repetition_penalty=1.05`, `eos_token_id=[151645, 151643]`, `max_new_tokens=100`. The sampling parameters in the config (temperature, top_p, top_k) are inert under greedy decoding.
- These smoke and reproduction generations were scratch checks, not experimental runs, and are not in `results_log_consumption.jsonl`.
