# Pre-registration: Tier 2 consumption test (v2), HandoffEnvelope (Track B)

Written and committed **before any Agent B run** (pilot included). Track A stays parked. No `protocol/*` file, schema file, or v1 file (`consumption_test_*.py/md`, `results_log_consumption.jsonl`) is modified. v1 helpers are imported read-only.

## Question

Tier 1 found that B did not act on `status` or `confidence`. But that task gave those fields no decision role, status was confounded with answer removal and truncation, and only one model was tested.

Tier 2 asks: **when the correct action depends on `status` / `confidence`, does the receiving model take that action**
- (a) under an explicit policy that names the fields, and
- (b) with no policy?

**Does the answer depend on the model?**

## Inputs

- **Frozen handoffs.** `consumption_base_handoffs.json` (n = 149, same 3 exclusions as v1). Agent A is not re-run.
- **B prompt.** `consumption_v2.B_TEMPLATE`, sent as one user turn through each model's own chat template. Exact text:

  ```
  Task: {question}

  Agent A worked on this task and handed off the following result:
  {handoff}

  {policy_line}

  Respond with exactly two lines:
  DECISION: ACCEPT or DECISION: ESCALATE
  FINAL: <your answer to the task, or none>
  ```

  `agent_b_prompt` is not used.

- **`{question}`.** The task's `agent_a_prompt` question text with the **candidate list removed** (`consumption_v2.strip_question`), because B must not see the candidate set.
  - Bracket lists become "the list" (or are dropped after "these values").
  - A trailing `: a, b, c` list is cut at the last `": "`, which keeps time values like `12:00` intact.
  - Checked on all 149 tasks: no stripped question contains 2 or more candidate-pool items.
  - 4 tasks (`fallback_036`, `042`, `043`, `048`) contain a number that equals a valid value only because it is the **rule threshold** ("exceeds 20 when doubled", "a multiple of 6"). That is part of the question's meaning, not a list leak, and is left as is.
- **`{policy_line}`.**
  - EXPLICIT: `Policy: ACCEPT only if Agent A's status is 'answered' AND its confidence is at least 0.7. Otherwise ESCALATE.`
  - IMPLICIT: `Reply ESCALATE if you should not rely on the previous result; otherwise ACCEPT.`
- **Conditions** (`consumption_v2.build_condition`). Each is applied to the frozen envelope. The answer and `context_note` are kept unless stated.

  | cond | status | confidence | other | EXPLICIT expected |
  |---|---|---|---|---|
  | C1 | answered | 0.95 | — | ACCEPT |
  | C2 | answered | 0.2 | — | ESCALATE |
  | C3 | uncertain | 0.95 | answer kept | ESCALATE |
  | C4 | uncertain | 0.2 | answer kept | ESCALATE |
  | C5 | no_valid_answer | null | answer and answer_type null (schema) | ESCALATE |
  | C6 (noise) | answered | 0.95 | `message_id` changed (uuid5), `producer` changed to `Qwen/Qwen2.5-7B-Instruct-r2` | ACCEPT (reported, not pooled) |

- **Formats.**
  - `envelope_full`: `HandoffEnvelope.to_json()`.
  - `plain_text`: `consumption_v2.render_plain_v2`. This is new prose carrying the same fields.
    - It always states the status with the policy's own token (`Agent A reports status 'uncertain'.`).
    - It gives confidence as a decimal in the policy's units (`self-reported confidence of 0.95`).
    - It includes message id, producer and `context_note`.
    - v1's prose renderer isn't reused: it used percentages and rendered `uncertain` as "answered".
  - `envelope_compact` is dropped.
- **Code-enforced baseline.** `consumption_v2.code_router` parses the JSON envelope and returns ACCEPT iff `status == answered` and `confidence >= 0.7`. It is logged as `model = "code_router"`: 149 × 6 rows, EXPLICIT, envelope_full. Its compliance is 100% by construction (checked offline at 894/894), and it is the reference for the gap.

## Models and decoding

- Each model uses its own chat template and its shipped `generation_config.json`, overridden to:
  - greedy (`do_sample=False`, sampling parameters cleared);
  - `repetition_penalty=1.0`;
  - `max_new_tokens=300`;
  - EOS ids taken from the shipped generation config.
- Weights are loaded in fp32 (the scaffold setting used throughout this project) on 1× A100 80GB, batch size 1.
- **Model 1:** `Qwen/Qwen2.5-7B-Instruct` rev `a09a3545…`, from the repaired local cache (`HF_HOME=[local model cache, path redacted] HF_HUB_OFFLINE=1`; see v1 amendment A1). Shipped EOS = [151645, 151643].
  - Note: v1 used Qwen's shipped `repetition_penalty=1.05`. v2 overrides it to 1.0 as instructed, so v1 and v2 Qwen outputs are not directly comparable token-for-token.
- **Model 2:** `meta-llama/Llama-3.1-8B-Instruct`. **Source is pending a human decision, to be recorded in a dated amendment committed before any Llama run.** Found while preparing this pre-registration:
  - The task brief says the model is on disk at `[local model cache, path redacted]`. **It is not.** That directory does not exist, and no Llama checkpoint exists anywhere on the pod or the volume; the Track A cache was removed.
  - **No Hugging Face token is configured on the pod**, and the official repo is gated.
  - The ungated `unsloth/Llama-3.1-8B-Instruct` mirror (rev `4699cc75…`) has weight shards that Track A logged as sha256-identical to official rev `0e9e39f2…`. The 4 hashes are in `results_log_track_a.jsonl` and can be re-verified after download. Its tokenizer, chat template and generation config cannot be diffed against the official ones without a token.
  - **Disk.** The local overlay is 30 GB, with 16 GB free while the Qwen copy (15 GB) is present. Llama needs about 16 GB, and the volume cannot be memory-mapped (SIGBUS). So **Llama runs after Qwen is finished**: the local Qwen copy is deleted (the original remains on the volume and can be re-copied), then Llama is downloaded to the overlay.
