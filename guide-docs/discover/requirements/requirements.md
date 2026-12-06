# Requirements: get_my_expense_claims Tool

## Goal

Add a tool to the FinnacleDesk MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, no matter how the question is phrased.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims for the employee who is asking, in JSON format. Claims are sorted by submission date, newest first.

**Test:** Call the tool as employee E017. Result includes only claim EXP-0033 (E017's claim). No claims from E012, E013, or any other employee appear.

### FR2: Accept no inputs
The tool has no input parameters. The AI model cannot specify an employee ID or any other filter. The Pydantic input model accepts no fields.

**Test:** Read the tool's input schema from the MCP server. The schema's `properties` field is empty or absent.

### FR3: Read the asker from the system
The tool reads `asker_id` from `ctx.request_context.meta`, which the desk sets before calling the tool. The AI model never sees or sets this value.

**Test:** Call the tool with no `asker_id` in the request meta. The tool raises an error that mentions "asker" or "caller identity".

### FR4: Return structured data
Each claim includes these fields in JSON:
- `claim_id`: the claim's ID (string, e.g., "EXP-0033")
- `employee_id`: who submitted it (string, e.g., "E017")
- `expense_date`: when the expense happened (string, YYYY-MM-DD format)
- `vendor`: where the money was spent (string)
- `category`: the expense type (string, e.g., "meal", "local_conveyance")
- `amount`: the amount in rupees (number, e.g., 4200)
- `status`: approval state (string, e.g., "pending", "approved")
- `submitted_on`: when the claim was submitted (string, YYYY-MM-DD format)

**Test:** Call the tool as E017. The returned claim has all eight fields. The `expense_date` is "2026-12-07" (ISO date format), and `amount` is a JSON number.

### FR5: Handle employees with no claims
If an employee has no claims in the data, the tool returns an empty JSON array `[]`, not an error.

**Test:** Call the tool as employee E999 (not in the data). Result is an empty array, and the call succeeds.

## Guardrails

### G1: No cross-employee data leaks
The tool filters claims by `employee_id` matching the `asker_id` from meta. No code path returns another employee's claims.

**Enforcement:** The tool reads only the asker from `ctx.request_context.meta`, never from function parameters. It filters the CSV rows where `employee_id == asker_id` before returning any data.

**Test:** Verify in code review that the filter is `claim["employee_id"] == asker_id` before any claim is added to the result.

### G2: Refuse calls with no asker
If `asker_id` is missing from the request meta, the tool raises an error immediately, before reading any data.

**Enforcement:** The tool checks `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)` and raises a `ValueError` if it's `None` or empty.

**Test:** Call the tool with no meta. The result is an error, and the error message contains "asker" or "identity".

### G3: No output pollution
The MCP server uses standard output for its protocol. The tool logs diagnostics to standard error only, never to stdout.

**Enforcement:** Use `logger.info()` or `logger.error()` for logging, never `print()`.

**Test:** Code review confirms no `print()` statements in the tool function.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3a.py`** (locked, cannot be changed):
   - `test_the_tool_exists`: The server lists a tool named `get_my_expense_claims`
   - `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
   - `test_claims_come_newest_first`: E012's claims are in order EXP-0031, EXP-0027 (by `submitted_on`)
   - `test_each_claim_has_the_described_fields`: All eight fields are present and correctly formatted
   - `test_the_tool_takes_no_inputs`: The input schema has no properties
   - `test_a_call_with_no_asker_is_refused`: Missing asker causes an error
   - `test_an_unknown_employee_gets_no_claims`: E999 receives an empty array

2. **Manual verification with `tools_check.py`**:
   - `uv run tools_check.py --as E017` shows only EXP-0033
   - `uv run tools_check.py --as E012` shows EXP-0031 and EXP-0027, in that order

3. **Code quality check**: `uv run check.py` passes every line

