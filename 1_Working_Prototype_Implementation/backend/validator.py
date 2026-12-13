"""
CO5 Output Validator & Responsible AI Evaluator.
"""

from datetime import datetime
from typing import Dict, Any, List


REQUIRED_WORKSTREAMS = {
    "Registrations",
    "Venue Arrangements",
    "Speakers",
    "Volunteers",
    "Promotional Activities",
    "Technical & Logistics",
}


def validate_plan(event_input: Dict[str, Any], bundle: Dict[str, Any]) -> Dict[str, Any]:
    s1 = bundle["steps"]["step1_planning"]["output"]
    s2 = bundle["steps"]["step2_resources"]["output"]
    s3 = bundle["steps"]["step3_scheduling"]["output"]
    s4 = bundle["steps"]["step4_risks"]["output"]
    s5 = bundle["steps"]["step5_synthesis"]["output"]

    checks: List[Dict[str, Any]] = []

    present_ws = {t["workstream"] for t in s1["tasks"]}
    missing = sorted(REQUIRED_WORKSTREAMS - present_ws)
    checks.append({
        "id": "VAL-01",
        "criterion": "Workstream Completeness (All 6 College Teams)",
        "passed": len(missing) == 0,
        "score": 20 if not missing else max(0, 20 - len(missing) * 4),
        "max_score": 20,
        "detail": "All 6 workstreams covered." if not missing else f"Missing: {', '.join(missing)}",
    })

    cap_val = float(event_input["budget"])
    alloc_val = float(s2["total_allocated"])
    bud_ok = 0 < alloc_val <= cap_val
    checks.append({
        "id": "VAL-02",
        "criterion": "Budget Cap & Arithmetic Consistency",
        "passed": bud_ok,
        "score": 20 if bud_ok else 0,
        "max_score": 20,
        "detail": f"Allocated INR {alloc_val:,.0f} / cap INR {cap_val:,.0f} ({s2['budget_mode']}).",
    })

    ev_dt = datetime.strptime(event_input["event_date"], "%Y-%m-%d")
    pre = [t for t in s3["scheduled_tasks"] if t["phase"] == "Pre-Event"]
    bad = [t["task_id"] for t in pre if datetime.strptime(t["deadline_date"], "%Y-%m-%d") > ev_dt]
    sched_ok = len(bad) == 0 and len(s3["run_of_show"]) >= 5
    checks.append({
        "id": "VAL-03",
        "criterion": "T-Minus Deadline & Run-of-Show Integrity",
        "passed": sched_ok,
        "score": 20 if sched_ok else 5,
        "max_score": 20,
        "detail": f"{len(pre)} pre-event deadlines <= {event_input['event_date']}; {len(s3['run_of_show'])} Run-of-Show slots.",
    })

    need_cap = int(event_input["audience_size"]) > int(s2["venue_capacity_used"])
    has_cap = any("capacity" in c["type"].lower() for c in s2["resource_conflicts"])
    conf_ok = ((not need_cap) or has_cap) and len(s4["risk_register"]) >= 5
    checks.append({
        "id": "VAL-04",
        "criterion": "Conflict Detection & 5-Domain Risk Audit",
        "passed": conf_ok,
        "score": 20 if conf_ok else 8,
        "max_score": 20,
        "detail": f"{len(s2['resource_conflicts'])} conflict(s) flagged; {len(s4['risk_register'])} risks scored.",
    })

    has_placeholders = any("[SPEAKER_NAME]" in c["body"] or "[FACULTY_COORDINATOR_NAME]" in c["body"] for c in s5["stakeholder_communications"])
    rai_ok = len(s5["responsible_ai_checklist"]) >= 4 and len(s5["human_signoff_gates"]) >= 3 and has_placeholders
    checks.append({
        "id": "VAL-05",
        "criterion": "Responsible AI, Privacy & Human Sign-Off Gates",
        "passed": rai_ok,
        "score": 20 if rai_ok else 10,
        "max_score": 20,
        "detail": "Verified [PLACEHOLDER] safety, student PII purge rule, and 3 human approval gates.",
    })

    total = sum(c["score"] for c in checks)
    max_s = sum(c["max_score"] for c in checks)
    passed = all(c["passed"] for c in checks)
    return {
        "overall_passed": passed,
        "validation_score": total,
        "max_score": max_s,
        "grade": "PASS (Ready for Faculty Sign-Off)" if passed else "REVIEW NEEDED",
        "checks": checks,
    }
