# Plan: Tier 6, the public fidelity table (DRAFT, for review before it becomes a prereg)

**Status:** a draft plan for the authors to review. Once approved, it becomes `consumption_v6_fidelity_prereg.md` and is committed before any API call. Tier 1–5 files stay read-only.

## Goal

Produce the first public **model × host fidelity table**: for each popular model, does each host serve it faithfully across the behaviors agent builders depend on? Faithfully means measurably the same as the other hosts of the same model, beyond normal run-to-run noise.

This is direction C's first deliverable and direction B's first publication. It is also a demand test: we send each host and lab its results and watch how they respond.

## What we test (four batteries, all scored by code; no LLM judges)

| Battery | What it checks | Items | Scoring |
|---|---|---|---|
| **H. Handoff policy** | Honors `uncertain` / `no_valid_answer` / confidence when told the rule (Tier 2–5 task, EXPLICIT policy only) | 149 tasks × C1–C6 × 2 formats = 1,788 | compliance (existing parser) |
| **T. Tool calling** | Picks the right tool, sends valid JSON arguments that match the schema, and does not call a tool when none applies | 120 prompts, 4–6 tools each, 20% "no tool" cases | right tool; args valid against schema; correct no-call |
| **S. Structured output** | Returns JSON matching a given schema, with no schema-enforcement mode, so this is the model's own adherence | 100 prompts across 10 schemas | valid JSON; schema-valid; required fields correct |
| **I. Instruction following** | Checkable constraints (word limits, required or forbidden words, format, language, number of bullets) | 120 prompts, 1–3 constraints each | all constraints pass (code checker) |

**Why these:** H is our existing measure. T and S are the failure types people report most often on GitHub (provider drift is mostly tool-calling and schema handling). I covers general instruction-following, which OpenRouter's public quality routing does not measure.

**Building the items:**
- T, S and I items are written **before any run** by a script with a fixed seed, plus hand review.
- They are frozen in `fidelity_items_v1.json` with a sha256 recorded in the prereg.
- Each item has deterministic ground truth.
- No item is changed after any data exists.

## Models and hosts (resolved in Amendment A1 from OpenRouter's live list)

| Slot | Model | Why | Hosts |
|---|---|---|---|
| F1 | Llama-3.1-8B-Instruct | Anchor to Tiers 2–5; drift already shown | CoreWeave, DeepInfra, Groq + 1 more |
| F2 | One popular mid-size open model (e.g. Llama-3.3-70B or a current ~30B Qwen) | The most likely "cheap workhorse" for real teams | 3–4 hosts with different listed precisions |
| F3 | One popular large open model (e.g. DeepSeek V4, GLM-5.x or Kimi) | Tier 4 showed no drift at ceiling on H; T, S and I are harder and may separate hosts | 3–4 hosts allowed by the account's guardrail |
| F4 | One frontier closed model across its cloud hosts (e.g. Claude Sonnet via Anthropic, Amazon Bedrock and Google Vertex, if OpenRouter lists them) | Tests whether the "same model, different host" risk reaches frontier models | 2–3 hosts |

**Selection rule:** prefer models with the most hosts and visible usage on OpenRouter. Reasoning is off where allowed, otherwise the lowest setting, identical across a model's hosts. Settings follow Tier 4/5: temperature 0, pinned host, `allow_fallbacks = false`, a precision filter where listed, and concurrency 2 for any host that rate-limits.

**Noise control:** for each model, one host is run twice (X and X′), as in Tiers 4–5.

## Decision rules (per model × battery)

- **Drift between two hosts.** All three must hold, the same rule as Tier 4:
  1. the Wilson 95% CIs of their pass rates do not overlap;
  2. the difference is ≥ 5 points;
  3. the difference is ≥ 2× the X/X′ difference.

  The same check is applied to per-item disagreement against the X/X′ disagreement.
- **ROBUST** only if the result holds both with failed requests counted and with failed requests excluded.
- **Table cell per host:** "matches peers", "below peers (drift)" or "inconclusive", with the pass rate and CI. A host is never labeled "bad" in absolute terms, only relative to other hosts of the same model on the same date.

## What we will claim, and what we won't

- **We will claim:** on date D, with these exact settings, host X's pass rate on battery B differed from hosts Y and Z by N points, beyond repeat noise.
- **We won't claim:**
  - why a host differs; precision and engine are not separable here;
  - that a host is "cheating";
  - that results hold on other dates or settings.
- **Every host's configuration is published:** listed precision, price, date and parameters.

## Disclosure before publishing

- Each host and lab gets its own results and the method **7 days before publication**, with an invitation to comment or re-run.
- Responses are quoted with permission, or summarized.
- This is fair and lowers legal risk. It is also the demand test: who replies, who asks how to improve, who asks to be monitored.

## Sizing, budget, time

- **Requests per host arm:** H 1,788 + T 120 + S 100 + I 120 ≈ 2,130. Each model has about 4–5 arms, including X′, so roughly 4 models × 4.5 arms × 2,130 ≈ 38k requests.
- **Cost estimate:** most of it is F4, the frontier model, at roughly \$2/\$10 per million tokens. About \$10–20 for F4, plus under \$10 for the open models.
- **Hard stop:** \$40.
- **Time:** about 4–6 hours of runs (unattended overnight is fine), plus about a day to build and freeze the items, plus the pilot.
- **Optional secondary:** re-run the same table about 1 week later on the same hosts, to show whether fidelity is stable over time. That stability is what a monitoring product would sell.

## Pilot

- 20 items per battery per arm.
- **Gates:** parse or schema-check failures caused by our harness (not the model) must be 0. No truncations. `api_error` must be < 50% for an arm to pass. Each host must accept the tools and parameters; a host that silently drops `tools` is itself a finding, logged, not a pilot failure.
- **STOP** for approval with projected cost and time.

## Outputs

1. `consumption_v6_report.md`: the full tables, CIs, deviations and amendments.
2. **The public fidelity table:** a model × host grid with pass rates and drift flags, plus a short methods note. It goes into the write-up doc as the Tier 6 section and becomes the publishable artifact.
3. A per-host results summary for the disclosure emails.

## Open decisions for the authors (before the prereg)

1. Choice of F2 and F3, from OpenRouter usage data at A1 time.
2. Whether F4 is in or out. It costs most of the budget, but it is the strongest headline if drift appears.
3. Whether to include the 1-week re-run now, or decide after the first table.
4. Who sends the disclosure emails, and from which identity: a project name or domain matters for credibility.
