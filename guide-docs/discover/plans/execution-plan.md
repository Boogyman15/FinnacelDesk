# Execution Plan - Module 3b

## Files to change

### 1. `guard.py`
**What changes:** Fill in `refusal_for(text, asker_id)`.

**What it will do:**
- Use a regex to find all staff IDs in the text: the pattern `[Ee]\d+` matches E012, e012, E001, etc.
- Compare each found ID (case-insensitive) to the asker's ID.
- If any found ID is not the asker's, return `{"title": "Access restricted", "reason": "You can only view your own expense claims."}`.
- Otherwise return `None`.

**Why this works:** A simple regex check runs before any AI call. The logic is: if there's a foreign ID, refuse; otherwise let it through.

### 2. `agent.py`
**What changes:** Fill in `answer(session, text, asker_id)`.

**What it will do:**
- Define a TypedDict for state with fields: `conversation` (list of Content), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `steps` (list), `tool_results` (list), `reply` (str).
- Build a `StateGraph` with two nodes: `model_step` and `tool_step`.
- **model_step**: calls `list_tools()` once to get the MCP tools, then calls `call_model(state["conversation"], tools)`. Updates `ai_calls`, tokens, and steps. Appends Gemini's reply to the conversation. Saves the model's text to `reply`.
- **tool_step**: for each tool call in the last model reply, calls `call_tool(session, name, args, asker_id)`. Records the result in `tool_results` and `steps`. Appends a `tool_reply()` message to the conversation.
- **Routing edge** after model_step: if the model asked for tools AND `ai_calls < MAX_AI_CALLS`, route to `tool_step`. Otherwise route to `END`.
- **Edge** after tool_step: always route back to `model_step`.
- Compile the graph with the initial state (conversation starts with the user's message), invoke it, and return the final state as a dict.

**Why this works:** LangGraph runs the loop. The routing edge enforces the 4-call limit in code. State changes happen only in the nodes, so the reply and steps are preserved.

## Tests to run

1. `uv run pytest tests/test_module3b.py` - all 7 tests, including the route test.
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033.
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI call.
5. `uv run check.py` - should pass every line.

## What I will not do

- I will not change `handler.py`, `model_tools.py`, `mcp_runtime.py`, or `tests/test_module3b.py`. Those files are given and locked.
- I will not add conversation memory, a YAML allow-list, or questions back to the user. Those are in the full build only.
- I will not add extra tests (unless one is needed for debugging). The locked tests cover the requirements.

## Work breakdown

This is one unit of work:
- Fill `guard.refusal_for()` (about 10 lines).
- Fill `agent.answer()` (about 60-70 lines: TypedDict, two steps, routing logic, graph setup).
- Run all tests and fix any issues.
