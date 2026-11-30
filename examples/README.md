# Disclosure repro bundles (prepared 2026-11-05)

One folder per party contacted before publication. Each bundle was prepared on 2026-11-05 and sent (or attached to a support ticket) the same day, except Groq, for which no private contact was reached.

| folder | examples | contents |
|---|---|---|
| `coreweave/` | a, b, c | Llama 3.1 8B duplicated argument JSON (a); Llama 3.1 8B call to an unoffered tool on a no-tool item (b); Llama 3.3 70B number sent as a string (c) |
| `novita/` | a, b, c | Llama 3.3 70B numbers sent as strings; re-runs returned HTTP 404 (endpoint no longer listed); `endpoint_listing_llama-3.3-70b.json` |
| `deepinfra/` | a, b, c | Llama 3.1 8B request with `tools` answered with no tool call and 35 reported prompt tokens (a); Llama 3.3 70B correct call (b); DeepSeek V4.1 Flash correct call (c) |
| `groq/` | a, b, c | Llama 3.1 8B correct call (a); Llama 3.1 8B upstream `brave_search` tool-call rejection (b); Llama 3.3 70B correct call (c) |
| `openrouter/` | a | the same request as DeepInfra's example a (not a second call); `pin_table.md` (pinned vs served host for every served row in Tiers 6–7); `endpoint_listing_llama-3.1-8b.json` |

Each `example_<x>/` holds:

- `request_body.json`: the exact JSON body sent to OpenRouter's chat completions endpoint. Request headers are not included (the Authorization header carried an API key).
- `original_<date>_logged_fields.json`: the response fields logged on the original run (2026-10-28, or 2026-10-18 for DeepInfra example c). **Not the full HTTP body**, which was not stored on the original runs.
- `rerun_2026-11-05_raw_response.json`: the same request body sent once more on 2026-11-05, with the full raw HTTP response body, the HTTP status and the `content-type` and `date` response headers.

Re-run outcome on 2026-11-05: 9 of 9 reproducible examples reproduced (CoreWeave a/b/c, DeepInfra a/b/c, Groq a/b/c). Novita a/b/c could not be re-sent: OpenRouter returned HTTP 404, "No endpoints found for the request with quantization: bf16".

## Edits made for publication

The bundle READMEs are as sent on 2026-11-05, except that the name of the private working project was removed from their first line, which now reads "Prepared 2026-11-05 for the model x host fidelity study." Their statement that "these results have not been published" was true when they were sent. The JSON files are unchanged.

The bundles refer to `fidelity_items_v1.json` (sha256 `4fc5defc766c6106bc26932bf8ae1a62f76527b727432abeb5eb8108205e2ad5`), which is in `code/`. `code/check_examples.py` re-scores every example here with the study's checker.
