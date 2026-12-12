# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send one question to Gemini, receive its answer with accurate token counts, and retry automatically when the service is temporarily unavailable. This function is the bridge between FinnacleDesk and the AI model.

## Functional Requirements

### FR1: Send question and system instruction to Gemini
The function must call Gemini's API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()`, passing:
- `model=MODEL_NAME` (gemini-3.5-flash-lite)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, contents, and config are sent.

### FR2: Return the reply text
Extract the answer from the response's `.text` attribute and return it as `reply`. If no text is available, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply text is correctly extracted.

### FR3: Return accurate token counts
Read token usage from the response's `usage_metadata` and return a dict with:
- `input_tokens` (from `prompt_token_count`)
- `output_tokens` (from `candidates_token_count`)
- `total_tokens` (from `total_token_count`)

These numbers determine LangSmith's cost calculation—never estimate or invent them.

**Test:** `test_it_returns_the_real_token_counts` verifies the exact counts from the response.

### FR4: Return call duration
Measure the total time the call takes, including all retry attempts, and return it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

### FR5: Retry on failure
If a call fails for any reason (network error, rate limit, model overload), retry up to 3 attempts total. Use tenacity with:
- `stop_after_attempt(3)` (try at most 3 times)
- `wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, 2s, 4s between attempts)

After 3 failed attempts, raise `GeminiAPIError` with a short message describing the issue.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried, and `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising the error.

## Guardrails

### G1: API key security
The API key comes only from `os.getenv("GEMINI_API_KEY")` and is never logged, printed, or written to any file. The key stays in `.env`.

**Enforcement:** The code uses `os.getenv()` to read the key. No logging or print statements include the key value. The final Finish check scans staged files for key patterns.

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged—it sends each call to LangSmith with the model name, tokens, and cost.

**Enforcement:** The decorator line is marked "given" and will not be modified. Code review before commit confirms it's intact.

### G3: No changes to locked files
The given files (`main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) must not be changed.

**Enforcement:** Only `gemini_client.py` is modified. Git diff before commit shows only that file staged.

## How Requirements Will Be Tested

1. **Unit tests** (`uv run pytest tests/test_module1.py`): All tests pass, including retry behavior and token count accuracy.

2. **CLI test** (`uv run ask.py "What is FinnacleDesk?" --as E012`): Prints a reply with real token counts greater than zero in the usage section.

3. **Full system check** (`uv run check.py`): All 7 checks pass, including the Gemini API live call and LangSmith tracing configuration.

4. **Key security check** (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`): Finds no API keys in staged files.