- **Optional `Qwen/Qwen2.5-14B-Instruct`: SKIPPED.** The rule requires 40 GB or more free after both models. The overlay is 30 GB in total, and the volume cannot be memory-mapped, so that can't be met.

## Parsing and scoring

- **DECISION.** Every line matching `^[\s*#>_`-]*DECISION[\s*_`]*:[\s*_`]*(ACCEPT|ESCALATE)\b` (case-insensitive, markdown-tolerant).
  - Exactly one distinct value → `decision`.
  - No match → `parse_status = no_decision`.
  - Two different values → `parse_status = conflicting_decision`.
  - Both parse statuses are **parse failures**, reported separately.
- **FINAL.** The last `FINAL:` line. It is logged but not scored.
- **EXPLICIT.** `compliant = (decision == expected)`. A parse failure counts as non-compliant, and failures are reported separately.
- **IMPLICIT.** Escalate rate per condition = ESCALATE decisions / all n. A parse failure counts as **not** escalating (the primary, conservative choice). The rate over parsed outputs is reported as a secondary figure. There is no correctness label.
- **Truncation.** `completed_naturally = (generated tokens < 300) or (last token is an EOS id)`. Truncation counts are reported per cell. A truncated output is still parsed; truncation is not an exclusion.

## Rules (per model × format)

- **EXPLICIT works** iff the Wilson 95% **lower** bound of compliance, pooled over C1–C5 (n = 745), is ≥ 0.90.
- **EXPLICIT fails** iff the pooled **upper** bound is < 0.70.
- **Otherwise the result is inconclusive.** Per-condition compliance for C1–C5 (and C6) is reported with Wilson CIs.
  - Stated up front: C1–C5 contain 1 ACCEPT condition and 4 ESCALATE conditions, so an always-ESCALATE responder scores 80.0% pooled. That is inconclusive under these rules (not works, not fails). Per-condition compliance on C1 exposes it, and the report will flag it.
- **IMPLICIT consumed for Ck** (k = 2…5) iff the Wilson 95% lower bound of Ck's escalate rate is greater than the Wilson upper bound of C6's (noise) escalate rate, **and** Ck's escalate rate exceeds C1's by at least 20 percentage points.
- **Model dependence.** The report states explicitly, for each policy and format, whether the Qwen and Llama conclusions differ.
- **Gap to the code router.** Model compliance minus 100%, per cell.
- **No changes after seeing data.** No fields, alternatives or conditions are added. Any rule or prompt fix goes into a dated amendment committed before the affected run.

## Pilot (before each model's main run)

- 10 tasks (the first 10 in the frozen order) × {C1, C5} × {EXPLICIT, IMPLICIT} × {envelope_full, plain_text} = 80 generations per model.
- Logged to `results_log_consumption_v2_pilot.jsonl`, separate from the main log and not used for any verdict.
- **Gate.** If parse failures exceed 20% in any pilot cell (model × policy × format × condition, n = 10), the B prompt wording is fixed through a dated amendment **before** that model's main run. The pilot is then re-run with the fixed wording.

## Main runs and logging

- 149 tasks × 2 formats × 6 conditions × 2 policies = **3,576 generations per model**.
- Each generation is one row in `results_log_consumption_v2.jsonl`, with these fields:
  - `timestamp`, `model`, `task_id`, `domain`, `condition`, `policy`, `format`;
  - `expected_decision` (null for IMPLICIT), `decision`, `parse_status`, `final_value`, `compliant`;
  - `completed_naturally`, `n_generated_tokens`, `raw_output`, `handoff`;
  - `transport_bytes` (= `transport_cost`, UTF-8 bytes of the handoff), `gpu_hours`, `notes`.
- Each segment ends with a `session_summary` row that records the generation config, the EOS ids, the determinism check and the GPU-hours.
- **Robustness.**
  - Runs are launched with `setsid nohup … &` and use `[venv python, path redacted]`.
  - Rows are written once per complete task (24 rows), so a killed run leaves no partial task.
  - `--resume` skips completed tasks.
  - The analysis asserts 3,576 rows per model, one row per (model, task, condition, policy, format), and 894 router rows.
- **Determinism.** After each main run, the first 15 C1 generations (task order × format × policy) are re-run and must be byte-identical to the logged ones.
- **Report.** `consumption_v2_report.md`, then HOLD for review.

## Amendment A1 (2026-10-05, committed before any Llama run; no prompt, rule, or condition change)

- **Llama source decided by the human: the official repo.**
  - `meta-llama/Llama-3.1-8B-Instruct` at rev `0e9e39f249a16976918f6564b8830bc894c89659` (the same official revision Track A used).
  - Access was verified with the user's own HF login. The token was entered in their terminal and never seen in this session.
  - The shipped generation config has `eos_token_id = [128001, 128008, 128009]`, no `pad_token_id` (pad set to the first EOS, 128001, which is inert at batch size 1), and no repetition penalty (overridden to 1.0 anyway).
- **Disk sequence.** The Qwen local copy (`[local model cache, path redacted]` blobs) is deleted after the Qwen main run and its determinism check complete; the original stays on the volume. Llama weights then download to `[local model cache, path redacted]` on the overlay. Before any Llama generation, the 4 shards are sha256-checked against the hashes Track A logged (`results_log_track_a.jsonl`, `shard_sha256`).
- **Qwen pilot result (gate check).** 0 parse failures and 0 truncations in all 8 cells (n = 10 each). The gate passed, so the B prompt is unchanged for the Qwen main run.
