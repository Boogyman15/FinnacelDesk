# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line or start immediately after it?

**Options:**
- A) Include the heading (e.g., "### **FIN-001 Meals**") in the rule's text field
- B) Start after the heading, so the text field contains only the content paragraphs
- C) Store it both ways (once in full_content with heading, once in text without)
- D) Other (please describe)

**Recommended:** B - The text field should contain only the content after the heading. The heading parts (rule_id and title) are already stored separately, and full_content combines them as "FIN-001 Meals\n\n{text}".

**Why:** This matches the test expectation that checks for "2,500" in meals["text"] and ensures "FIN-003" is not in meals["text"] (meaning the text stops before the next heading).

**[Answer]:**

---

## Question 2: Whitespace handling in rule text
How should leading/trailing whitespace and blank lines be handled in each rule's text?

**Options:**
- A) Keep all whitespace exactly as it appears between headings
- B) Strip leading and trailing whitespace only
- C) Normalize multiple blank lines to single blank lines
- D) Other (please describe)

**Recommended:** B - Strip leading and trailing whitespace only, but preserve internal formatting (line breaks, indentation).

**Why:** Cleaner for embedding and display, while preserving the structure of lists and paragraphs within each rule.

**[Answer]:**

---

## Question 3: Empty search results
If the Chroma search returns fewer than TOP_K results (or the collection is empty), what should search() return?

**Options:**
- A) Return whatever Chroma gives us, even if it's fewer than TOP_K
- B) Raise an exception if we get fewer than TOP_K results
- C) Pad with empty passages to always return exactly TOP_K
- D) Other (please describe)

**Recommended:** A - Return whatever results we have, even if fewer than TOP_K.

**Why:** The test checks `len(passages) <= handbook_search.TOP_K`, meaning "at most" TOP_K. Some questions might genuinely have fewer relevant results.

**[Answer]:**

---

## Question 4: Score clamping for negative distances
Chroma can sometimes return small negative distances due to floating-point arithmetic. How should we handle scores?

**Options:**
- A) Use max(0, 1 - distance) to clamp negative scores to 0
- B) Treat any negative score as 0.0 without calculation
- C) Let scores go slightly negative (e.g., -0.001) if that's what the math produces
- D) Other (please describe)

**Recommended:** A - Use max(0, min(1, 1 - distance)) to keep scores strictly between 0 and 1.

**Why:** The requirement says "score from 0 to 1" and the test asserts `all(0.0 <= s <= 1.0 for s in scores)`. Floating-point errors should not break this guarantee.

**[Answer]:**

---

## Question 5: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, should we match case-sensitively?

**Options:**
- A) Case-sensitive only (FIN-001 matches, fin-001 does not)
- B) Case-insensitive (FIN-001, fin-001, Fin-001 all match)
- C) Normalize to uppercase before matching
- D) Other (please describe)

**Recommended:** A - Case-sensitive matching using the given RULE_ID pattern `\b[A-Z]+-\d{3}\b`.

**Why:** The pattern already requires uppercase letters. The handbook uses uppercase (FIN-001, AUTO-001), and Gemini should echo these correctly. Case-insensitive matching could accidentally match non-rule-IDs.

**[Answer]:**

---

## Question 6: Order preservation in found_rule_ids()
If the reply mentions the same rule ID multiple times, should it appear once or multiple times in the returned list?

**Options:**
- A) Return each unique rule ID once, in order of first mention
- B) Return every occurrence, allowing duplicates
- C) Return each unique rule ID once, in the order they appear in passages (not reply)
- D) Other (please describe)

**Recommended:** A - Return each unique rule ID once, in the order the reply first mentions it.

**Why:** The docstring says "in the order the reply first names them" (emphasis on "first"). The test expects `["FIN-001"]` not `["FIN-001", "FIN-001"]` even though the reply mentions it twice.

**[Answer]:**

---

## Assumptions

Based on the code, tests, and module prompt, I'm making these assumptions:

1. **The handbook format is stable**: All rules follow the pattern `### **RULE-ID Title**` with no variations or malformed headings.

2. **The RULE_ID_PATTERN is authoritative**: The given pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` correctly matches all rule headings in the cleaned handbook.

3. **Chroma collection metadata is reliable**: The metadata stored with each passage (rule_id, title, text, source) exactly matches what split_into_rules() produced.

4. **Score ordering is descending**: "Best first" means highest score first (closest match = highest score = smallest distance).

5. **The cleaned handbook is passed to split_into_rules()**: The function receives text after `clean_markdown()` has run, so escaped dots and bold markers in headings are already fixed.

6. **found_rule_ids() receives valid passages**: The passages parameter always contains the same structure as search() returns (with rule_id, title, text, source, score fields).

