# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function.

**What changes:**
- Add retry decorator using tenacity (`@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`)
- Measure total duration with `time.time()` before and after the call
- Create Gemini client with API key from environment
- Call `client.models.generate_content()` with model, contents, and config
- Extract reply text from response (or return `""` if none)
- Extract token counts from response's `usage_metadata`
- Return dict with `reply`, `usage_metadata`, and `duration`
- Catch all exceptions after retries and raise `GeminiAPIError`

**What stays the same:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class
- The `@traceable` decorator (must remain on the line above `call_gemini()`)
- Function signature: `call_gemini(message_text: str, system_instruction: str) -> dict`

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - checks reply extraction
- `test_it_returns_the_real_token_counts` - checks token count mapping
- `test_it_sends_the_question_and_the_instruction` - checks API call parameters
- `test_it_reports_how_long_the_call_took` - checks duration measurement
- `test_a_failure_is_retried` - checks single retry works
- `test_it_gives_up_after_three_attempts` - checks 3-attempt limit
- `test_live_gemini_answers` - (skipped unless RUN_LIVE=1) tests real API

## Tests to Run

After implementing the function:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: 6 tests pass, 1 skipped (the live test)

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with non-empty `reply` and `usage` with token counts > 0

3. **Route test:** `uv run check.py`
   - Expected: All 7 checks pass

## What We Will Not Do

- Not changing any other files (`main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, or the test file)
- Not adding conversation history support (that's Module 3)
- Not adding image handling (Module 1 is text-only)
- Not adding custom error messages for different failure types (generic retry is sufficient)
- Not adding metrics or additional logging beyond what's already there
- Not modifying the library versions in `pyproject.toml`
