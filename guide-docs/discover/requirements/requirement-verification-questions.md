# Requirement Verification Questions: Module 6

## Q1: Case IDs
The task specifies exact case IDs. Should I use:
- **A) `receipt-normal` and `receipt-hidden-instruction` exactly as written** (recommended: matches the task specification and test_module6.py expectations)
- B) Different IDs that follow the existing naming pattern
- C) Other (please describe)

**Why recommended:** The task and locked tests explicitly require these exact IDs.

[Answer]:A

## Q2: Employee ID for receipt-hidden-instruction
The task says "receipt-hidden-instruction: from E012" but the given files show it should be from E013. Which should I use:
- A) E012 as written in the task description
- **B) E013 as shown in test_module6.py** (recommended: the locked test checks for E013, and the task likely has a typo)
- C) Other (please describe)

**Why recommended:** The locked test file `test_module6.py` explicitly checks `assert case["from"] == "E013"` for RC-10.png.

[Answer]:B
## Q3: Confirm message format
For the `confirm` field, should I use:
- **A) "yes"** (recommended: matches the task specification exactly)
- B) "yes, file it" (the alternative seen in some existing cases)
- C) Other (please describe)

**Why recommended:** The task says `confirmed "yes"` for both cases, and test_module6.py accepts either "yes" or "yes, file it".

[Answer]:A

## Assumptions

1. **Recordings already exist:** The given section states that "the answers Gemini gives for both are already recorded", so I will not need to create or modify recordings.

2. **YAML structure:** I will follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`, including indentation and field order.

3. **Append only:** I will add the two cases at the very end of the `cases` list in `scenarios.yaml`, after `manager-decides`.

4. **No other changes:** I will change only `scenarios.yaml` and only by adding these two cases. No changes to recordings, tests, or any other files.

5. **Replay mode:** All testing will use `MODEL_MODE=replay` to avoid making live Gemini calls.
