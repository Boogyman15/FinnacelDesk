# Requirement Verification Questions - Module 3a

## Questions

### 1. What should the tool return when an employee has no claims?
**Options:**
A. An empty JSON array `[]`  
B. A JSON object with a message like `{"message": "No claims found"}`  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - An empty array is standard and simplifies the agent's logic. Zero claims is a valid state, not an error.

[Answer]: 

---

### 2. Should the tool include ALL claim statuses (approved, pending, rejected), or only certain ones?
**Options:**
A. All statuses - the employee should see everything they submitted  
B. Only pending and approved  
C. Only approved  
D. Other (please describe)

**Recommended:** A - Employees need to see all their claims to track what's been approved, what's pending, and what was rejected.

[Answer]: 

---

### 3. What error message should appear when there's no asker_id in the request's meta?
**Options:**
A. "No asker_id in request meta"  
B. "Caller identity required"  
C. "Missing asker information"  
D. Other (please describe)

**Recommended:** C - It's clear to both developers and logs, without exposing internal field names like "asker_id" or "meta".

[Answer]: 

---

### 4. When sorting "newest first", which field determines the order?
**Options:**
A. `submitted_on` (when the claim was submitted)  
B. `expense_date` (when the expense occurred)  
C. `claim_id` (assuming higher IDs are newer)  
D. Other (please describe)

**Recommended:** A - Employees care most about when they submitted claims, not when they spent the money. The test data shows E012 submitted EXP-0031 on 2026-12-02 and EXP-0027 on 2026-11-21, so newest-first should give EXP-0031 first.

[Answer]: 

---

### 5. What should happen if the claims CSV file is missing or unreadable?
**Options:**
A. Raise an error that stops the tool  
B. Log the error and return an empty array  
C. Return a specific error message to the caller  
D. Other (please describe)

**Recommended:** A - A missing data file is a system error that should fail loudly, not hide as "no claims". This helps catch deployment problems.

[Answer]: 

---

### 6. Should amounts be returned as numbers or strings?
**Options:**
A. Numbers (e.g., `4200`)  
B. Strings (e.g., `"4200"`)  
C. Formatted strings with currency (e.g., `"₹4200"` or `"4200.00"`)  
D. Other (please describe)

**Recommended:** A - JSON numbers are easier for the model to work with (comparisons, sums) and match how most APIs work. The description will say "amounts in rupees" so the model knows the currency.

[Answer]: 

---

## Assumptions

1. **CSV format is fixed:** The columns in `expense_claims.csv` match what the tests expect (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on). If columns change, the tool will fail.

2. **Employee IDs are case-sensitive:** "E017" is not the same as "e017". This matches the test expectations.

3. **Date format in CSV is YYYY-MM-DD:** The data file uses ISO dates, and the tool will return them as-is without conversion.

4. **The tool runs synchronously:** Reading a CSV is fast enough that we don't need async file I/O.

5. **No claim is too large:** The entire claims list for one employee fits comfortably in one JSON response. For a real company this might need pagination, but the test data has only a few claims per person.

6. **The decided_by field can be empty:** The CSV shows pending claims have no decided_by value, which is fine.

