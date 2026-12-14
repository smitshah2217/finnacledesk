# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Parse the expense_date from the claim dict (ISO string "YYYY-MM-DD") to a datetime.date object using `date.fromisoformat()`.

- [x] **Step 2:** Build a set of normalized (vendor, date) pairs from earlier_claims for fast duplicate lookup. For each earlier claim: normalize the vendor (strip whitespace, collapse multiple spaces to single space, convert to uppercase), parse the expense_date string to a date object, add the tuple `(normalized_vendor, date_obj)` to the set.

- [x] **Step 3:** Normalize the vendor from the current claim the same way (strip, collapse spaces, uppercase) for comparison.

- [x] **Step 4:** Create three check dicts, one for each rule, with rule_id, name, checked (describing what was compared), and passed (boolean). Start with passed = False for all; we'll update them as we check.

- [x] **Step 5:** Check FIN-001 (meal limit): Look up the employee's grade in `rules["meal_limit"]`. If the grade is not found (missing or empty string), this means we cannot verify the limit, so we'll need to send to manager review. If found, compare claim["amount"] <= limit. Update the FIN-001 check with the comparison details and passed status.

- [x] **Step 6:** Check FIN-003 (deadline): Calculate `age_days = (today - expense_date).days`. The claim passes if age_days <= rules["max_age_days"]. Update the FIN-003 check with the age and passed status.

- [x] **Step 7:** Check FIN-008 (duplicate): Look up `(normalized_vendor, expense_date)` in the set we built. If found, it's a duplicate. Update the FIN-008 check with whether it's a duplicate and passed status (passed = not a duplicate).

- [x] **Step 8:** Determine the decision and decided_by based on the check results:
  - If FIN-008 failed (duplicate found), decision = "refused", decided_by = "FIN-008"
  - Else if FIN-003 failed (past deadline), decision = "refused", decided_by = "FIN-003"
  - Else if FIN-001 failed or the grade was not found, decision = "manager_review", decided_by = ""
  - Else all three passed, decision = "approved", decided_by = "AUTO-001"

- [x] **Step 9:** Return the dict with decision, decided_by, and checks (list of the three check dicts in order FIN-001, FIN-003, FIN-008).

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all eleven tests pass.

- [x] **Step 11:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify the response shows "Approved automatically (AUTO-001)".

- [x] **Step 13:** Run `uv run check.py` and verify all checks pass.
