# Disclosure repro bundle: Groq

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

- **Llama 3.1 8B Instruct (`groq`), tool calling:** 82.5% pass on 2026-10-18 and 85.8% on 2026-10-28 (94.5%
  excluding API errors), against CoreWeave's 0.0% and 0.8%. Example a is a correct call.
- **Llama 3.1 8B, upstream tool-call rejections:** on 2026-10-28, 11 of the 120 tool requests (9.2%) ended in
  an upstream error from Groq passed through by OpenRouter, on the same 11 items in the run and in its re-run.
  By message: 5 were "tool call validation failed: attempted to call tool 'brave_search' which was not in
  request.tools", 1 was a schema-validation rejection of a `convert_units` call, and 5 were "Failed to call a
  function. Please adjust your prompt." That is over our preregistered 5% API-error threshold in both the run
  and its re-run, so Groq's tool-calling cell was not rated on 2026-10-28 and the CoreWeave-vs-Groq tool-calling
  comparison is marked "not re-testable" rather than confirmed again. On other hosts a
  reply calling an unoffered tool is returned to the client (see CoreWeave's example b). Example b is one of
  the 5 `brave_search` rejections.
- **Llama 3.1 8B, structured output (no example included):** 18.0% pass on 2026-10-18 and 2026-10-28, against
  0.0% on CoreWeave and DeepInfra; the 2026-10-19 confirmation re-run gave 18.0% against CoreWeave's 0.0%.
- **Llama 3.3 70B Instruct (`groq`), tool calling:** 92.1% (2026-10-21) and 93.3% (2026-10-28) pass, with
  numbers sent as numbers. Example c is a correct call, the same request as CoreWeave's example c and Novita's
  example a.

## Examples

### Example a: Llama 3.1 8B, a correct tool call

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["groq"], "allow_fallbacks": false}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168128-8lF308xEhVi4sgz7R1h5`.
- **What it shows:** the call is `{"date":"2027-11-23","party_size":8,"restaurant_name":"Green Table","time":"16:30"}`. This is the same request as CoreWeave's example a and DeepInfra's example a.
- **Re-run 2026-11-05:** reproduced.

### Example b: Llama 3.1 8B, a `brave_search` rejection

- **Item:** `T042`, prompt: "Is a tomato botanically a fruit or a vegetable?"
- **Tools offered:** `track_package`, `book_restaurant`, `send_email`, `set_reminder`, `create_calendar_event`. **Expected:** no tool call (the question needs none of the offered tools).
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["groq"], "allow_fallbacks": false}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `not logged (the request ended in an API error)`.
- **What it shows:** no tool is needed. The request ended, after 4 attempts, in: `Upstream error from Groq: tool call validation failed: attempted to call tool 'brave_search' which was not in request.tools` (OpenRouter error code 502, `error_type` `provider_unavailable`). The original run logged only this error text and no generation id.
- **Re-run 2026-11-05:** reproduced. OpenRouter returned the same error inside an HTTP 200 body, with a generation id.

### Example c: Llama 3.3 70B, a correct tool call

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["groq"], "allow_fallbacks": false}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793169085-xwi63qAcNnG0wpMBgMED`.
- **What it shows:** the call is `{"date":"2027-11-23","party_size":8,"restaurant_name":"Green Table","time":"16:30"}`, with `party_size` as the integer 8.
- **Re-run 2026-11-05:** reproduced.
