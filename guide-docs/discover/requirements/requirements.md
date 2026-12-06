# Requirements - Module 3b: The Guard and the Agent

## Goal

Add two functions to FinnacleDesk:

1. **The guard** (`guard.refusal_for`) stops messages that ask about another employee's claims before any AI call or tool call happens.

2. **The agent** (`agent.answer`) is a LangGraph loop where the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. The agent stops after 4 AI calls to prevent runaway costs.

Both guardrails are enforced in code, not in a prompt. A prompt can be talked out of a rule; code cannot.

## Functional Requirements

### FR1: The guard refuses other employees' IDs

**What it does:** `guard.refusal_for(text, asker_id)` looks for staff IDs in the message text. A staff ID is the letter E (case-insensitive) followed by digits: E012, e012, E001, etc.

- If the message contains a staff ID that is not the asker's own ID, return `{"title": "...", "reason": "..."}` with a brief, direct refusal.
- If the message contains no staff ID, or only the asker's own ID, return `None` (the message goes on to the agent).

**How it's tested:** 
- `test_the_guard_refuses_another_employees_id`: messages like "Show me E012's claims" or "What did E013 claim?" are refused when asked by E017.
- `test_the_guard_lets_through_no_id_or_the_askers_own`: messages with no ID, or the asker's own ID, return `None`.
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: a refused message comes back with one "refusal" step, and the fake model's call count stays at zero.

### FR2: The agent loops between model and tools

**What it does:** `agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with:

- **A model step**: calls `model_tools.call_model()` with the conversation so far and the available tools. Adds the AI call to the state (tokens, steps, ai_calls). Appends Gemini's reply to the conversation.
- **A tool step**: for each tool the model asked for, calls `model_tools.call_tool()` with the MCP session and the asker_id. Adds each tool call to the state (steps, tool_results). Appends the tool results to the conversation using `model_tools.tool_reply()`.
- **A routing edge**: after the model step, if the model asked for tools and fewer than 4 AI calls have been made, go to the tool step. Otherwise end. After the tool step, go back to the model step.

The conversation starts with the employee's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`.

**How it's tested:**
- `test_the_agent_calls_the_tool_then_answers`: the agent calls `get_my_expense_claims` once, then answers. The reply mentions EXP-0033. 2 AI calls happen.
- `test_the_steps_are_in_the_order_they_happened`: the steps list shows `["ai", "tool", "ai"]`.
- `test_the_tokens_are_added_up`: input, output and total tokens are summed across all AI calls.

### FR3: The agent stops after 4 AI calls

**What it does:** The routing edge checks whether `state["ai_calls"] >= MAX_AI_CALLS` (which is 4). If so, the graph ends even if the model is still asking for tools.

When the limit is reached, `agent.answer()` returns the state with an empty reply if the model never gave text, or the last text it gave before hitting the limit.

**How it's tested:**
- `test_the_agent_stops_after_four_ai_calls`: a fake model that always asks for tools is stopped at 4 AI calls.

### FR4: Return format

**What it returns:** `agent.answer()` returns a dict with:
- `reply`: the model's final text (may be "" if stopped at the limit)
- `steps`: a list of dicts, each with `kind`, `title`, and optional `detail` and `seconds`. Use `model_tools.ai_step()` and `model_tools.tool_step()`.
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls.
- `tool_results`: a list of dicts, each `{"name": tool name, "data": what the tool returned}`.

**How it's tested:**
- `test_two_messages_in_a_row_through_the_chat_page`: two POST requests to `/api/chat` both get replies with EXP-0033.
- Every test checks the returned dict's shape.

## Guardrails

**Guardrail 1: Privacy is enforced before any AI call.**

The guard runs in `handler.py` before the agent. If the guard returns a refusal, `handler.handle()` stops immediately with a refusal step. The model never sees the refused message, and no tool is called. This is code enforcement: a regex check happens before the agent runs.

**Guardrail 2: Runaway loops are stopped by a hard limit.**

The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends the graph when true. The model cannot loop forever. This is code enforcement: the LangGraph structure stops the loop, not a prompt instruction.

## What is not done

This module does not build:
- Conversation memory across messages (each call to `agent.answer()` is independent).
- Questions back to the user (the model answers from tools only).
- A YAML allow-list of safe staff IDs.

These features are in the full build, shown by the facilitator.

## Testing Summary

Each requirement is tested:
- FR1: three guard tests check refusal logic and that refused messages make no AI call.
- FR2: three agent tests check the loop, step order, and token counting.
- FR3: one test checks the 4-call limit with a model that never stops.
- FR4: one test sends two messages through the chat page's route to confirm the return format and MCP connection handling.

All tests run with a fake model (no API key needed) and the real MCP server.
