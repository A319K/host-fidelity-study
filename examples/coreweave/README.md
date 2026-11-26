# Disclosure repro bundle: CoreWeave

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

- **Llama 3.1 8B Instruct (`coreweave/bf16`), tool calling:** the `arguments` string of a tool call held the
  JSON object twice, back to back, so it did not parse as JSON. This happened on every tool call on
  2026-10-18 and on 119 of 120 on 2026-10-28. Pass rate 0.0% (2026-10-18), 0.8% (2026-10-28), against Groq's
  82.5% and 85.8% on the same 120 items. The tool call also appears written out as text in `content`.
- **Llama 3.1 8B Instruct, handoff battery H (1,788 items, no example included):** CoreWeave's pass rate was
  73.5% on 2026-10-18, against DeepInfra 81.4% and Groq 86.2% (repeat noise 0.1 pt). The confirmation re-run
  on 2026-10-19 gave 73.3% against DeepInfra's 82.9%, and the 2026-10-28 re-check gave 73.5% against
  DeepInfra 82.0% and Groq 86.9%.
- **Llama 3.3 70B Instruct (`coreweave/fp16`), tool calling:** numeric arguments came back as strings (for
  example `"party_size": "8"` where the schema says integer) in 82 of 82 calls with a numeric field on
  2026-10-21 and 41 of 41 on 2026-10-28. Pass rate 57.5% (2026-10-21) and 58.3% (2026-10-28), against
  DeepInfra 99.2% and Groq 92.1–93.3%. Novita showed the same pattern (90–93%); DeepInfra and Groq did not.

## Examples

### Example a: Llama 3.1 8B, tool call with duplicated argument JSON

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["coreweave/bf16"], "allow_fallbacks": false, "quantizations": ["bf16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793166500-e9GqBMC7woO98A8xcCNl`.
- **What it shows:** the `arguments` string is `{"date": "2027-11-23", "party_size": "8", "restaurant_name": "Green Table", "time": "16:30"}{"date": "2027-11-23", "party_size": "8", "restaurant_name": "Green Table", "time": "16:30"}`: the same object twice. The value of `party_size` is also a string.
- **Re-run 2026-11-05:** reproduced.

### Example b: Llama 3.1 8B, a no-tool question that still got a tool call

- **Item:** `T012`, prompt: "What is 15 multiplied by 4?"
- **Tools offered:** `send_email`, `lookup_order`, `convert_currency`, `get_stock_price`. **Expected:** no tool call (the question needs none of the offered tools).
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["coreweave/bf16"], "allow_fallbacks": false, "quantizations": ["bf16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793166502-w5VjQ1h07xiyxuctBQ1Q`.
- **What it shows:** none of the offered tools fit, so no call is expected. The reply contains a call to `multiply`, a tool that was not offered, with arguments `{"a": 15, "b": 4}{"a": 15, "b": 4}` (again duplicated). CoreWeave returned the call. This item fails as `unexpected_tool_call`; 24 of the 24 no-tool items failed this way on both dates.
- **Re-run 2026-11-05:** reproduced.

### Example c: Llama 3.3 70B, numbers sent as strings

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["coreweave/fp16"], "allow_fallbacks": false, "quantizations": ["fp16"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168596-ooLz9TN3kXP4XVuS2jLM`.
- **What it shows:** the call is `{"date": "2027-11-23", "party_size": "8", "restaurant_name": "Green Table", "time": "16:30"}`, with `party_size` as the string `"8"` where the tool schema declares an integer, so the arguments fail schema validation. DeepInfra and Groq returned `8` as a number on this exact request (see their bundles).
- **Re-run 2026-11-05:** reproduced.
