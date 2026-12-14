# Module 5: Execution Plan

## Files to Change

### `links.py` - implement four functions (the only file that changes)
1. `sign(payload, key)` - compute HMAC-SHA256 and return as 64-character hex string
2. `make_token(claim_id, decision, expires_at, key)` - assemble the four parts with signature
3. `check_token(token, key, now)` - validate format, verify signature, check expiry
4. `record_decision(conn, claim_id, new_status)` - guarded UPDATE for first-click-wins

## Tests to Run

1. `uv run pytest tests/test_module5.py` - the locked tests for this module
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - verify a waiting claim shows with Approve/Reject links
4. `uv run approvals.py decide "<link>"` - verify decision records once and rejects duplicates
5. `uv run check.py` - verify code quality passes all checks

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding logging or printing inside the four functions
- Not reading or writing `data/approval.key` (approvals.py handles that)
- Not adding commits or key exposure
- Not implementing extra validation beyond what the tests require
- Not adding web endpoints (they already exist in `approval_pages.py`)

## Order of Implementation

1. Implement `sign()` first - it's the foundation for `make_token()` and `check_token()`
2. Implement `make_token()` - straightforward assembly using `sign()`
3. Implement `check_token()` - most complex, needs format validation, signature verification, expiry check
4. Implement `record_decision()` - single guarded UPDATE statement
5. Run all tests and verify they pass
