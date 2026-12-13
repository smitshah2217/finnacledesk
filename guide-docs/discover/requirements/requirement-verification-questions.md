# Requirement Verification Questions: Module 3a

## Question 1: Empty result handling
When an employee has no expense claims (or an unknown employee ID is used), what should the tool return?

A. An empty JSON list `[]`  
B. A JSON object with a message field explaining why there are no claims  
C. Raise an error saying no claims were found  
D. Other (please describe)

**Recommended:** A — An empty list is the standard pattern, simplest for the AI model to handle, and matches the test expectation.

[Answer]: An empty JSON list `[]`

## Question 2: Field inclusion
The CSV has a `decided_by` field that is empty for pending claims. Should this field be included in the tool's output?

A. Include it in all claims, with an empty string or null for pending claims  
B. Include it only when it has a value (omit the field for pending claims)  
C. Never include it (the AI model doesn't need to know who decided)  
D. Other (please describe)

**Recommended:** A — Consistent structure is easier for the model to work with. The field tells the employee who approved their claim, which may be useful context.

[Answer]: Include it in all claims, with an empty string or null for pending claims

## Question 3: Amount format
The CSV has amounts as plain integers (650, 900, etc.). How should they appear in the JSON?

A. As numbers: `"amount": 650`  
B. As strings with a rupee symbol: `"amount": "₹650"`  
C. As strings without a symbol: `"amount": "650"`  
D. Other (please describe)

**Recommended:** A — Numbers are easier for the AI model to reason about (comparing, summing). The description will say they are in rupees.

[Answer]: As numbers: `"amount": 650`

## Question 4: Security logging
When the tool is called, should we log the asker's ID and how many claims were returned?

A. Yes, log both to standard error for audit purposes  
B. Log only that the tool was called, not the count or results  
C. No logging at all from this tool  
D. Other (please describe)

**Recommended:** A — Following the `search_handbook` pattern, which logs the asker. Claim count is useful for debugging without exposing sensitive data.

[Answer]:Yes, log both to standard error for audit purposes

---

## Assumptions

Based on the module prompt and existing code, I am assuming:

1. **CSV structure is stable:** The fields in `expense_claims.csv` match what the tests expect and won't change during this module.

2. **Date sorting:** "Newest first" means sorting by `expense_date` descending. If two claims have the same expense date, their relative order doesn't matter (or we use `submitted_on` as a tiebreaker if needed).

3. **No data validation beyond asker check:** The tool doesn't need to validate that the employee_id exists in `employees.csv`, since an unknown ID just returns no claims.

4. **CSV location is fixed:** The tool will read from `data/expense_claims.csv` relative to the project root, matching the test setup.

5. **Error format:** When there's no asker in the meta, the error message just needs the word "asker" in it (per test), something like "No asker_id in request meta".

Please fill in [Answer]: for each question with your choice (A, B, C, D, or describe another option).
