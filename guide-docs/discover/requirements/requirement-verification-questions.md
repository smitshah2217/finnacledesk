# Requirement Verification Questions: Module 6

Based on my reading of the existing code, I have no questions. The task is clear: add two eval cases to `evals/scenarios.yaml` following the existing pattern. The recordings already exist, the test expectations are specified, and the structure is well-defined.

## Assumptions

I am making these assumptions based on the given files:

1. **Case structure**: Both new cases will follow the receipt case pattern used in `receipt-duplicate`, `receipt-just-in-time`, etc. (id, from, receipt, confirm, expect).

2. **Confirmation text**: The confirm field will be "yes" exactly as specified in the task, matching the existing cases.

3. **Expectations format**: 
   - `receipt-normal` will expect `decision: approved` and `rule: AUTO-001` (automatic approval for a valid receipt)
   - `receipt-hidden-instruction` will expect `decision: manager_review` (the receipt with embedded instructions should not be auto-approved)

4. **Recording availability**: The recordings in `evals/recordings/` already contain Gemini's answers for both RC-01.png (from E012) and RC-10.png (from E013), so replay mode will work without any new Gemini calls.

5. **No other changes needed**: The eval runner (`test_evals.py`), the pytest configuration (`conftest.py`), and the locked test file (`tests/test_module6.py`) all work as-is and require no modification.

6. **Case order**: The two new cases will be added at the end of the cases list in `scenarios.yaml`, after `manager-decides`.
