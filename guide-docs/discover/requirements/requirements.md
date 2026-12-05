# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Gemini, get answers back, and report accurate token usage for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
The function must call Google's Gemini API using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client
- `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the existing constant `"gemini-3.5-flash-lite"`)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return answer and real token counts
The function must return a dict with three keys:
- `reply`: the answer text from `response.text` (empty string if none)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.total_token_count`
- `duration`: the total seconds the call took, as a float

Token counts must be the real values from Gemini, never estimated or invented, because LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_answer` checks the reply text, `test_it_returns_the_real_token_counts` checks the token counts dict, `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry on failure
If the Gemini call raises any exception, retry it. Allow at most 3 attempts in all, with exponential backoff (wait 1s before retry 1, 2s before retry 2). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

The `duration` field must include the total elapsed time across all attempts and wait periods.

After 3 failed attempts, raise `GeminiAPIError` with the message: `"Gemini API unavailable after 3 attempts"`.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds on attempt 2. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

## Guardrails

### G1: API key security
The API key must be read from the `GEMINI_API_KEY` environment variable (loaded from `.env`). The key must never be printed to the console, logged, or written into any file.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` only. No print, no logger calls that include the key, no file writes. The existing code already loads `.env` with `load_dotenv()`.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. It must find nothing.

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call to LangSmith with the model name, tokens, and cost, using the `usage_metadata` dict we return.

**Enforcement:** Do not modify or remove the `@traceable` line. Do not change the return dict's structure.

**Test:** Visual inspection of `gemini_client.py` shows the decorator is still present. `uv run check.py` verifies LangSmith tracing works end-to-end.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 tests pass (the 7th is marked `live` and skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints a reply with `usage` showing real token counts > 0
3. **Full system check:** `uv run check.py` - all 7 checks pass, including the Gemini API call
