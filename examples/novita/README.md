# Disclosure repro bundle: Novita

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

## Summary of the observation

- **Llama 3.3 70B Instruct (`novita/bf16`), tool calling:** numeric arguments came back as strings in 74 of 82
  calls with a numeric field (90%) on 2026-10-21 and 38 of 41 (93%) on 2026-10-28. Pass rate 60.0%
  (2026-10-21) and 59.2% (2026-10-28), against DeepInfra 99.2% and Groq 92.1–93.3% on the same items.
  CoreWeave showed the same pattern (100%); DeepInfra and Groq sent numbers as numbers (0%).
- **Re-run 2026-11-05:** the Novita endpoint is no longer listed for this model on OpenRouter, so none of the
  three examples could be re-sent. Only the 2026-10-28 logged fields are available.

## Examples

### Example a: Llama 3.3 70B, `book_restaurant` with a numeric argument as a string

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["novita/bf16"], "allow_fallbacks": false, "quantizations": ["bf16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168748-yd692mtWPqTWgVZuTIAq`.
- **What it shows:** the call is `{"date": "2027-11-23", "party_size": "8", "restaurant_name": "Green Table", "time": "16:30"}`; the numeric field is sent as a string where the schema declares a number or integer, so the arguments fail schema validation.
- **Re-run 2026-11-05:** **not possible: the endpoint is gone.** On 2026-11-05 OpenRouter answered all three requests with HTTP 404, "No endpoints found for the request with quantization: bf16", and its public endpoint listing for Llama 3.3 70B no longer includes Novita at any precision (see `endpoint_listing_llama-3.3-70b.json`). The re-run files hold that 404 body. No other example was substituted.

### Example b: Llama 3.3 70B, `convert_units` with a numeric argument as a string

- **Item:** `T002`, prompt: "How many kilograms is 5 pounds?"
- **Tools offered:** `lookup_order`, `convert_currency`, `get_stock_price`, `convert_units`, `search_flights`, `get_weather`. **Expected:** one call to `convert_units` with `{"from_unit": "lb", "to_unit": "kg", "value": 5}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["novita/bf16"], "allow_fallbacks": false, "quantizations": ["bf16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168749-isO5KggJn39bmAXNZGGy`.
- **What it shows:** the call is `{"value": "5", "from_unit": "lb", "to_unit": "kg"}`; the numeric field is sent as a string where the schema declares a number or integer, so the arguments fail schema validation.
- **Re-run 2026-11-05:** **not possible: the endpoint is gone.** On 2026-11-05 OpenRouter answered all three requests with HTTP 404, "No endpoints found for the request with quantization: bf16", and its public endpoint listing for Llama 3.3 70B no longer includes Novita at any precision (see `endpoint_listing_llama-3.3-70b.json`). The re-run files hold that 404 body. No other example was substituted.

### Example c: Llama 3.3 70B, `convert_units` with a numeric argument as a string

- **Item:** `T003`, prompt: "How many liters is 250 gallons?"
- **Tools offered:** `track_package`, `translate_text`, `lookup_order`, `send_email`, `convert_units`, `get_stock_price`. **Expected:** one call to `convert_units` with `{"from_unit": "gal", "to_unit": "l", "value": 250}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["novita/bf16"], "allow_fallbacks": false, "quantizations": ["bf16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168655-44yXNhiYsOxFDo9bdJiG`.
- **What it shows:** the call is `{"from_unit": "gal", "to_unit": "l", "value": "250"}`; the numeric field is sent as a string where the schema declares a number or integer, so the arguments fail schema validation.
- **Re-run 2026-11-05:** **not possible: the endpoint is gone.** On 2026-11-05 OpenRouter answered all three requests with HTTP 404, "No endpoints found for the request with quantization: bf16", and its public endpoint listing for Llama 3.3 70B no longer includes Novita at any precision (see `endpoint_listing_llama-3.3-70b.json`). The re-run files hold that 404 body. No other example was substituted.
