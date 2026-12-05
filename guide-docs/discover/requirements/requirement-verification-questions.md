# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed responses
If Gemini returns a response object but with an empty text field or missing usage_metadata, should we:

A. Treat it as a successful call and return empty strings/zero tokens  
B. Treat it as a failure and retry (counts toward the 3 attempts)  
C. Raise GeminiAPIError immediately without retry  
D. Other (please describe)

**Recommended: A** - The tests expect us to return whatever Gemini gives us, even if it's empty.

[Answer]: B

---

## Question 2: What exceptions trigger a retry?
The tests show `RuntimeError` being retried. Should we retry on:

A. All exceptions from the Gemini call  
B. Only network/transient errors (RuntimeError, ConnectionError, TimeoutError)  
C. Only specific Gemini API errors (5xx status codes)  
D. Other (please describe)

**Recommended: A** - Retry all exceptions to handle any transient issue, then raise GeminiAPIError after 3 attempts.

[Answer]:A

---

## Question 3: Duration measurement with retries
When a call requires retries, should `duration` include:

A. Only the final successful call's time  
B. The total time including all retry attempts and wait periods  
C. The sum of all attempt times, excluding wait periods  
D. Other (please describe)

**Recommended: B** - Total elapsed time gives the real cost to the user waiting for an answer.

[Answer]:B

---

## Question 4: Token count format
The response's `usage_metadata` has fields like `prompt_token_count`. Should we return them:

A. With the original field names (`prompt_token_count`, `candidates_token_count`, `total_token_count`)  
B. Renamed to match the test expectations (`input_tokens`, `output_tokens`, `total_tokens`)  
C. Both sets of names  
D. Other (please describe)

**Recommended: B** - The test `test_it_returns_the_real_token_counts` expects the dict to have keys `input_tokens`, `output_tokens`, `total_tokens`.

[Answer]:B

---

## Question 5: GeminiAPIError message content
When all 3 attempts fail, the error message should:

A. Include the last exception's message (e.g., "Gemini call failed after 3 attempts: 503 The model is overloaded")  
B. Be a generic message (e.g., "Gemini API unavailable after 3 attempts")  
C. Include the count of attempts only (e.g., "Failed after 3 attempts")  
D. Other (please describe)

**Recommended: B** - A short, consistent message as the rules specify, without exposing internal error details.

[Answer]:B

---

## Assumptions

1. The `MODEL_NAME` variable is already correctly set to `"gemini-3.5-flash-lite"` and should not be changed
2. The `GEMINI_API_KEY` environment variable is set in `.env` and is valid
3. The `@traceable` decorator is already configured correctly and will automatically read the `usage_metadata` from our return dict
4. We should use tenacity's decorators (`@retry`) rather than manual try-catch loops for the retry logic
5. The wait times (exponential backoff with multiplier=1, min=1, max=4 seconds) mean: 1s, 2s, 4s between attempts
6. We don't need to handle conversation history in this module (that's for Module 3)
