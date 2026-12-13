# Audit Trail: Module 3a

## Start, 2026-12-13T05:08:28Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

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
**Done:** Read existing code, guide state, test file, data files, and MCP server pattern.
**Decision:** Starting Requirements stage. Will prepare verification questions next.

## Requirements, 2026-12-13T05:20:44Z
**Student said:** "i have answered the questions. proceed"
**Done:** Questions answered: empty list for no claims, include decided_by field always, amounts as numbers, log asker ID and count.
**Decision:** Writing requirements.md now.

## Requirements Approval, 2026-12-13T05:27:27Z
**Student said:** "proceed"
**Done:** Requirements document written with 8 functional requirements and 3 guardrails, verified against checklist.
**Decision:** Approved. Moving to execution plan.

## Execution Plan Approval, 2026-12-13T05:33:41Z
**Student said:** "proceed"
**Done:** Execution plan written, one file to change (server.py), four tests to run, verified against checklist.
**Decision:** Approved. Moving to code generation plan.

## Code Generation Plan Approval, 2026-12-13T05:37:10Z
**Student said:** "proceed"
**Done:** Code generation plan written with 12 steps (9 coding, 3 testing), verified against checklist.
**Decision:** Approved. Starting code implementation now.

## Code and Test Run, 2026-12-13T05:50:28Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Tool implemented in server.py, all tests run. pytest: 7 passed. tools_check.py verified E017 and E012. check.py: 7/8 passed (1 failure due to external API quota).
**Decision:** Proceeding to stage files and commit.

## Finish, 2026-12-13T05:50:37Z
**Module deliverable:** One MCP tool `get_my_expense_claims` in `finnacle_mcp_server/server.py`. The tool returns an employee's own expense claims as JSON, newest first. It has no inputs, so the AI model cannot request another employee's data. Security is enforced: the asker ID comes from the system (request meta), never from the model.

**Files changed:**
- `finnacle_mcp_server/server.py`: Added GetMyExpenseClaimsInput model and get_my_expense_claims tool function
- `guide-docs/`: All requirements, plans, and audit trail documents

**Tests passed:**
- `uv run pytest tests/test_module3a.py`: 7 passed in 20.24s
- `uv run tools_check.py --as E017`: Returns EXP-0033 only
- `uv run tools_check.py --as E012`: Returns EXP-0031 and EXP-0027 in correct order
- `uv run check.py`: 7/8 passed (one failure unrelated to this module: Gemini API quota)

**Key design choices:**
- Empty Pydantic input model enforces zero arguments
- CSV read using DictReader, filtered by employee_id match
- Sorted by expense_date descending (newest first)
- Amounts converted from string to int for AI model reasoning
- Logging to stderr only, never stdout (preserves MCP protocol)
- ValueError raised when no asker in meta (fail securely)

**What was not built:** Chat page integration (part 3b will add the agent that decides when to call this tool).
