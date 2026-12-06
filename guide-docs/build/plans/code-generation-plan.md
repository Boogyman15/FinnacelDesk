# Code Generation Plan - Module 3b

## Step 1: Fill `guard.refusal_for()` in `guard.py`
- [x] Import `re` at the top of the file
- [x] Write a regex pattern to match staff IDs: `[Ee]\d+`
- [x] Use `re.findall()` to find all staff IDs in the text
- [x] Loop through found IDs and compare each (case-insensitive) to `asker_id`
- [x] If any foreign ID is found, return `{"title": "Access restricted", "reason": "You can only view your own expense claims."}`
- [x] Otherwise return `None`

## Step 2: Import dependencies in `agent.py`
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `Content, Part` from `google.genai.types`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4`

## Step 3: Define the state TypedDict in `agent.py`
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation`: list (of Content objects)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list (of step dicts)
  - `tool_results`: list (of tool result dicts)
  - `reply`: str

## Step 4: Write `model_step()` function in `agent.py`
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get tools with `await list_tools(session)` (session will be in closure)
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] Append an ai_step to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Update `state["reply"]` with `result["text"]`
- [x] Return state

## Step 5: Write `tool_step()` function in `agent.py`
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message in conversation (the model's reply)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call:
  - [x] Call the tool: `result = await call_tool(session, call.name, dict(call.args), asker_id)`
  - [x] Handle errors: wrap the call in try/except, store Exception as result if it fails
  - [x] Record in `state["tool_results"]`: `{"name": call.name, "data": result}`
  - [x] Record in `state["steps"]` using `tool_step(call.name, result, seconds)`
- [x] Build the tool reply message: `tool_reply([(call, result) for call, result in zip(tool_calls, results)])`
- [x] Append the tool reply to `state["conversation"]`
- [x] Return state

## Step 6: Write the routing function in `agent.py`
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Get the last message from conversation
- [x] Check if it has any function_call parts
- [x] If yes and `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build the StateGraph in `answer()` function in `agent.py`
- [x] Create initial state dict with conversation starting with user message, all counters at 0
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return the final state as a dict (extract the TypedDict fields)

## Step 8: Handle the session and asker_id closure in `answer()`
- [x] The `session` and `asker_id` need to be available inside `model_step` and `tool_step`
- [x] Define both step functions inside `answer()` so they close over `session` and `asker_id`

## Step 9: Run the test suite
- [x] Run `uv run pytest tests/test_module3b.py`
- [x] Check that all 7 tests pass
- [x] If any fail, read the error and fix the code

## Step 10: Run the manual checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI call
- [x] Run `uv run check.py` and verify all lines pass
