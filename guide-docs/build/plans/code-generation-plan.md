# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Convert payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal string using `.hexdigest()`

### Step 2: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots to create the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload concatenated with the signature: `{payload}.{signature}`

### Step 3: Implement `check_token()` function - format validation
- [x] Split token by dots, check for exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from parts
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and convert to int
- [x] Validate signature is exactly 64 characters and all are [0-9a-f]
- [x] If any validation fails, return `("invalid", "", "")`

### Step 4: Implement `check_token()` function - signature verification
- [x] Reconstruct payload from first three parts: `{claim_id}.{decision}.{expiry}`
- [x] Compute expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest()` with both encoded as UTF-8 bytes
- [x] If signatures don't match, return `("invalid", "", "")`

### Step 5: Implement `check_token()` function - expiry check
- [x] Compare `now >= expires_at` to determine if expired
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

### Step 6: Implement `record_decision()` function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Get the row count from cursor.rowcount
- [x] Return `True` if rowcount == 1, otherwise return `False`
- [x] Do not call commit() or rollback()

### Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all pass
- [x] Run `uv run pytest` and verify all tests pass
- [x] Run `uv run check.py` and verify all checks pass
- [x] Test with `uv run approvals.py list` and `uv run approvals.py decide`
