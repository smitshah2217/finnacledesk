# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where tools are declared with `@mcp.tool()`. The module prompt says to add the tool here, and the existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Create a Pydantic input model with no fields (enforces zero inputs)
- Add the tool function decorated with `@mcp.tool()`
- Write a detailed docstring for the AI model
- Read the asker from `ctx.request_context.meta` using `getattr()`
- Raise an error if asker is missing
- Read and parse `data/expense_claims.csv`
- Filter claims by the asker's employee ID
- Sort by `expense_date` descending
- Return JSON with all CSV fields
- Log the asker ID and claim count to stderr

## Tests to Run

### 1. Locked test suite
**Command:** `uv run pytest tests/test_module3a.py`

**What it checks:** The seven tests in the locked file verify all functional requirements: tool exists, takes no inputs, filters by asker, sorts correctly, includes all fields, refuses calls without asker, and handles unknown employees.

### 2. Manual tool check for E017
**Command:** `uv run tools_check.py --as E017`

**What it checks:** E017 has one claim (EXP-0033). This confirms the tool returns the right data and doesn't leak other employees' claims.

### 3. Manual tool check for E012
**Command:** `uv run tools_check.py --as E012`

**What it checks:** E012 has two claims (EXP-0031 and EXP-0027). This confirms sorting (newest first) and correct filtering.

### 4. Code quality check
**Command:** `uv run check.py`

**What it checks:** The project's quality checks (likely linting, type checking, or other validation rules).

## What We Will Not Do

- **No changes to given files:** The files `mcp_runtime.py`, `data/expense_claims.csv`, `data/employees.csv`, and `tests/test_module3a.py` stay as they are.

- **No chat page integration:** Part 3b will build the agent that decides when to call this tool. For now, the tool is tested through `tools_check.py` and the test suite only.

- **No new test file:** The locked tests cover all requirements. Additional tests are out of scope unless we discover a gap during implementation.

- **No employee validation:** The tool doesn't check if the asker's employee ID exists in `employees.csv`. An unknown ID simply returns an empty list (FR4).

- **No authentication or authorization beyond asker check:** The desk's existing infrastructure handles who can send messages. This tool only enforces that employees see their own claims.

## Deliverable

One working tool in the MCP server that passes all four success criteria, with no changes to any given files.
