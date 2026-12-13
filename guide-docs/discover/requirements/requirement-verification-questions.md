# Requirements Verification Questions: Module 4

## Question 1: Check ordering for duplicate vs late claims

When a claim is both a duplicate (same vendor and date as an earlier claim) AND past the 30-day deadline, which rule should decide it?

A. FIN-008 (duplicate) wins and the decision is "refused" with decided_by "FIN-008"  
B. FIN-003 (deadline) wins and the decision is "refused" with decided_by "FIN-003"  
C. Both rules fail so it goes to "manager_review"  
**D. Check FIN-008 first, so the duplicate is caught before we check the deadline (recommended)**

**Why D:** The test `test_a_duplicate_wins_over_the_deadline` expects decided_by "FIN-008". Checking in document order (FIN-001, FIN-003, FIN-008) means we stop at the first refusal.

[Answer]: D. Check FIN-008 first, so the duplicate is caught before we check the deadline 

---

## Question 2: Vendor normalization for duplicate detection

To compare vendors ignoring capitals and extra spaces, should we:

**A. Normalize once when building the set: strip, collapse spaces, uppercase (recommended)**  
B. Normalize both the vendor in the new claim and each vendor in earlier_claims  
C. Normalize only when checking, keeping the original vendor in the set  
D. Use a case-insensitive comparison without changing spacing

**Why A:** Building a set of normalized (vendor, date) pairs means we do the normalization work once per earlier claim, then each lookup is O(1). The check message can show the original vendor from the claim.

[Answer]: Normalize once when building the set: strip, collapse spaces, uppercase (recommended)

---

## Question 3: Date comparison for the deadline rule

A claim is at most 30 days old if:

A. `(today - expense_date).days <= 30` (day 30 passes, day 31 fails)  
**B. Same as A, and we parse expense_date from "YYYY-MM-DD" text to a datetime.date object (recommended)**  
C. Compare the text strings directly after validation  
D. Convert both dates to timestamps and compare the difference

**Why B:** The docstring says "30 days passes, 31 fails" and to compare dates as dates, not text. The claim's expense_date arrives as a string "YYYY-MM-DD" so we parse it with `datetime.date.fromisoformat()`.

[Answer]: Same as A, and we parse expense_date from "YYYY-MM-DD" text to a datetime.date object (recommended)

---

## Question 4: Meal limit check when grade is missing or unknown

If the employee's grade is an empty string "" or not found in rules["meal_limit"], should we:

A. Approve the claim (benefit of the doubt)  
**B. Send to "manager_review" with decided_by "" (recommended)**  
C. Refuse the claim with decided_by "FIN-001"  
D. Use a default limit such as the lowest grade's limit

**Why B:** The docstring says "anything not clearly fine goes to manager_review". The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: Send to "manager_review" with decided_by ""

---

## Question 5: Checks structure

Each check in the returned list should have:

**A. rule_id, name, checked (a string describing what was compared), passed (boolean) (recommended)**  
B. rule_id, name, reason (why it passed or failed), passed  
C. rule_id, description, value_checked, expected_value, passed  
D. rule_id, passed, details

**Why A:** The test `test_each_check_says_what_was_compared` expects `check["checked"]` to be a truthy value and `check["passed"]` to be a boolean. The given code in `claim_decision.py` shows checks with "checked" strings like "category read from the receipt: meal".

[Answer]: A. rule_id, name, checked (a string describing what was compared), passed (boolean)

---

## Question 6: Decision priority

If all three rules pass (within limit, within deadline, not a duplicate), the decision should be:

A. "approved" with decided_by "FIN-001" (the first rule)  
**B. "approved" with decided_by "AUTO-001" (recommended)**  
C. "approved" with decided_by "" (no single rule decided it)  
D. "manager_review" (default to caution)

**Why B:** The test `test_a_claim_that_passes_all_three_rules_is_approved` expects decided_by "AUTO-001". This makes sense: the three finance rules check facts, and AUTO-001 is the desk's rule that enables automatic approval when those facts are fine.

[Answer]: "approved" with decided_by "AUTO-001"

---

## Assumptions

1. **Pure function:** `decide_claim()` is stateless. It doesn't access files, databases, or the system clock. All inputs arrive as arguments.

2. **Date format:** The expense_date in the claim dict arrives as a string in ISO format "YYYY-MM-DD" and must be parsed to datetime.date.

3. **Earlier claims structure:** Each claim in earlier_claims has at least "vendor" (string) and "expense_date" (string "YYYY-MM-DD").

4. **Vendor normalization:** "Cafe  Aroma" (extra spaces) and "CAFE AROMA" (capitals) should both match "Cafe Aroma". We normalize by stripping outer whitespace, collapsing inner spaces to one, and converting to uppercase.

5. **Rules dict structure:** `rules["meal_limit"]` is a dict mapping grade strings to float amounts. `rules["max_age_days"]` is an int (30).

6. **Check order:** The checks list should contain checks for FIN-001, FIN-003, and FIN-008 in that order, even if we find a refusal early.

7. **Early exit on refusal:** Once we find a rule that refuses the claim, we set the decision and decided_by, but we still run all three checks so the checks list is complete.

Please confirm these assumptions or correct any that are wrong.
