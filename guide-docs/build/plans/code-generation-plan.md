# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Write a helper function `_normalize_vendor(vendor: str) -> str` that strips leading/trailing spaces, collapses runs of spaces to one space, and converts to uppercase. This keeps the duplicate-checking logic clean.

- [x] **Step 2:** At the start of `decide_claim()`, build the duplicate detection set by iterating over `earlier_claims` and creating a set of `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples.

- [x] **Step 3:** Implement the FIN-001 meal limit check. Look up the grade in `rules["meal_limit"]`. If the grade is not found, record the check with passed=False and a message like "Grade 'X' has no known meal limit". If the grade is found, compare `claim["amount"]` to the limit: passed = (amount <= limit), with a checked message like "₹2,500 against limit of ₹2,500 for grade 3".

- [x] **Step 4:** Implement the FIN-003 deadline check. Convert `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`, calculate the age in days as `(today - expense_date).days`, and compare to `rules["max_age_days"]`. Record passed = (age <= max_age_days), with a checked message like "Expense date 2026-11-09 is 30 days old (limit: 30 days)".

- [x] **Step 5:** Implement the FIN-008 duplicate check. Normalize the claim's vendor, pair it with the expense_date, and check if the pair is in the duplicate set. Record passed = (pair not in set), with a checked message like "No duplicate found" or "Duplicate of earlier claim (Cafe Aroma, 2026-12-07)".

- [x] **Step 6:** Build the checks list with the three check dictionaries (FIN-001, FIN-003, FIN-008), each with rule_id, name, checked, and passed.

- [x] **Step 7:** Determine the decision and decided_by based on which checks failed. If FIN-008 failed, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. If FIN-003 failed, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`. If FIN-001 failed or the grade has no limit, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`. If all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all eleven tests pass.

- [x] **Step 9:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [x] **Step 10:** Run the full receipt flow: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the response includes "Approved automatically (AUTO-001)".

- [x] **Step 11:** Run `uv run check.py` and verify every line passes.

