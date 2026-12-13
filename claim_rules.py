"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense_date from the claim
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build a set of normalized (vendor, date) pairs for duplicate detection
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor: strip, collapse spaces, uppercase."""
        return " ".join(vendor.split()).upper()
    
    earlier_vendor_dates = set()
    for earlier in earlier_claims:
        norm_vendor = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_vendor_dates.add((norm_vendor, earlier_date))
    
    # Step 3: Normalize the vendor from the current claim
    normalized_claim_vendor = normalize_vendor(claim["vendor"])
    
    # Step 4: Create three check dicts (we'll update them as we check)
    checks = [
        {"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "", "passed": False},
        {"rule_id": "FIN-003", "name": "Within deadline", "checked": "", "passed": False},
        {"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "", "passed": False},
    ]
    
    # Step 5: Check FIN-001 (meal limit)
    grade = claim["grade"]
    meal_limit_dict = rules["meal_limit"]
    grade_has_limit = grade in meal_limit_dict
    
    if grade_has_limit:
        limit = meal_limit_dict[grade]
        amount = claim["amount"]
        fin001_passed = amount <= limit
        checks[0]["checked"] = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
        checks[0]["passed"] = fin001_passed
    else:
        checks[0]["checked"] = f"grade '{grade}' not found in meal limits"
        checks[0]["passed"] = False
    
    # Step 6: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    checks[1]["checked"] = f"{age_days} days old (limit {max_age_days} days)"
    checks[1]["passed"] = fin003_passed
    
    # Step 7: Check FIN-008 (duplicate)
    is_duplicate = (normalized_claim_vendor, expense_date) in earlier_vendor_dates
    checks[2]["checked"] = f"vendor '{claim['vendor']}' on {claim['expense_date']}" + (
        " matches an earlier claim" if is_duplicate else " is not a duplicate"
    )
    checks[2]["passed"] = not is_duplicate
    
    # Step 8: Determine decision and decided_by
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not grade_has_limit or not checks[0]["passed"]:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
