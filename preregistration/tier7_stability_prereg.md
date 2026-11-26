# Pre-registration: Tier 7, one-week stability of the fidelity results

Written and committed **before any Tier 7 generation request**. Run **no earlier than 2026-10-25**, at least 7 days after Tier 6's main run (2026-10-18). Run it **before** any disclosure email is sent, so that host changes cannot be caused by our contact.

Scope:
- Tier 1–6c files are read-only.
- The Tier 6 and 6c runners are reused with the same items (`fidelity_items_v1.json`, sha256 `4fc5defc…5e2ad5`), the same pins and the same settings (Tier 6 A1/A2).

## Question

Are the host-level results from Tiers 6 and 6c **stable over a week**? Concretely:
- (a) Do the confirmed differences persist?
- (b) Do hosts that matched their peers still match?

A difference that persists is what a monitoring product would track. One that disappears without explanation weakens any published claim.

## Cells re-run (one full run per host unless stated)

| model | battery | hosts | reference data |
|---|---|---|---|
| Llama 3.1 8B (F1) | H, T, S | CoreWeave bf16, DeepInfra fp8, Groq | Tier 6 main run |
| Llama 3.3 70B (F2) | T | CoreWeave fp16, Novita bf16, DeepInfra turbo, Groq | Tier 6c |
| Claude Sonnet 5.5 (F4) | T, S, I (H omitted for cost) | Anthropic, Bedrock, Vertex | Tier 6 main run |

**Order:** F1, F2, F4, as one job. Concurrency is 2 everywhere, except Groq at 1.

**Error rule:** Tier 6c's rule 2 applies to every arm. An arm with more than 5% `api_error` is re-run once in full; if the re-run is also over 5%, that host is descriptive only for that cell.

## Outcomes

**O1, cell stability.** Per model × battery × host, compare the Tier 7 pass rate with the reference (served-only and primary scoring both reported):
- **STABLE** iff |Δ| < 5 points **and** the Wilson 95% CIs overlap;
- **CHANGED** iff |Δ| ≥ 5 points **and** the CIs don't overlap;
- otherwise **UNCLEAR**.

**O2, claim persistence.** Each confirmed claim is re-tested on Tier 7 data alone, with the claim's original rule:
- Tier 6 F1 claims: CoreWeave H below; CoreWeave T below / Groq T above; Groq S above.
- Tier 6c F2 split.

Tier 7 has one run per host, so repeat noise comes from the reference tier's noise for that cell, served-only where defined.

A claim **PERSISTS** iff its criteria hold on Tier 7 data under both scorings. Otherwise it **DOES NOT PERSIST**.

**Descriptive measures:** `numeric_as_string`, the rate of duplicated-argument JSON (F1 CoreWeave), `tools_reached`, and api_error by type.

## Pre-stated interpretation

| result | meaning |
|---|---|
| All claims PERSIST, matching cells STABLE | These are durable host properties: the strongest basis for publishing and for a monitoring pitch. |
| Some claims DO NOT PERSIST with no known cause | Host behavior can change silently within a week. That is itself the case for monitoring, but the published table must carry a date and a "may have changed" note. |
| Matching cells CHANGED | Drift appears where there was none, a new finding, to be confirmed under a new prereg before any claim. |

## Budget, logging, report

- **Pilot:** 20 items per battery on the first arm of each host. Tier 6 gates apply. STOP only on a gate failure.
- **Main log:** `results_log_fidelity_t7.jsonl`, using the Tier 6c schema plus `reference_tier`.
- **Budget:** hard stop at **\$10**.
- **Key handling:** the API key is read from `.env` only.
- **Report:** `consumption_v7_report.md`, containing the O1 table, the O2 verdicts, the descriptive measures, and cost and time.
  - Update `fidelity_table_public.md` with a "re-checked on [date]" column. Claims that don't persist get a note; they are never silently removed.
  - Then HOLD.
- **No changes after seeing data.**
