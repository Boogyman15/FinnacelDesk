# Execution plan: Module 4

## File to change

**`claim_rules.py`** — Replace the `NotImplementedError` in `decide_claim()` with the implementation of the three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate).

## What will be done

1. **Build the duplicate detection set** from `earlier_claims`: normalize each vendor (strip spaces, collapse multiple spaces to one, uppercase) and pair it with the expense_date to create a set of (normalized_vendor, date) tuples. This set is built once at the start of the function.

2. **Implement FIN-001 (meal limit check)**: Extract the employee's grade from the claim, look it up in `rules["meal_limit"]`. If the grade is not in the dictionary, record the check as failed and prepare to return manager_review. If the grade exists, compare the claim amount to the limit: at or under passes, over fails.

3. **Implement FIN-003 (deadline check)**: Convert the claim's expense_date string (YYYY-MM-DD format) to a `datetime.date` object, calculate the age in calendar days as `(today - expense_date).days`, and compare to `rules["max_age_days"]`. Age <= 30 passes, age >= 31 fails.

4. **Implement FIN-008 (duplicate check)**: Normalize the claim's vendor the same way as the duplicate set, pair it with the expense_date, and check if the pair is in the set. If found, the check fails (duplicate).

5. **Build the checks list**: Create three check dictionaries with rule_id, name, checked (a human-readable description of what was compared), and passed (True or False), in the order FIN-001, FIN-003, FIN-008.

6. **Decide the outcome**: If FIN-008 failed, return refused with decided_by "FIN-008". If FIN-003 failed, return refused with decided_by "FIN-003". If FIN-001 failed or the grade has no known limit, return manager_review with decided_by "". If all three passed, return approved with decided_by "AUTO-001".

## Tests to run

- `uv run pytest tests/test_module4.py` — the eleven locked tests that verify each rule, each edge case, and the priority of refusal reasons
- `uv run pytest` — all tests including earlier modules
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — the full receipt flow, expecting "Approved automatically (AUTO-001)"
- `uv run check.py` — style and type checks

## What will not be done

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other given file
- No extra test file (the locked tests are sufficient)
- No refactoring of existing code outside `decide_claim()`
- No changes to the rule card or data files
