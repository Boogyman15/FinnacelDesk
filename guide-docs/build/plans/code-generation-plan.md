# Code Generation Plan - Module 1

## Implementation Steps for `call_gemini()` in `gemini_client.py`

### Step 1: Set up timing and retry wrapper
- [x] Record the start time before any attempt using `time.time()`
- [x] Create an inner function that will do the actual Gemini call
- [x] Apply tenacity's `@retry` decorator to the inner function with:
  - `stop_after_attempt(3)` - maximum 3 attempts
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between retries

**Why:** We need to measure total time including retries, so we start the timer outside the retry logic. The retry decorator handles the exponential backoff automatically.

### Step 2: Implement the Gemini API call
- [x] Inside the inner function, create the Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Store the response object

**Why:** This is the actual API call that sends the user's question to Gemini with the desk's system instruction.

### Step 3: Extract and format the response data
- [x] Get the reply text: `response.text` (use empty string if missing)
- [x] Get the token counts from `response.usage_metadata`:
  - `prompt_token_count` → rename to `input_tokens`
  - `candidates_token_count` → rename to `output_tokens`
  - `total_token_count` → rename to `total_tokens`
- [x] Create the `usage_metadata` dict with the renamed keys

**Why:** The test expects specific field names, and LangSmith reads this dict to calculate cost.

### Step 4: Handle retry exhaustion
- [x] Wrap the call to the inner function in a try-except block
- [x] Catch tenacity's `RetryError` exception
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` when retries are exhausted

**Why:** When all 3 attempts fail, tenacity raises `RetryError`. We convert this to our custom `GeminiAPIError` so `handler.py` can show a friendly message to the user.

### Step 5: Calculate duration and return
- [x] Calculate total duration: `time.time() - start_time`
- [x] Return the dict with three keys:
  - `reply`: the answer text
  - `usage_metadata`: the token counts dict
  - `duration`: the elapsed time as a float

**Why:** The duration includes all retry attempts and waits, giving the real cost to the user. The return format matches what `handler.py` expects.

## Verification After Implementation

Run these commands in order and confirm each passes:

1. `uv run pytest tests/test_module1.py` → 6 passed, 1 skipped
2. `uv run ask.py "What is FinnacleDesk?" --as E012` → JSON with reply and usage
3. `uv run check.py` → All 7 checks PASS
4. Test the chat endpoint using TestClient → Response with reply, steps, usage
