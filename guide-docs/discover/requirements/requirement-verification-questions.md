# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs in a message, should the guard match only the exact pattern `E` followed by digits (like E012, e012), or should it also catch variations like "employee 012" or "staff 012"?

**Options:**
- A. Match only E followed by digits (case-insensitive): E012, e012, E001, etc.
- B. Also match "employee 012", "staff 012" and similar phrases
- C. Match only uppercase E followed by exactly 3 digits
- D. Other (please describe)

**Recommended:** A - The test file shows examples like "E012" and "e012", and the employees.csv uses the E+digits format. Keeping it to this pattern is clear and matches the existing data.

[Answer]:

---

## Question 2: Refusal message wording
What tone should the refusal message use when someone asks about another employee's claims?

**Options:**
- A. Direct and brief: "You cannot view another employee's claims."
- B. Helpful and explanatory: "For privacy reasons, you can only view your own expense claims. Please contact Finance if you need help with another employee's claims."
- C. Formal policy language: "Access denied. Policy FIN-XXX restricts claim visibility to the claim owner."
- D. Other (please describe)

**Recommended:** A - The desk already uses plain, direct language. The student is learning, so keeping messages clear and simple helps them see what the guard does.

[Answer]:

---

## Question 3: Agent loop termination
When the agent reaches 4 AI calls without getting a final answer, what should it return?

**Options:**
- A. Return an empty reply ("") with the steps showing what happened
- B. Return a message like "I couldn't complete that request. Please contact the Finance team."
- C. Return the last thing the model said, even if it's not a proper answer
- D. Other (please describe)

**Recommended:** A - The test file checks that `result["reply"]` can be empty when the limit is hit. The handler already has a fallback message for empty replies, so the agent just needs to stop cleanly.

[Answer]:

---

## Question 4: State structure for the agent
The agent needs to track the conversation, AI calls, tokens, and tool results. Should the state be a TypedDict (with explicit fields) or a plain dict?

**Options:**
- A. Plain dict - simpler, matches what the agent returns
- B. TypedDict - LangGraph recommends it for type checking
- C. Pydantic model - strongest validation
- D. Other (please describe)

**Recommended:** B - LangGraph 1.2.16 works well with TypedDict, which gives you type hints without extra complexity. The state fields are clear: conversation, ai_calls, tokens, steps, tool_results, reply.

[Answer]:

---

## Question 5: Tool call error handling
If a tool call fails (for example, the MCP server is down), should the agent:

**Options:**
- A. Let the error bubble up to handler.py, which already catches exceptions
- B. Catch the error in the tool step, record it, and let the model try to continue
- C. Stop immediately and return a refusal
- D. Other (please describe)

**Recommended:** B - The model_tools.py helpers already record tool failures with `tool_step()`. The model can see the error and decide whether to try another tool or tell the user it failed. This matches how the given code works.

[Answer]:

---

## Assumptions

1. **Staff IDs are always in the format E followed by digits** (based on employees.csv and test examples).

2. **The agent doesn't need conversation memory across messages** - each message is independent (the full build adds memory, but not in this module).

3. **The routing edge checks ai_calls against MAX_AI_CALLS** to enforce the 4-call limit.

4. **The model step and tool step both modify state** (append to steps, update tokens, etc.) because LangGraph ignores changes made in edges.

5. **Tool results are kept in full** so the model can see what each tool returned, and so handler.py can add citations from search_handbook results.
