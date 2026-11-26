# Tier 7 summary: one-week stability check (2026-10-28)

- **Preregistration:** `preregistration/tier7_stability_prereg.md` (committed 2026-10-28 01:27 EDT, before any Tier 7 request). Runner and analysis committed before any main-run data.
- **Setting:** Tier 6 settings, pins and items; concurrency 2, Groq 1; 6c's per-cell error re-run rule applied to every cell. Main run 2026-10-28, 01:45–03:06 EDT. 7,644 rows. Cost $4.24. No 429s.
- **O1 (cell stability):** STABLE requires |Δ| < 5 pt and overlapping Wilson 95% CIs under each scoring. **O2 (claim persistence):** each claim re-tested on Tier 7 data alone with its original rule.

**O1: 21 of 22 cells STABLE, 0 CHANGED, 0 UNCLEAR**

| cell | reference | primary: ref → T7 | served-only: ref → T7 | label |
|---|---|---|---|---|
| F1 CoreWeave H | Tier 6 | 73.5 → 73.5 | 73.5 → 73.5 | STABLE |
| F1 CoreWeave T | Tier 6 | 0.0 → 0.8 | 0.0 → 0.8 | STABLE |
| F1 CoreWeave S | Tier 6 | 0.0 → 0.0 | 0.0 → 0.0 | STABLE |
| F1 DeepInfra H | Tier 6 | 81.4 → 82.0 | 81.4 → 82.0 | STABLE |
| F1 DeepInfra T (tools not listed) | Tier 6 | 20.0 → 20.0 | 20.0 → 20.0 | STABLE |
| F1 DeepInfra S | Tier 6 | 0.0 → 0.0 | 0.0 → 0.0 | STABLE |
| F1 Groq H | Tier 6 | 86.2 → 86.9 | 86.8 → 86.9 | STABLE |
| F1 Groq T | Tier 6 | 82.5 → 85.8 | 94.3 → 94.5 | descriptive only (9.2% API errors, run and re-run) |
| F1 Groq S | Tier 6 | 18.0 → 18.0 | 18.2 → 18.0 | STABLE |
| F2 CoreWeave T | Tier 6c | 57.5 → 58.3 | 57.5 → 58.3 | STABLE |
| F2 Novita T | Tier 6c | 60.0 → 59.2 | 60.0 → 59.2 | STABLE |
| F2 DeepInfra T | Tier 6c | 99.2 → 99.2 | 99.2 → 99.2 | STABLE |
| F2 Groq T | Tier 6c | 92.1 → 93.3 | 96.9 → 98.2 | STABLE |
| F4 Anthropic T / S / I | Tier 6 | 100.0 → 100.0 / 96.0 → 96.0 / 87.5 → 89.2 | same | STABLE ×3 |
| F4 Bedrock T / S / I | Tier 6 | 100.0 → 100.0 / 95.0 → 95.0 / 89.2 → 87.5 | same | STABLE ×3 |
| F4 Vertex T / S / I | Tier 6 | 100.0 → 100.0 / 95.0 → 95.0 / 85.8 → 87.5 | same | STABLE ×3 |

**O2: claim persistence**

| claim | verdict | Tier 7 gaps (primary / served-only) |
|---|---|---|
| C1 F1 H, CoreWeave below peers | PERSISTS | vs DeepInfra −8.6 / −8.6; vs Groq −13.4 / −13.4 |
| C2 F1 T, CoreWeave below peers | DOES NOT PERSIST (not testable) | no eligible peer: DeepInfra not rated, Groq descriptive only |
| C3 F1 T, Groq above peers | DOES NOT PERSIST (not testable) | Groq descriptive only |
| C4 F1 S, Groq above peers | PERSISTS | +18.0 / +18.0 vs CoreWeave and DeepInfra |
| C5 F2 T, CoreWeave and Novita below DeepInfra and Groq | PERSISTS (all 4 pairs) | CW–DI −40.8 / −40.8; CW–GQ −35.0 / −39.9; NV–DI −40.0 / −40.0; NV–GQ −34.2 / −39.1 |

C2/C3: F1 Groq T had 11/120 API errors in the run and in its re-run, on the same 11 items, all upstream tool-call rejections (5 name `brave_search` and 1 `brute_force`, neither offered; 1 `convert_units` schema rejection; 4 "Failed to call a function"). Descriptively, the gap was unchanged: CoreWeave 0.8% (duplicated argument JSON on 119/120 calls) vs Groq 85.8% (94.5% served-only).

| descriptive measure | reference | Tier 7 |
|---|---|---|
| F2 numbers as strings: CoreWeave / Novita / DeepInfra / Groq | 82/82 / 74/82 / 0/82 / 0/83 | 41/41 / 38/41 / 0/41 / 0/40 |
| F1 duplicated-argument JSON: CoreWeave / Groq | 120/120 / 0/95 | 119/120 / 0/98 |
| F1 DeepInfra `tools_reached` | 0/120 | 0/120 |
