# Execution Plan: get_my_expense_claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function at the end of the file (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server file where tools are defined. The existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Create an empty Pydantic input model (no fields) to validate that the tool accepts no parameters
- Define the tool function with `@mcp.tool()` decorator
- Write a descriptive docstring for the AI model explaining what the tool returns, field formats, and that it takes no input
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise `ValueError` if `asker_id` is missing
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter claims where `employee_id` matches `asker_id`
- Sort by `submitted_on` in descending order (newest first)
- Convert `amount` from string to number
- Return JSON string using `json.dumps()`
- Log actions to `logger.info()` for diagnostics

## Files NOT Changing

- `tests/test_module3a.py` - locked test file
- `mcp_runtime.py` - already passes `asker_id` correctly
- `data/expense_claims.csv` - data file, read-only
- `data/employees.csv` - not needed for this tool
- `pyproject.toml` - all dependencies already present

## Tests to Write

No new test files. The locked tests in `tests/test_module3a.py` already cover all requirements:
- Tool exists and is callable
- Returns only the asker's claims
- Claims sorted newest first by `submitted_on`
- All eight fields present with correct formats
- No input parameters accepted
- Missing asker causes error
- Unknown employee gets empty array

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - all tests must pass
2. `uv run tools_check.py --as E017` - should show only EXP-0033
3. `uv run tools_check.py --as E012` - should show EXP-0031, EXP-0027 in that order
4. `uv run check.py` - code quality checks must all pass

## What This Plan Does NOT Do

- Does not build the agent that decides when to call this tool (that's Module 3b)
- Does not add pagination (the test data is small enough to return all claims at once)
- Does not validate claim data for correctness (we trust the CSV data as-is)
- Does not add caching (each call reads the CSV fresh, which is fine for a learning module)
- Does not modify the chat page or handler (the tool is tested through `tools_check.py` only)

## Order of Work

1. Create the empty Pydantic input model for validation
2. Write the tool function with its docstring
3. Add asker validation and error handling
4. Implement CSV reading and filtering logic
5. Add sorting by `submitted_on`
6. Format the response as JSON
7. Run all tests and verify success criteria

