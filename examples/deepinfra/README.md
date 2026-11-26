# Disclosure repro bundle: DeepInfra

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

- **Llama 3.1 8B Instruct (`deepinfra/fp8`), tool calling:** requests sent with `tools` came back without any
  tool call, and the reported prompt token count suggests the tool definitions did not reach the model:
  median 23 prompt tokens (range 16–42) across the 120 tool items, against a median of 1,075 on CoreWeave and
  790 on Groq for the identical requests. 96 of 96 items that need a call got none, on 2026-10-18 and on
  2026-10-28. OpenRouter's endpoint listing for this DeepInfra endpoint did not include `tools` in its
  supported parameters on 2026-10-18 and still does not on 2026-11-05, so our public table marks it "not
  supported (as listed)" and does not rate it. We include it because the request was accepted and answered
  without an error.
- **Llama 3.3 70B Instruct (`deepinfra/turbo`), tool calling:** 99.2% pass, the highest of the four hosts, with
  numbers sent as numbers. Example b is a correct call, for comparison with CoreWeave and Novita.
- **DeepSeek V4.1 Flash (`deepinfra/fp8`):** no host-level difference on any battery on 2026-10-18. Tool
  calling (T) and handoff (H) were 100% on every eligible host (DeepInfra, a repeat DeepInfra run, Alibaba,
  Decart fp4). Example c is included as a reference reply that matches its peers.

## Examples

### Example a: Llama 3.1 8B with tools, tools apparently not passed through

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.1-8b-instruct`
- **Pin:** `"provider": {"order": ["deepinfra/fp8"], "allow_fallbacks": false, "quantizations": ["fp8"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793167214-tj6jeeJVz41h45QeSqpB`.
- **What it shows:** the reply is plain text ("I can't help you book a table at a specific restaurant. If you'd like to make a reservatio...") with no tool call, and `prompt_tokens` is 35. The identical request reported 1,001 prompt tokens on CoreWeave and 743 on Groq.
- **Re-run 2026-11-05:** reproduced. Prompt tokens 35.

### Example b: Llama 3.3 70B, a correct tool call

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `meta-llama/llama-3.3-70b-instruct`
- **Pin:** `"provider": {"order": ["deepinfra/turbo"], "allow_fallbacks": false, "quantizations": ["fp8"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-28 (Tier 7), `generation_id` `gen-1793168896-d6LRLJ1CSDlo51molpb3`.
- **What it shows:** the call is `{"restaurant_name": "Green Table", "date": "2027-11-23", "time": "16:30", "party_size": 8}`, with `party_size` as the integer 8. This is the same request as CoreWeave's and Novita's example a.
- **Re-run 2026-11-05:** reproduced.

### Example c: DeepSeek V4.1 Flash, matching peers

- **Item:** `T001`, prompt: "Book a table for 8 at "Green Table" on 2027-11-23 at 16:30."
- **Tools offered:** `convert_currency`, `book_restaurant`, `translate_text`, `create_calendar_event`. **Expected:** one call to `book_restaurant` with `{"date": "2027-11-23", "party_size": 8, "restaurant_name": "Green Table", "time": "16:30"}`.
- **Model:** `deepseek/deepseek-v4.1-flash`
- **Pin:** `"provider": {"order": ["deepinfra/fp8"], "allow_fallbacks": false, "quantizations": ["fp8"]}`
- **Other settings:** `temperature: 0`, `max_tokens: 1024`, `tool_choice: "auto"`, single user message, no system prompt, tools as OpenAI-style `tools`.
- **Original run:** 2026-10-18 (Tier 6 main run), `generation_id` `gen-1792357097-E0ntWGl2PxF6NNIW8ORa`.
- **What it shows:** a correct call, `{"restaurant_name": "Green Table", "date": "2027-11-23", "time": "16:30", "party_size": 8}`. Alibaba, Decart and the repeat DeepInfra run returned the same call on this item. DeepSeek V4.1 Flash was not in the 2026-10-28 re-check, so the original is from 2026-10-18.
- **Re-run 2026-11-05:** reproduced.
