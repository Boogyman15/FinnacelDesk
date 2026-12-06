# Code Generation Plan: get_my_expense_claims Tool

## Implementation Steps

### Step 1: Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] This enforces that the tool accepts no parameters from the AI model

### Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] No other parameters - the tool takes no input

### Step 3: Write the tool's docstring for the AI model
- [x] Describe what the tool returns: the calling employee's expense claims
- [x] List all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- [x] Specify formats: dates as YYYY-MM-DD, amounts as numbers in rupees
- [x] State that it takes no input
- [x] Mention claims are sorted newest first

### Step 4: Read and validate the asker
- [x] Get `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if `asker_id` is None or empty string
- [x] Raise `ValueError("Missing asker information")` if no asker
- [x] Log the call with `logger.info()`

### Step 5: Read the claims CSV file
- [x] Import `csv` and `Path` modules
- [x] Build path to `data/expense_claims.csv` relative to the server file
- [x] Open and read with `csv.DictReader`
- [x] Store all rows in a list for filtering and sorting

### Step 6: Filter claims for the asker
- [x] Filter the claims list where `claim["employee_id"] == asker_id`
- [x] Result is a new list with only the asker's claims

### Step 7: Sort claims newest first
- [x] Sort the filtered claims by `submitted_on` field in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

### Step 8: Format the response
- [x] Convert `amount` field from string to int for each claim
- [x] Keep all other fields as strings from the CSV
- [x] Return `json.dumps(claims, ensure_ascii=False)` to match the handbook tool's pattern

### Step 9: Verify no print statements
- [x] Confirm all logging uses `logger.info()` or `logger.error()`, never `print()`
- [x] This prevents breaking the MCP protocol on stdout

## Checklist Verification

Before marking this stage complete, verify:
- [x] The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] A Pydantic model with no fields validates the input
- [x] The docstring describes all fields and formats
- [x] No print statements exist
- [x] mcp version stays at 1.30.0

