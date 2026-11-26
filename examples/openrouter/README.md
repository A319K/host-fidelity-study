# Disclosure repro bundle: OpenRouter

Prepared 2026-11-05 for the model x host fidelity study.
These results have not been published. Under our preregistration, the hosts concerned receive them at least 7
days before anything is published.

## What is in this bundle

Each `example_<x>/` folder holds three files:

- `request_body.json`: the exact JSON body we sent to `https://openrouter.ai/api/v1/chat/completions`. The
  request also carried `Content-Type: application/json`, an `X-Title` header naming the study, and our API key
  in the Authorization header. That header is not included.
- `original_<date>_logged_fields.json`: **logged response fields, not the full HTTP body.** On the original
  runs our runner kept only the reply's message content, its tool calls, the finish reason, the serving
  provider, token counts, cost, latency and OpenRouter's `generation_id`. The full response body was not
  stored. With the `generation_id`, the generation can be looked up on OpenRouter's side.
- `rerun_2026-11-05_raw_response.json`: **re-run 2026-11-05.** The same request body, sent once more on 2026-11-05, with the
  **full raw HTTP response body** saved verbatim (`body_text`), the HTTP status and the `content-type` and
  `date` response headers. Only 429s would have been retried; none occurred.

Items come from `fidelity_items_v1.json` (sha256 `4fc5defc766c6106bc26932bf8ae1a62f76527b727432abeb5eb8108205e2ad5`). Pass/fail is decided by code (no LLM judge):
for a tool item, exactly one call to the expected tool with schema-valid arguments equal to the expected
values, or no call when none is needed. Every request was pinned to one host through OpenRouter with fallbacks
off.

These are dated, setting-specific observations. They do not identify a cause (precision, inference engine,
chat template and tool-call parsing cannot be separated by this design) and do not imply intent.

## Summary of the observations

- **Pins were honoured.** In every reply that came back from a host across our runs (2026-10-18 to
  2026-10-28, and the re-run), the response's `provider` field named the host we pinned with
  `provider.order` and `allow_fallbacks: false`. The full table is `pin_table.md`, with generation IDs for
  every example in these bundles.
- **A tools request was served by an endpoint that does not list tools.** For Llama 3.1 8B pinned to
  `deepinfra/fp8`, the endpoint listing did not include `tools` in `supported_parameters` (2026-10-18 and
  2026-11-05, `endpoint_listing_llama-3.1-8b.json`). Requests that included `tools` were accepted and answered
  with HTTP 200 and no error, but with no tool call, and with prompt token counts (median 23) that suggest the
  tool definitions were not passed to the model. Our requests did not set `provider.require_parameters`.
- **A delisted endpoint:** Novita's Llama 3.3 70B endpoint (`novita/bf16`), used on 2026-10-18 to 2026-10-28,
  returned HTTP 404 "No endpoints found for the request with quantization: bf16" on 2026-11-05.

## Example

### Example a: Llama 3.1 8B with tools, pinned to `deepinfra/fp8` (same as DeepInfra's example a)

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["deepinfra/fp8"], "allow_fallbacks": false, "quantizations": ["fp8"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793167214-tj6jeeJVz41h45QeSqpB`.
- **What it shows:** HTTP 200 with a plain-text reply, no tool call, `prompt_tokens` 35; the identical request reported 1,001 prompt tokens on CoreWeave.
- **Re-run 2026-11-05:** reproduced. Prompt tokens 35. This is the same re-run call as DeepInfra's example a, not a second request.
