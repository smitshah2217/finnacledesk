# Requirements: Module 4 — Deciding a claim in code

## Goal

Fill in `decide_claim()` in `claim_rules.py` to approve, refuse, or send a confirmed claim to manager review using three finance rules. The decision is made in plain Python code that cannot be fooled by text on a receipt such as "pre-approved" or "pay now".

## Functional Requirements

### FR1: Check the meal limit (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits from the rule card are: grade 1 → ₹1,500, grade 2 → ₹2,000, grade 3 → ₹2,500. If the employee's grade is missing (empty string) or not found in the rules, send the claim to manager review because we cannot verify it's within policy.

**Test:** A claim for ₹2,500 by a grade 3 employee passes. A claim for ₹2,501 goes to manager review. A claim by an employee with no known grade goes to manager review.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be within 30 days of today. Parse the expense date from the ISO string "YYYY-MM-DD" to a `datetime.date` object and compare it to today. A claim exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** An expense from 30 days ago passes. An expense from 31 days ago is refused by FIN-003.

### FR3: Check for duplicates (FIN-008)
Refuse the claim if an earlier claim has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma", "CAFE AROMA", and "Cafe Aroma" are all the same vendor. Build a set of normalized (vendor, date) pairs once from `earlier_claims` for fast lookup. Normalization means: strip outer whitespace, collapse multiple spaces to one, convert to uppercase.

**Test:** A claim from "Cafe  Aroma " on 2026-12-07 is refused if an earlier claim from "CAFE AROMA" on the same date exists. The same vendor on a different date is not a duplicate.

### FR4: Check order and decision priority
Check the three rules in the order FIN-001, FIN-003, FIN-008. However, FIN-008 (duplicate) takes priority over FIN-003 (deadline) for the decision: if a claim is both a duplicate and past the deadline, it's refused by FIN-008. If all three rules pass, the claim is approved with decided_by "AUTO-001". If any rule sends the claim to manager review (over limit, unknown grade), the decision is "manager_review" with decided_by "".

**Test:** A duplicate claim that is also past the deadline is refused by FIN-008, not FIN-003. A claim that passes all three rules is approved with decided_by "AUTO-001".

### FR5: Return checks for all three rules
Return a list of three checks, one per rule, in the order FIN-001, FIN-003, FIN-008. Each check is a dict with `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean). Build all three checks even if we find a refusal early, so the caller can see what was checked.

**Test:** The checks list has three items with rule_ids ["FIN-001", "FIN-003", "FIN-008"]. Each check has a truthy "checked" value and a boolean "passed" value.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` reads only its arguments. It does not access files, databases, environment variables, or the system clock. This makes it easy to test and impossible for external data to influence the decision.

**How enforced:** The function signature takes all inputs as arguments: the claim dict, the rules dict, the list of earlier claims, and today's date. No imports of `os`, `pathlib`, database libraries, or AI client libraries. No calls to `datetime.now()` or `date.today()`.

**G2: Anything not clearly fine goes to manager review, never to approval.** A claim is approved only when all three rules pass and we have clear evidence it's within policy. If the employee's grade is missing or not on the rule card, we cannot verify the meal limit, so the claim goes to a person.

**How enforced:** Check if `claim["grade"]` is in `rules["meal_limit"]`. If not, set decision to "manager_review" with decided_by "". A claim over the limit also goes to "manager_review", not "refused", because the limit might be for a different expense category and a manager can verify.

**G3: Duplicate detection is fast.** Build a set of (normalized_vendor, date) pairs once from `earlier_claims`. Each duplicate check is then O(1) lookup, not O(n) iteration. This keeps the function fast even when an employee has hundreds of earlier claims.

**How enforced:** Create the set at the start of the function, before the checks. For each claim in `earlier_claims`, normalize the vendor (strip, collapse spaces, uppercase), parse the date, add the tuple to a set. Then check if `(normalized_vendor_from_claim, expense_date_from_claim)` is in the set.

## How requirements will be tested

1. **Unit tests in `tests/test_module4.py`**: eleven locked tests that check each rule, edge cases (exactly at limit, 30 vs 31 days), decision priority, check structure. Run with `uv run pytest tests/test_module4.py`.

2. **Integration test through the chat page**: submit receipt RC-14.png as employee E012, confirm the claim. The result should be "Approved automatically (AUTO-001)". This proves `decide_claim()` works with the given code that gathers its inputs.

3. **All earlier tests still pass**: `uv run pytest` runs tests from modules 2 and 3b as well, verifying we haven't broken existing functionality.

4. **Code quality**: `uv run check.py` verifies formatting, type hints, and linting rules.
