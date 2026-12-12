# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When Gemini fails after 3 retries, should `call_gemini()` raise `GeminiAPIError` for **all** exception types (network errors, rate limits, model errors), or only for specific cases?

A) Catch all exceptions during the Gemini call and retry, then raise `GeminiAPIError` after 3 attempts  
B) Only retry on specific exceptions like rate limit/503 errors  
C) Let some exceptions (like authentication errors) fail immediately without retry  
D) Other (please describe)

**Recommended:** A - The tests show `RuntimeError("503...")` being retried, and `handler.py` catches `GeminiAPIError` generically, suggesting we should retry all failures and let the handler decide how to present them.

[Answer]:The tests show `RuntimeError("503...")` being retried, and `handler.py` catches `GeminiAPIError` generically, suggesting we should retry all failures and let the handler decide how to present them.

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or missing), what should `reply` contain?

A) Return empty string "" (the docstring says this)  
B) Return a placeholder like "No response"  
C) Raise an exception  
D) Other (please describe)

**Recommended:** A - The docstring explicitly says `reply` should be `""` if there's no text.

[Answer]:

---

## Question 3: Duration measurement
Should `duration` include only the successful call time, or the total time including all retry attempts?

A) Total time including all retries (more useful for monitoring)  
B) Only the final successful call  
C) Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries," which is clearer for understanding actual latency.

[Answer]:The docstring says "the seconds the call took, including any retries," which is clearer for understanding actual latency.

---

## Question 4: Retry wait times
The rules specify `wait_exponential(multiplier=1, min=1, max=4)`. Should I use exactly these parameters?

A) Yes, use exactly these parameters  
B) Adjust for better performance (please specify)  
C) Other (please describe)

**Recommended:** A - The rules give specific parameters as an example, and they're reasonable (1s, 2s, 4s waits).

[Answer]:The rules give specific parameters as an example, and they're reasonable (1s, 2s, 4s waits).

---

## Question 5: Logging during retries
Should the function log retry attempts, or stay silent and only log through LangSmith's tracing?

A) Add logging for each retry attempt (helps debugging)  
B) Stay silent, let LangSmith handle observability  
C) Other (please describe)

**Recommended:** A - The existing code uses logging extensively, and seeing retry attempts helps during development and debugging.

[Answer]:

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The `@traceable` decorator stays unchanged** - It's explicitly marked as "given" and must remain.

2. **Token count field names** - The function returns `usage_metadata` with keys `input_tokens`, `output_tokens`, `total_tokens`, mapped from Gemini's `prompt_token_count`, `candidates_token_count`, `total_token_count`.

3. **No history handling** - Module 1 sends only the current message; conversation history comes in Module 3.

4. **API key is always present** - The `.env` check happens in `check.py`, so `call_gemini()` can assume the key exists.

5. **TestClient vs real server** - Tests use `FakeClient`; `check.py` and `ask.py` will call the real Gemini API.
