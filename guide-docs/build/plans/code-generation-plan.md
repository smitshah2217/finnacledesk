# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Add retry decorator to call_gemini()
- [x] Add `@retry` decorator from tenacity above the function (but below the existing `@traceable`)
- [x] Configure with `stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure with `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between retries
- [x] Add `reraise=True` so the final exception propagates after all retries fail

### Step 2: Set up duration measurement
- [x] Record start time with `start_time = time.time()` at the beginning of the function body
- [x] Calculate duration with `duration = time.time() - start_time` before returning
- [x] Duration measurement must be outside the try-except block so it captures total time including retries

### Step 3: Call Gemini API
- [x] Create client with `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config with `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API with `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Wrap the API call in a try-except block

### Step 4: Extract reply text
- [x] Get reply from `response.text` 
- [x] Handle case where response has no text by using `getattr(response, "text", "")` or similar
- [x] Store in variable `reply_text`

### Step 5: Extract token counts
- [x] Get `usage_metadata` from response with `response.usage_metadata`
- [x] Create dict with keys: `input_tokens` (from `prompt_token_count`), `output_tokens` (from `candidates_token_count`), `total_tokens` (from `total_token_count`)
- [x] Store in variable `usage_metadata`

### Step 6: Handle exceptions and return
- [x] In the except block, catch all exceptions
- [x] Raise `GeminiAPIError` with a descriptive message like "Gemini API call failed after 3 attempts: {error message}"
- [x] Return dict with three keys: `{"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

### Step 7: Remove placeholder
- [x] Delete the `raise NotImplementedError(...)` line that's currently in the function

## Verification After Each Step

After completing all steps:
- Run `uv run pytest tests/test_module1.py` - all 6 tests should pass, 1 skipped
- Check that the `@traceable` decorator is still present and unchanged
- Verify no print statements or logs contain API keys
