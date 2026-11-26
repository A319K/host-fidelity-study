# Pre-registration: Tier 6c, the Llama-3.3-70B tool-calling split with a corrected noise rule

Written and committed **before any Tier 6c generation request**.

Scope:
- Tier 1–6b files are read-only.
- The Tier 6b runner and analysis are reused, with changes only in a new flag or file.

## Why a new tier

Tier 6b (2026-10-20) was **NOT CONFIRMED** under its preregistered rule.

The cause was a rule design flaw identified after the fact: a host's repeat noise n(h) = |p(h1) − p(h2)| counted `api_error` rows (upstream 429 rate limits) as failures. Groq's first run had 34 errors, so its "noise" was 20.8 points, and the 2×-noise bar rose to 41.7 points.

Rate-limit errors are not variation in model output, so they should not define output noise. **Tier 6b's verdict stands and is reported as is.**

Tier 6c tests the same hypothesis on **new data only**, with the rule corrected in advance.

## Design (same as Tier 6b, except as stated)

- **Model and battery:** `meta-llama/llama-3.3-70b-instruct`, battery T (the frozen `fidelity_items_v1.json`, sha256 `4fc5defc…5e2ad5`, 120 items).
- **Hosts:** `coreweave/fp16`, `novita/bf16`, `deepinfra/turbo` and `groq`, with the same pins and settings as Tier 6 A1 (`allow_fallbacks: false`, quantization filter, `temperature: 0`, `tools` with `tool_choice: "auto"`, `max_tokens` 1,024).
- **Arms:** two full runs per host, ordered CW1, NV1, DI1, GQ1, CW2, NV2, DI2, GQ2.
- **Concurrency:** 1 for Groq; 2 for the others.

## Changes to the rules (fixed now)

1. **Noise is measured on served rows only:**
   n(h) = |p_served(h1) − p_served(h2)|, where p_served excludes `api_error` rows.
2. **Error re-run rule:** if any arm finishes with `api_error` > 5% of its rows, that arm is re-run once in full, immediately after the main sequence. The re-run replaces the original arm in the analysis; both are logged.
   - If the re-run also exceeds 5%, that host is **descriptive only**.
   - In that case the claim is evaluated only on the cross-group pairs that don't involve that host (see "Claim").
3. **Groq tool-call rejections:** Groq rejects replies whose tool call names a tool that isn't in the request. These upstream `tool_use_failed` errors are reported separately from 429s. They count toward the 5% threshold as `api_error`, and are reported as a descriptive host behavior.

Everything else follows Tier 6b:
- **Scoring:** primary counts `api_error` as fail; sensitivity excludes it.
- **Pass-rate criteria:** non-overlapping 95% Wilson CIs on 240 requests per host; ≥ 5 points; ≥ 2 × max(n(A), n(B)).

## Claim

The groups are L = {CoreWeave, Novita} and U = {DeepInfra, Groq}.

- **Split CONFIRMED** iff all four cross-group pairs (CW–DI, CW–GQ, NV–DI, NV–GQ) meet every criterion under **both** scorings, with U higher.
- **If one host is descriptive only** under rule 2, the claim narrows to the remaining cross-group pairs:
  - for example, if Groq is excluded: "CoreWeave and Novita below DeepInfra";
  - it is confirmed iff all of those pairs pass both scorings.
- **NOT CONFIRMED** otherwise.
- **Within-group pairs** are reported descriptively only.

**Descriptive measure:** `numeric_as_string` rate per host, defined as in Tier 6b.

## Allowed public claim if CONFIRMED

The same dated, setting-specific format as Tier 6b, listing the dates of Tier 6 (discovery), Tier 6b (not confirmed, reported) and Tier 6c (confirmation). The write-up must state that Tier 6b did not confirm, explain why, and say that the rule was corrected before 6c was run.

## Budget, logging, report

- **Pilot:** 20 T items on the four first-run arms, with Tier 6 gates. STOP only on a gate failure.
- **Main log:** `results_log_fidelity_6c.jsonl`, using the Tier 6b schema plus `is_error_rerun`.
- **Budget:** hard stop at **\$3**.
- **Key handling:** the API key is read from `.env` only.
- **Report:** `consumption_v6c_report.md`. If CONFIRMED, add the Llama 3.3 70B section to `fidelity_table_public.md` as a draft for disclosure. Then HOLD.
- **No changes after seeing data.**
