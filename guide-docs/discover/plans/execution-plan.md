# Execution Plan: Signed Approval Links

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions that are currently raising `NotImplementedError`. The docstrings already define the contracts; I'll implement them.

**Changes:**
- `sign()`: Add imports for `hmac` and `hashlib`, compute HMAC-SHA256, return as lowercase hex
- `make_token()`: Join the three parts with dots, call `sign()`, append the signature
- `check_token()`: Validate format with regex, split and reconstruct payload, verify signature with `hmac.compare_digest()`, check expiry
- `record_decision()`: Execute a guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, check `cursor.rowcount`, return boolean

**Why only this file:** The module rules say "Change only `links.py`" and the given files (`approvals.py`, `approval_pages.py`) already call these functions correctly.

---

## Files Not Changing

- `approvals.py` (given) - Already manages the key, creates links, handles transactions
- `approval_pages.py` (given) - Already provides the web interface
- `tests/test_module5.py` (locked) - The test contract we implement against
- All other project files - No changes needed outside the four functions

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module5.py` already has complete coverage:
- Signature generation (correct HMAC-SHA256, different inputs produce different outputs)
- Token construction and parsing
- Validation of good tokens, expired tokens, forged tokens, malformed tokens
- First click wins behavior with concurrent attempts

If desired, I could add extra tests in a new file, but the locked tests are sufficient.

---

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - The module's unit tests
2. **`uv run pytest`** - All tests including earlier modules (regression check)
3. **`uv run approvals.py list`** - Integration test showing real links
4. **`uv run approvals.py decide "<link>"`** - End-to-end test of decision recording
5. **`uv run check.py`** - Code quality and project rules

---

## What I Will Not Do

- Change any given files or the locked test file
- Add database migrations (the schema in `approvals.py` already exists)
- Modify the web UI (the pages already work)
- Change how the key is stored or loaded (that's in `approvals.py`)
- Add logging or error messages inside `links.py` (the functions are plain Python utilities)
- Write extra validation beyond what the tests require (e.g., checking if the claim exists in the database - `approvals.py` already does that)

---

## Implementation Order

1. Import the required modules at the top of `links.py`
2. Implement `sign()` first (the foundation for the others)
3. Implement `make_token()` (uses `sign()`)
4. Implement `check_token()` (uses `sign()` for comparison)
5. Implement `record_decision()` (database operation, independent of the signature functions)
6. Run all tests and verify success criteria
