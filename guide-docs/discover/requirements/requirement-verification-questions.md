# Requirement Verification Questions - Module 5

## Q1: Token format validation strictness
When checking a token's form in `check_token()`, how strict should the claim ID pattern matching be?

**Options:**
- A. Accept any claim ID format (just check it's not empty)
- B. **Check that it matches the pattern EXP-\d+ (e.g., EXP-0035) [RECOMMENDED]** - This matches what the test shows and prevents accepting invalid claim IDs
- C. Only validate that claim_id exists in the database
- D. Other (please describe)

**Reasoning:** The test file shows examples like "EXP-0035", and the docstring explicitly mentions this format. Validating the pattern early prevents bad tokens from reaching the database.

[Answer]:

---

## Q2: Expiry boundary condition
When a token's expiry timestamp exactly equals the current time (now == expiry), should it be treated as expired?

**Options:**
- A. **Treat it as expired (now >= expiry means expired) [RECOMMENDED]** - This is the safer choice and matches the test: "at or after its expiry is expired"
- B. Treat it as still valid (only now > expiry means expired)
- C. Add a small grace period (e.g., 1 second)
- D. Other (please describe)

**Reasoning:** The module prompt says "now is at or after the expiry", and security-sensitive time checks typically use >= to avoid edge cases.

[Answer]:

---

## Q3: Invalid token return values
When `check_token()` encounters an invalid token format (before even checking the signature), what should it return for claim_id and decision?

**Options:**
- A. **Return empty strings "" for both [RECOMMENDED]** - The docstring says "For 'invalid', return '' for claim_id and decision"
- B. Return None for both
- C. Return the parsed values even if invalid
- D. Other (please describe)

**Reasoning:** This is explicitly stated in the docstring and confirmed by the test expectations.

[Answer]:

---

## Q4: Transaction safety in record_decision()
The function must not commit, but should it handle exceptions or just let them propagate?

**Options:**
- A. **Let exceptions propagate; approvals.py owns error handling [RECOMMENDED]** - The function is called inside approvals.py's transaction block which has its own try/except
- B. Catch and log exceptions, return False
- C. Wrap in try/except and re-raise with more context
- D. Other (please describe)

**Reasoning:** The rule says "approvals.py runs this inside its own transaction", and looking at approvals.py's `decide()` function, it already has exception handling and rollback logic.

[Answer]:

---

## Assumptions

1. **The secret key is always 32 bytes:** The test uses `KEY = b"k" * 32` and `approvals.py` creates it with `secrets.token_bytes(32)`.

2. **Signature must be lowercase hex:** The test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))` and expects lowercase in the expected signature.

3. **The decision field is always "approve" or "reject":** The module context and tests only use these two values, and `approvals.py` defines `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

4. **The expiry field is always a valid integer:** The token is built by `approvals.py` which always provides an int from `int(datetime.timestamp())`.

5. **The database already has foreign key constraints:** The schema in `approvals.py` shows `REFERENCES claims(claim_id)`, so invalid claim IDs will fail at the database level if they somehow pass our checks.

6. **Race conditions are handled by SQLite's locking:** The `BEGIN IMMEDIATE` in `approvals.py` ensures the transaction locks the database immediately, preventing concurrent modifications.
