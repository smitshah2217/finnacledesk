# Module 5: Requirements

## Goal

Implement four functions in `links.py` that create and verify signed approval links for manager decisions, ensuring links cannot be forged and decisions are recorded exactly once.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string (encoded as UTF-8) using the secret key, returning 64 lowercase hexadecimal characters.

**Test:** Unit test verifies the signature for "EXP-0035.approve.1800172800" with a known key matches the expected hex string.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is computed over the first three parts joined by dots.

**Test:** Unit test verifies a created token has the correct format (four dot-separated parts) and passes signature verification.

### FR3: Token validation
`check_token(token, key, now)` validates a token's format, signature, and expiry. It returns `("ok", claim_id, decision)` for valid unexpired tokens, `("expired", claim_id, decision)` for valid but expired tokens, or `("invalid", "", "")` for malformed or forged tokens.

Format checks: exactly 4 dot-separated parts, claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is numeric (1-12 digits), signature is 64 lowercase hex characters.

Signature check: recompute the signature over the first three parts and compare using `hmac.compare_digest` with UTF-8 encoded bytes.

Expiry check: token is expired when `now >= expires_at`.

**Test:** Unit tests verify good tokens pass, changed characters fail, wrong keys fail, malformed tokens fail, and expired tokens return "expired".

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim's status is still "manager_review". It executes one UPDATE with a WHERE clause checking both claim_id and status, then returns `True` if one row changed (first click) or `False` if zero rows changed (already decided).

The function does not commit; `approvals.py` manages the transaction.

**Test:** Unit tests verify the first call records the decision, the second call returns False and changes nothing, and claims not in "manager_review" status are never changed.

## Guardrails

### G1: Signatures prevent forgery
Any change to a token's claim_id, decision, or expiry breaks the HMAC-SHA256 signature, causing `check_token()` to return "invalid". The secret key never appears in tokens or logs.

**Enforcement:** `check_token()` recomputes the signature and compares with `hmac.compare_digest`, which takes constant time regardless of how many characters match, preventing timing attacks that could reveal partial signature values.

### G2: Only the first decision counts
Once a decision is recorded, the claim's status changes from "manager_review" to "approved" or "rejected". The guarded UPDATE in `record_decision()` checks `status = 'manager_review'` in the WHERE clause, so subsequent clicks find zero matching rows and change nothing, even if two clicks arrive simultaneously.

**Enforcement:** One atomic UPDATE statement with status in the WHERE clause; no separate read-then-write that could allow a race condition.

### G3: Keys stay secret
The secret key in `data/approval.key` is never printed, logged, or committed to version control. It is already in `.gitignore`.

**Enforcement:** The four functions accept the key as a parameter but never output it. The key check at Finish verifies no keys are staged.

## Summary

These four functions create a cryptographically signed approval system where links cannot be forged (HMAC-SHA256 with a secret key) and manager decisions are recorded exactly once (atomic guarded UPDATE). The design prevents timing attacks, race conditions, and accidental key disclosure.
