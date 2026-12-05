# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of `call_gemini(message_text, system_instruction)` function.

**What changes:**
- Remove the `raise NotImplementedError` line
- Add the implementation with:
  - Timing wrapper to measure total duration
  - Create Gemini client with API key from environment
  - Call `generate_content()` with model, contents, and config
  - Extract reply text from response
  - Extract and rename token counts from `usage_metadata`
  - Return dict with `reply`, `usage_metadata`, and `duration`
  - Use tenacity's `@retry` decorator for 3 attempts with exponential backoff
  - Wrap retries to convert final failure to `GeminiAPIError`

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

## Files That Stay Unchanged

These files are given and work correctly:
- `handler.py` - message handler that calls `call_gemini()`
- `main.py` - FastAPI server
- `ask.py` - CLI tool
- `check.py` - validation script
- `ui/` - chat page frontend
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies
- `.env` - environment variables

## Tests to Run

After writing the code:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: 6 passed, 1 skipped (the live test)

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with `reply`, `steps`, and `usage` showing real token counts

3. **Full validation:** `uv run check.py`
   - Expected: All 7 checks PASS

4. **Chat page test:** `POST /api/chat` with test message
   - Expected: Response with `reply`, `steps`, and `usage` fields

## What We Will Not Do

- Change any locked test files
- Modify the given files (`handler.py`, `main.py`, etc.)
- Add logging of the API key
- Change library versions in `pyproject.toml`
- Remove or modify the `@traceable` decorator
- Add features beyond the basic Gemini call (conversation history comes in Module 3)

## Work Units

This is **one unit of work**: implement `call_gemini()` in `gemini_client.py` and verify it passes all tests.
