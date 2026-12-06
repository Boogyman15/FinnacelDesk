# Requirement verification questions: Module 4

## Question 1: Order of rule evaluation
When multiple rules fail, which rule's ID goes in `decided_by`?

**Options:**
A. The first rule that fails (FIN-001 beats FIN-003 beats FIN-008)
B. The last rule that fails (FIN-008 beats FIN-003 beats FIN-001)
C. FIN-008 (duplicate) always wins if it fails, then FIN-003 (deadline), then FIN-001 (limit)
D. Other (please describe)

**Recommended:** C — the tests show that a duplicate wins over the deadline, suggesting duplicates have the highest priority, then deadlines, then limits.

**Reason:** The test `test_a_duplicate_wins_over_the_deadline` files a claim that is both a duplicate and past the 30-day deadline, and expects `decided_by` to be "FIN-008".

[Answer]:

---

## Question 2: Vendor normalization details
When comparing vendor names, how should we normalize spaces and capitals?

**Options:**
A. Strip leading/trailing spaces, collapse internal runs of spaces to one space, convert to uppercase
B. Remove all spaces completely, convert to uppercase
C. Strip and lowercase only, leave internal spaces as-is
D. Other (please describe)

**Recommended:** A — this matches the test where "Cafe  Aroma " (two spaces, trailing space) equals "CAFE AROMA".

**Reason:** The test expects "Cafe  Aroma " to match "CAFE AROMA", which means we collapse multiple spaces and ignore case.

[Answer]:

---

## Question 3: Date comparison for the deadline
When checking if a claim is within 30 days, what counts as "30 days old"?

**Options:**
A. today - expense_date <= 30 (so 30 days passes, 31 fails)
B. today - expense_date < 30 (so 29 passes, 30 fails)
C. The age in calendar days, not business days
D. Other (please describe)

**Recommended:** A and C — the test shows expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days), and "2026-11-08" fails (31 days).

**Reason:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` define this exactly.

[Answer]:

---

## Question 4: Empty or unknown grade handling
When an employee's grade is empty string "" or not in the meal_limit dictionary, what should happen?

**Options:**
A. Use a default limit (e.g., the lowest grade's limit)
B. Treat as manager_review immediately (no limit known)
C. Refuse the claim with FIN-001
D. Other (please describe)

**Recommended:** B — anything not clearly fine goes to manager review, never to approval.

**Reason:** `test_no_known_limit_for_the_grade_goes_to_the_manager` expects "manager_review" for grade="".

[Answer]:

---

## Question 5: Multiple checks structure
Each check in the `checks` list must have rule_id, name, checked, and passed. What should `name` contain?

**Options:**
A. A human-readable description like "Meal limit check" or "Deadline check"
B. The same as rule_id
C. The rule title from the handbook
D. Other (please describe)

**Recommended:** A — a short, clear description that tells someone reading the checks what was tested.

**Reason:** The test verifies that `checked` exists and `passed` is boolean, so `name` should help humans understand what each rule does.

[Answer]:

---

## Question 6: When all rules pass but amount is exactly at limit
If amount equals the meal limit exactly (e.g., ₹2500 for grade 3), should this pass or fail FIN-001?

**Options:**
A. Pass (at or under the limit is fine)
B. Fail (must be strictly under)
C. Send to manager review to be safe
D. Other (please describe)

**Recommended:** A — the test `test_exactly_at_the_meal_limit_passes` expects a claim of ₹2500 for grade 3 to be approved.

**Reason:** The docstring says "amount at or under the limit" and the test confirms this.

[Answer]:

---

## Assumptions

Based on the tests and docstring, I'm assuming:

1. **The three rules run in order** (FIN-001, FIN-003, FIN-008), and all three checks are always recorded in `checks`, even if an earlier rule fails.

2. **The function never raises an exception** for bad input; instead it returns manager_review for anything unclear (missing grade, invalid date format if that happens, etc.).

3. **The `checked` field in each check** should describe what was compared in plain language, like "₹2600 against limit of ₹2500 for grade 3" or "expense date 2026-11-08 is 31 days old (limit: 30 days)".

4. **All date fields in the claim are strings** in YYYY-MM-DD format, and we convert them to `datetime.date` objects for comparison.

5. **The earlier_claims list** may be empty (new employee, or first claim), and the duplicate check passes if no duplicates are found.

6. **Vendor comparison is case-insensitive and space-normalized**, so we build the duplicate set with normalized (vendor, date) tuples.

Please confirm these assumptions or correct any that are wrong.

