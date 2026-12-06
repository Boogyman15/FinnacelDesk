"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip, collapse spaces to one, uppercase."""
    return " ".join(vendor.split()).upper()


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
    # Build duplicate detection set
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }

    # FIN-001: Meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade not in meal_limits:
        fin001_passed = False
        fin001_checked = f"Grade '{grade}' has no known meal limit"
    else:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        # Format amount nicely: integer if whole number, otherwise two decimals
        amount_str = f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
        limit_str = f"₹{limit:,.0f}" if float(limit).is_integer() else f"₹{limit:,.2f}"
        fin001_checked = f"{amount_str} against limit of {limit_str} for grade {grade}"

    # FIN-003: Deadline check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"Expense date {claim['expense_date']} is {age_days} days old (limit: {max_age_days} days)"

    # FIN-008: Duplicate check
    claim_pair = (_normalize_vendor(claim["vendor"]), claim["expense_date"])
    fin008_passed = claim_pair not in duplicate_set
    if fin008_passed:
        fin008_checked = "No duplicate found"
    else:
        fin008_checked = f"Duplicate of earlier claim ({claim['vendor']}, {claim['expense_date']})"

    # Build checks list
    checks = [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": fin001_checked,
            "passed": fin001_passed,
        },
        {
            "rule_id": "FIN-003",
            "name": "Expense within 30 days",
            "checked": fin003_checked,
            "passed": fin003_passed,
        },
        {
            "rule_id": "FIN-008",
            "name": "Not a duplicate",
            "checked": fin008_checked,
            "passed": fin008_passed,
        },
    ]

    # Determine decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed or grade not in meal_limits:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
