# Execution Plan: Module 4

## Files to change

**`claim_rules.py`**: Fill in the `decide_claim()` function (currently raises NotImplementedError). This is the only file I will modify.

## Work order

1. **Implement `decide_claim()` in `claim_rules.py`**: 
   - Parse the expense_date string to a datetime.date object
   - Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate detection
   - Run three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
   - Determine the decision based on which checks pass or fail
   - Return the decision dict with decision, decided_by, and checks list

## Tests to run

1. **`uv run pytest tests/test_module4.py`**: The eleven locked tests for this module
2. **`uv run pytest`**: All tests including earlier modules
3. **Integration test**: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` (should show "Approved automatically (AUTO-001)")
4. **`uv run check.py`**: Code quality checks

## What I will not do

- I will not change `tests/test_module4.py` (it's locked)
- I will not change the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- I will not add logging, configuration, or extra features beyond the three rules
- I will not add defensive code for malformed inputs (the tests provide valid data)
