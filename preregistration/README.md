# Preregistrations and dated amendments

Each tier's plan was written and committed **before** the data it governs. Amendments were appended to the same file (and, in some cases, resolved placeholders in earlier sections) and committed separately, each before the data it governs; each amendment section states when it was committed relative to the runs.

- `tierN_*.md` is each plan as of its last commit (original plus all amendments).
- `history/` holds the exact text at **every** commit, named `<plan>__<n>_<original|A1|A2|A3>__<date>__<commit>.md`, so each amendment can be read as a dated snapshot and diffed against the previous one.

Commit hashes refer to the study's private working repository, in which these files were developed; they are listed so dates can be cross-referenced, and are not resolvable here. Times are commit times as recorded by git (Tiers 1–2 were committed from a machine on UTC; later tiers on US Eastern time).

| plan | version | commit | committed | commit message |
|---|---|---|---|---|
| `tier1_consumption_prereg.md` | original | `112af24` | 2026-10-05 17:44 +0000 | Pre-register Tier 1 envelope consumption test; freeze base handoffs |
| `tier1_consumption_prereg.md` | A1 | `e7f5f68` | 2026-10-05 18:05 +0000 | Prereg amendment A1: pin B3 decoding config (verified byte-identical); add runner + analysis |
| `tier2_consumption_prereg.md` | original | `2785fe1` | 2026-10-05 19:10 +0000 | Pre-register Tier 2 consumption test (v2); conditions, renderer, parser, router, runner |
| `tier2_consumption_prereg.md` | A1 | `03031ba` | 2026-10-05 19:12 +0000 | v2 prereg amendment A1: Llama source = official rev 0e9e39f2; Qwen pilot passed gate |
| `tier3_frontier_prereg.md` | original | `f007aca` | 2026-10-16 16:19 -0400 | Pre-register Tier 3 consumption test (v3): frontier/API models via OpenRouter |
| `tier3_frontier_prereg.md` | A1 | `cd27c34` | 2026-10-16 16:25 -0400 | v3 prereg amendment A1: resolved model IDs, providers, reasoning, max_tokens |
| `tier3_frontier_prereg.md` | A2 | `e71a1a8` | 2026-10-16 16:41 -0400 | v3 prereg amendment A2: S5 pinned to alibaba, S6 max_tokens 16384; main pipeline |
| `tier3_frontier_prereg.md` | A3 | `84868ea` | 2026-10-16 17:29 -0400 | v3 prereg amendment A3: backoff 15/30/60s, S0 concurrency 2, S0 rows archived and re-run |
| `tier4_serving_drift_prereg.md` | original | `d9a3d6f` | 2026-10-16 21:08 -0400 | Pre-register Tier 4 consumption test (v4): serving drift across providers |
| `tier4_serving_drift_prereg.md` | A1 | `107442b` | 2026-10-17 01:58 -0400 | v4 prereg amendment A1: M2 = deepseek-v4-pro-0813, provider arms, quantization filter, substitution rule |
| `tier4_serving_drift_prereg.md` | A2 | `7d312f2` | 2026-10-17 02:55 -0400 | v4 prereg amendment A2: relace/fp4 replaces Sail (429s), DeepInfra/Groq concurrency 2, served-only sensitivity analysis; A1 pilots |
| `tier5_template_prereg.md` | original | `cc4a354` | 2026-10-17 11:55 -0400 | Pre-register Tier 5 chat-template test (v5): explicit default system block across CoreWeave, DeepInfra, Groq |
| `tier5_template_prereg.md` | A1 | `6fd12d1` | 2026-10-17 14:02 -0400 | v5 prereg amendment A1: system string (unsloth mirror, sha256 e9e2bfab), Groq arm GQ_N without system message, manipulation check with CW +1 offset |
| `tier6_fidelity_table_plan.md` | original | `b9553f3` | 2026-10-18 03:08 -0400 | v6 prereg amendment A1: models F1-F4, hosts and settings, items sha256 4fc5defc, near-miss tools, difficulty tags, tools-not-listed rule; plan file; endpoint snapshot |
| `tier6_fidelity_prereg.md` | original | `b944def` | 2026-10-18 01:34 -0400 | Pre-register Tier 6 public model x host fidelity table (v6): H/T/S/I batteries, drift rule, confirmation re-run |
| `tier6_fidelity_prereg.md` | A1 | `b9553f3` | 2026-10-18 03:08 -0400 | v6 prereg amendment A1: models F1-F4, hosts and settings, items sha256 4fc5defc, near-miss tools, difficulty tags, tools-not-listed rule; plan file; endpoint snapshot |
| `tier6_fidelity_prereg.md` | A2 | `af729d5` | 2026-10-18 12:44 -0400 | v6 prereg amendment A2: F3 X/X' -> deepinfra/fp8, CoreWeave fp8 single arm at conc 1 with 10% api_error rule; tools_reached descriptive; analysis/confirmation details; runner arms |
| `tier6b_f2_split_prereg.md` | original | `93cf22c` | 2026-10-20 23:27 -0400 | Tier 6b prereg: Llama-3.3-70B T group-split confirmation (committed before any 6b API call) |
| `tier6c_f2_split_prereg.md` | original | `5752c07` | 2026-10-21 01:40 -0400 | Tier 6c prereg: Llama-3.3-70B T split with served-only noise, >5% api_error re-run rule, Groq conc 1 (committed before any 6c API call) |
| `tier7_stability_prereg.md` | original | `fa1ef17` | 2026-10-28 01:27 -0400 | Tier 7 prereg: one-week stability (F1 H/T/S, F2 T, F4 T/S/I; O1 cell stability, O2 claim persistence), committed before any Tier 7 API call |

`tier6_fidelity_table_plan.md` is the planning document that preceded the Tier 6 preregistration; it was committed together with amendment A1.

## Edits made for publication

These files are otherwise verbatim. The only changes are:

- Local filesystem paths (in the Tier 1 and Tier 2 plans) are replaced with `[local model cache, path redacted]` or `[venv python, path redacted]`.
- Personal names (in the Tier 6 plan) are replaced with "the authors".

The plans name files (scripts, logs, item sets) from the working repository. Most of those files are not part of this publication; the T/S/I item set, its builder and the checkers with their tests are in `code/`. See the top-level `README.md` for what is included. Hypotheses and interpretation tables in these plans are what was planned before the data, not findings.
