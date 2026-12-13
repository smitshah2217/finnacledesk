# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a secure tool to the MCP server that lets employees retrieve their own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool declaration
The tool `get_my_expense_claims` is added to `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the pattern of `search_handbook`.

**Test:** `test_the_tool_exists()` confirms the tool appears in the MCP server's tool list.

### FR2: Zero inputs
The tool accepts no arguments. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID in the tool call.

**Test:** `test_the_tool_takes_no_inputs()` checks that the tool's input schema has no properties.

### FR3: Secure asker identification
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr()`, never from the tool's arguments. If the meta has no `asker_id`, the tool raises an error containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta and verifies it fails with an appropriate error message.

### FR4: Filter by asker
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker. Unknown employee IDs return an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims()` verifies that E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims()` checks that E999 gets an empty list.

### FR5: Sort newest first
Claims are sorted by `expense_date` in descending order (newest date first).

**Test:** `test_claims_come_newest_first()` verifies that E012's two claims appear as EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR6: Complete field set
Each claim in the JSON output includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are formatted as YYYY-MM-DD. Amounts are numbers in rupees. The `decided_by` field is included even when empty.

**Test:** `test_each_claim_has_the_described_fields()` checks that E017's claim has all eight fields and that `expense_date` is formatted correctly.

### FR7: AI model description
The tool's docstring describes what the tool returns, the format of each field (dates as YYYY-MM-DD, amounts as numbers in rupees), and states explicitly that it takes no input.

**Test:** Manual review of the docstring during code review. The AI model will read this description when deciding whether to call the tool.

### FR8: Audit logging
When called, the tool logs the asker's ID and the number of claims returned to standard error (not standard output, which would break the MCP protocol).

**Test:** Manual verification during tool execution. Standard error output can be checked in the MCP server logs.

## Guardrails

**G1: No cross-employee data access**
The tool's design prevents the AI model from requesting another employee's claims. The model writes the tool's arguments, but this tool has no arguments. The asker ID comes from the system (the desk's `mcp_runtime.py`), never from the model. Even if the model is compromised or misbehaves, it cannot access other employees' data through this tool.

**Enforcement:** The Pydantic input model has no fields (FR2), and the asker is read from meta only (FR3).

**G2: No secrets in standard output**
The tool never writes to standard output (which the MCP protocol uses for structured messages). All logging goes to standard error. This prevents accidental exposure of data in the MCP message stream.

**Enforcement:** Use `logger.info()` or `logger.error()` (which write to stderr), never `print()`.

**G3: Fail securely on missing asker**
If the tool is called without an asker ID in the meta (a configuration or integration error), it refuses to run rather than returning all claims or guessing.

**Enforcement:** FR3 requires an error when `asker_id` is missing.

## Out of Scope

- No changes to the desk's chat page or handler (part 3b will integrate the tool with the agent)
- No changes to `mcp_runtime.py`, `employees.csv`, or `expense_claims.csv`
- No new test file (the locked tests in `test_module3a.py` are sufficient)
- No validation that the asker exists in `employees.csv` (unknown IDs simply return no claims)
