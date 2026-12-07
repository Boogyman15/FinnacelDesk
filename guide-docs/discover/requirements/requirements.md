# Requirements: Signed Approval Links

## Goal

Implement four functions in `links.py` that allow the manager to approve or reject expense claims through secure, time-limited links. Each link carries a cryptographic signature that prevents forgery, and decisions are recorded atomically so only the first click counts.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the given key, returning 64 lowercase hexadecimal characters.

**How it works:** Python's `hmac.new()` takes the key and payload (as UTF-8 bytes), uses SHA256 as the hash function, and `.hexdigest()` produces the hex string.

**Test:** Signing "EXP-0035.approve.1800172800" with a 32-byte key produces the expected 64-character hex signature; different payloads or keys produce different signatures.

---

### FR2: Token Construction
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature` where the signature covers the first three parts.

**How it works:** Join the three parts with dots, call `sign()` on that string, append the signature as the fourth part.

**Test:** A token for "EXP-0035", "approve", with a future expiry starts with "EXP-0035.approve." and has exactly three dots.

---

### FR3: Token Validation
`check_token(token, key, now)` validates a token's format, signature, and expiry. It returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**How it works:**
1. Check the token matches the pattern: `EXP-\d+` for claim ID, "approve" or "reject" for decision, digits for expiry, 64 hex characters for signature
2. Split the token, reconstruct the payload (first three parts), compute the expected signature using `sign()`
3. Compare signatures with `hmac.compare_digest()` (not `==`) to prevent timing attacks that could reveal partial signature matches
4. Check if `now >= expires_at` (expired), or return "ok"
5. For invalid tokens, return empty strings for claim_id and decision

**Test:** A good token returns ("ok", claim_id, decision); changing any character, using the wrong key, or a malformed token returns ("invalid", "", ""); a token at or past its expiry returns ("expired", claim_id, decision).

---

### FR4: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting. Returns `True` if this was the first click, `False` if someone already decided.

**How it works:** Execute one UPDATE statement with a WHERE clause that includes both the claim_id match AND `status = 'manager_review'`. SQLite's `cursor.rowcount` tells us if a row changed: 1 means first click wins, 0 means already decided. The function doesn't commit; `approvals.py` manages the transaction.

**Test:** First call with "approved" changes the status and returns True; second call with "rejected" changes nothing and returns False; a claim that isn't waiting (status = 'refused') is never changed.

---

## Guardrails

### G1: Signatures Cannot Be Forged
Using HMAC-SHA256 with a 32-byte secret key means an attacker cannot create a valid signature without the key. Changing any character in the token (the claim ID, decision, expiry, or signature itself) makes the signature check fail.

**Enforced by:** `check_token()` reconstructs the expected signature and compares it with `hmac.compare_digest()`, which is a constant-time comparison. Using `==` would leak information through timing: a longer match takes slightly longer to fail, helping an attacker guess characters. `hmac.compare_digest()` always takes the same time regardless of how many characters match.

**Test:** A token signed with a different key returns "invalid"; changing any single character in a valid token returns "invalid".

---

### G2: Expired Links Are Refused
Links have a 48-hour expiry (set by `approvals.py`). Once expired, they cannot record a decision.

**Enforced by:** `check_token()` compares `now >= expires_at` and returns "expired" for any token at or past its expiry timestamp.

**Test:** A token with `expires_at = now - 1` returns "expired"; a token with `expires_at = now` also returns "expired".

---

### G3: Only the First Decision Counts
If the manager clicks Approve and then Reject (or clicks the same link twice), only the first click changes the database. Even if two clicks arrive at exactly the same moment, only one succeeds.

**Enforced by:** `record_decision()` uses a single guarded UPDATE with `WHERE status = 'manager_review'`. SQLite's transaction isolation (BEGIN IMMEDIATE in `approvals.py`) ensures that only one transaction can hold the write lock. The transaction that wins the lock either finds the status is still 'manager_review' (changes 1 row, returns True) or finds it's already changed (changes 0 rows, returns False). There's no separate read-then-write, which would create a race condition.

**Test:** After the first call succeeds, a second call with a different decision returns False and the status remains unchanged.

---

### G4: The Secret Key Never Leaves approvals.py
The key is stored in `data/approval.key` (which is in `.gitignore`) and is only loaded by `approvals.py._load_key()`. The four functions accept the key as a parameter but never print, log, or store it.

**Enforced by:** The functions only use the key for signing and comparison, never for output. The key check at Finish ensures it's not accidentally committed.

**Test:** At Finish, `git diff --cached --name-only | xargs grep -lsE "<pattern>"` finds no keys in staged files.

---

## Testing Strategy

- **Unit tests:** `tests/test_module5.py` (locked) tests each function directly with known inputs and outputs
- **Integration test:** `uv run approvals.py list` shows the full flow: loading the key, making tokens, displaying links
- **End-to-end test:** `uv run approvals.py decide "<link>"` exercises token checking and decision recording
- **Quality checks:** `uv run check.py` verifies code style and project rules
- **Regression:** `uv run pytest` ensures earlier modules still work
