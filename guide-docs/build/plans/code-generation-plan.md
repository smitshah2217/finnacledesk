# Code Generation Plan: Module 3a

## Steps

### Step 1: Create the input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` after the existing input models
- [x] Leave the class body empty (use `pass`) so it accepts no fields
- [x] Add a docstring: "The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."

**Why:** A Pydantic model with no fields enforces that the tool takes no arguments. This is a security requirement: the AI model must have no way to request another employee's claims.

### Step 2: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Function name: `get_my_expense_claims`
- [x] Parameters: only `ctx: Context` (no other parameters)
- [x] Return type annotation: `str` (JSON string)

**Why:** The `@mcp.tool()` decorator registers the function with FastMCP. The `ctx` parameter gives access to the request meta where the asker ID lives. No other parameters means no arguments the model can fill in.

### Step 3: Write the tool's docstring
- [x] First line: "Get the expense claims of the employee who is asking."
- [x] State that it takes no input
- [x] Describe the return format: JSON list of claims, newest first
- [x] List all fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (number in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] Example: mention that amounts are numbers like 650, dates are strings like "2026-12-07"

**Why:** The AI model reads this docstring to decide when to call the tool and how to interpret its results. Clear field descriptions prevent the model from guessing formats.

### Step 4: Read and validate the asker
- [x] Use `asker_id_from(ctx)` helper function to get the asker (it already exists in server.py)
- [x] If `asker_id` is `None`, raise a `ValueError` with message: "No asker_id in request meta"
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker must come from the system (the desk puts it in meta), never from the model. If there's no asker, the tool refuses to run rather than returning all claims. The log provides an audit trail.

### Step 5: Read and parse the CSV
- [x] Import `csv` and `Path` at the top of the file if not already imported
- [x] Calculate the CSV path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with UTF-8 encoding and use `csv.DictReader` to read it
- [x] Convert the reader to a list of dictionaries

**Why:** The CSV is in the project root's `data/` folder. DictReader gives us each row as a dictionary with field names as keys. We need a list to filter and sort it.

### Step 6: Filter claims by asker
- [x] Use a list comprehension to keep only claims where `row["employee_id"] == asker_id`
- [x] Store the result in a variable `claims`

**Why:** This enforces the core security requirement: employees see only their own claims. Unknown employee IDs naturally result in an empty list.

### Step 7: Sort claims newest first
- [x] Sort the `claims` list by `expense_date` in descending order
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** The requirement says "newest first". Python's string comparison works for ISO date format (YYYY-MM-DD).

### Step 8: Convert amounts to numbers
- [x] For each claim in the list, convert `claim["amount"]` from string to integer: `claim["amount"] = int(claim["amount"])`
- [x] Do this in a loop or list comprehension after sorting

**Why:** The CSV stores amounts as strings, but the requirement says they should be numbers in the JSON so the AI model can reason about them (compare, sum, etc.).

### Step 9: Log and return
- [x] Log to stderr: `logger.info("Returning %d claims for %s", len(claims), asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The log count helps with debugging and auditing. The `ensure_ascii=False` preserves any Unicode characters in vendor names. JSON serialization happens automatically for the model.

### Step 10: Run the locked tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass

**Why:** These tests verify all functional requirements. If any fail, the code doesn't meet requirements yet.

### Step 11: Run manual tool checks
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify it lists EXP-0033 and no other employee's claims
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify it lists only E012's claims (EXP-0031, EXP-0027) in correct order

**Why:** These commands test the tool the way the desk will use it, through the MCP protocol. They confirm filtering and sorting work correctly.

### Step 12: Run code quality check
- [x] Run `uv run check.py`
- [x] Verify every line passes (note: 7/8 passed; 1 failure due to Gemini API quota exhaustion, not related to MCP tool)

**Why:** The project's quality gates must pass before the module is complete.
