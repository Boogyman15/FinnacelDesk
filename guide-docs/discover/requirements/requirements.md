# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim should be approved automatically, refused, or sent to a manager for review. The decision is made in pure Python code that cannot be manipulated by text on a receipt.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks that the claim amount is at or under the meal limit for the employee's grade. Grade limits: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade is empty or not in the rules, or if the amount exceeds the limit, the claim goes to manager review (not approval). Exactly at the limit passes.

**Test:** `test_exactly_at_the_meal_limit_passes` expects ₹2,500 for grade 3 to be approved; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` expects ₹2,501 to go to manager review.

### FR2: Check the 30-day deadline (FIN-003)
The function checks that the expense date is at most 30 calendar days before today. A claim exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes` expects expense_date 2026-11-09 to pass when today is 2026-12-09 (30 days); `test_thirty_one_days_old_is_refused_by_fin_003` expects 2026-11-08 to be refused (31 days).

### FR3: Check for duplicates (FIN-008)
The function checks that no earlier claim from this employee has the same vendor and expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". A duplicate is refused with decided_by "FIN-008". The check uses a set of normalized (vendor, date) pairs built once from earlier_claims, so each lookup is fast regardless of how many earlier claims exist.

**Test:** `test_a_duplicate_is_refused_by_fin_008` expects a claim with vendor "Cafe  Aroma " to be refused when an earlier claim has vendor "CAFE AROMA" and the same date; `test_same_vendor_on_another_day_is_not_a_duplicate` expects the same vendor on a different date to pass.

### FR4: Return the decision structure
The function returns a dictionary with `decision` (one of "approved", "refused", "manager_review"), `decided_by` (the rule ID if refused or approved, empty string for manager_review), and `checks` (a list of three check dictionaries, one per rule). Each check has `rule_id`, `name`, `checked` (what was compared), and `passed` (True or False).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` expects decision "approved" with decided_by "AUTO-001" and all three checks passed; `test_each_check_says_what_was_compared` verifies that every check has a `checked` field and a boolean `passed` field.

### FR5: Priority when multiple rules fail
If both the duplicate check and the deadline check fail, the duplicate wins (decided_by is "FIN-008", not "FIN-003"). All three checks are still recorded in the checks list, in order: FIN-001, FIN-003, FIN-008.

**Test:** `test_a_duplicate_wins_over_the_deadline` expects decided_by "FIN-008" for a claim that is both a duplicate and past the deadline.

## Guardrails

**G1: No external calls.** `decide_claim()` must be pure Python: no AI call, no file read, no database query, no call to `datetime.now()`. Everything it needs arrives as arguments. This makes the function impossible to manipulate with text on a receipt, and easy to test without setting up keys or databases.

**How enforced:** The function signature takes `today` as an argument instead of calling the clock. The tests pass in fixed dates and expect fixed results. No imports of AI libraries, file I/O, or database clients are added to `claim_rules.py`.

**G2: Anything unclear goes to manager review, never to approval.** If the grade has no limit in the rules, or the amount is over the limit, the decision is "manager_review" with decided_by empty string. Only a claim that clearly passes all three rules is approved.

**How enforced:** The code checks `if grade not in rules["meal_limit"]` and returns manager_review. The code checks `if amount > limit` and returns manager_review. The tests `test_no_known_limit_for_the_grade_goes_to_the_manager` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verify this.

**G3: Dates are compared as date objects, not strings.** Comparing "2026-11-08" and "2026-12-09" as strings would give the wrong result. The code converts the claim's expense_date string to a `datetime.date` object before calculating the age in days.

**How enforced:** The code calls `date.fromisoformat(claim["expense_date"])` and compares `(today - expense_date).days` to the max_age_days. The tests pass date objects and expect correct calendar-day calculations.

## How requirements will be tested

Each requirement maps to one or more locked tests in `tests/test_module4.py`:
- **FR1** (meal limit): `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2** (deadline): `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3** (duplicates): `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- **FR4** (structure): `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`
- **FR5** (priority): `test_a_duplicate_wins_over_the_deadline`

Success is `uv run pytest tests/test_module4.py` passing every test, `uv run pytest` passing all earlier modules' tests, the full receipt flow (`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`) returning "Approved automatically (AUTO-001)", and `uv run check.py` passing every line.
