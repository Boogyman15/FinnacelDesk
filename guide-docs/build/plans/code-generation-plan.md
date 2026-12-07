# Code Generation Plan: Signed Approval Links

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` (for token validation pattern)

**Why:** These are Python standard library modules needed for HMAC signing and pattern matching.

---

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return `h.hexdigest()` to get the lowercase hex string

**Why:** HMAC-SHA256 requires the payload as bytes, and `.hexdigest()` produces the 64-character hex format the tests expect.

---

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `signature = sign(payload, key)`
- [x] Return `f"{payload}.{signature}"`

**Why:** The token format is the three parts plus the signature, all joined with dots.

---

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Define the validation pattern: `TOKEN_PATTERN = r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$'`
- [x] Try to match the token against the pattern using `re.match()`
- [x] If no match, return `("invalid", "", "")`
- [x] Extract the four parts from the match groups
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures: `if not hmac.compare_digest(signature, expected_sig): return ("invalid", "", "")`
- [x] Check expiry: `if now >= int(expires_at): return ("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`

**Why:** This validates format first (fail fast), then signature (using constant-time comparison to prevent timing attacks), then expiry (business rule).

---

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check the row count: `return cursor.rowcount == 1`

**Why:** The WHERE clause with `status = 'manager_review'` ensures only waiting claims are updated. The row count tells us if the update succeeded (1) or the claim was already decided (0). We don't commit because `approvals.py` manages the transaction.

---

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` to check for regressions
- [x] Run `uv run approvals.py list` to see a waiting claim with links (file RC-10 as E013 if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and confirm all checks pass
