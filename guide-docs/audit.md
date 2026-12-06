# Module 3a Audit Trail

## Start, 2026-12-06T10:51:40Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code: MCP server pattern in server.py, the test file, and data files.
**Decision:** Starting Module 3a workflow. Moving to Requirements stage to ask clarifying questions.

## Requirements, 2026-12-06T11:03:47Z
**Student said:** "approved"
**Done:** Wrote requirement-verification-questions.md with 6 questions and assumptions. Student approved recommended answers (empty array for no claims, all statuses, "Missing asker information" error, sort by submitted_on, fail on missing CSV, amounts as numbers). Wrote requirements.md.
**Decision:** Waiting for requirements approval.

## Requirements Approval, 2026-12-06T11:08:02Z
**Student said:** "approved"
**Done:** Requirements approved. All checklist items pass.
**Decision:** Moving to Execution plan stage.

## Execution Plan, 2026-12-06T11:10:54Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md. Only finnacle_mcp_server/server.py changes. No new test files. All given files remain unchanged.
**Decision:** Moving to Code generation plan stage (Build phase).

## Code Generation Plan, 2026-12-06T11:12:17Z
**Student said:** "approve"
**Done:** Wrote code-generation-plan.md with 9 implementation steps and verification checklist. All checklist items for this stage pass.
**Decision:** Moving to Code and test run stage. Will implement the tool and run all tests.

## Code and Test Run, 2026-12-06T11:14:06Z
**Student said:** (working, no message yet)
**Done:** Implemented get_my_expense_claims tool in finnacle_mcp_server/server.py. All 9 steps completed. Ran all tests.
**Decision:** Waiting for student to verify and approve.

## Code and Test Run Approval, 2026-12-06T11:15:07Z
**Student said:** "do it"
**Done:** All checklist items pass. Student approved.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-06T11:15:15Z
**Done:** Module 3a complete. Added `get_my_expense_claims` tool to finnacle_mcp_server/server.py. The tool returns an employee's own expense claims as JSON, sorted newest first. Security enforced: the tool reads who is asking from the system's request meta, never from the AI model's arguments. All tests pass: pytest (7/7), tools_check for E017 and E012, and check.py (8/8).
**Decision:** Ready to commit. Waiting for student's commit message.

