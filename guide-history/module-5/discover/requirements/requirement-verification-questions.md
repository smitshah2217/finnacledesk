# Module 5: Requirement Verification Questions

## Questions

### 1. HMAC encoding for signature verification
When checking a token's signature, should we encode both the stored signature and the computed signature as UTF-8 bytes before comparing with `hmac.compare_digest`?

A. Yes, encode both as UTF-8 bytes before comparing (Recommended - ensures consistent comparison)  
B. Compare the hex strings directly  
C. Convert hex to bytes first  
D. Other (please describe)

**Why recommended:** `hmac.compare_digest` works with both strings and bytes, but explicit byte conversion ensures we're comparing the actual signature values consistently.

[Answer]:Yes, encode both as UTF-8 bytes before comparing

### 2. Invalid token form - claim ID pattern
The tests show claim IDs like "EXP-0035". Should `check_token()` validate that the claim_id part matches the pattern `EXP-\d+`?

A. Yes, validate the claim ID matches EXP-\d+ pattern (Recommended - matches the test expectations and docstring)  
B. No, accept any claim_id string since approvals.py will validate it  
C. Validate only that claim_id is not empty  
D. Other (please describe)

**Why recommended:** The docstring says "claim IDs look like EXP-0035" and the TOKEN_PATTERN in approvals.py enforces this.

[Answer]: Yes, validate the claim ID matches EXP-\d+ pattern

### 3. Expiry timestamp validation
Should `check_token()` validate that the expiry timestamp is a reasonable value (e.g., between year 2000 and year 2100)?

A. No, just check it's digits and can be converted to int (Recommended - simpler, sufficient)  
B. Yes, validate it's between 946684800 (2000-01-01) and 4102444800 (2100-01-01)  
C. Yes, validate it's not in the distant past (before year 2020)  
D. Other (please describe)

**Why recommended:** The tests only require checking if it's numeric. Extra validation adds complexity without clear security benefit.

[Answer]: No, just check it's digits and can be converted to int

### 4. Signature length validation
Should `check_token()` check that the signature is exactly 64 hexadecimal characters before computing and comparing?

A. Yes, validate length is exactly 64 and all chars are [0-9a-f] (Recommended - fail fast on obvious forgeries)  
B. No, just compare whatever is provided  
C. Only check the length, not the character set  
D. Other (please describe)

**Why recommended:** The docstring specifies "64 hex characters" and failing fast on malformed tokens is clearer.

[Answer]: Yes, validate length is exactly 64 and all chars are [0-9a-f]

## Assumptions

I'm assuming these based on the module prompt, given files, and tests:

1. **Token format is strict:** `claim_id.decision.expiry.signature` with exactly 4 dot-separated parts
2. **Decision values:** Only "approve" and "reject" are valid (from the TOKEN_PATTERN and DECISIONS dict)
3. **Expiry comparison:** A token is expired when `now >= expires_at` (at or after)
4. **Database transaction:** `record_decision()` will be called inside a transaction that approvals.py manages, so no COMMIT or ROLLBACK in that function
5. **Return values for invalid tokens:** When outcome is "invalid", return empty strings for claim_id and decision
6. **Case sensitivity:** Signatures are lowercase hex; "approve"/"reject" are lowercase

Please fill in your answers above and let me know if any assumptions need correction.
