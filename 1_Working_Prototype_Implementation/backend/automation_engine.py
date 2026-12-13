"""
Real Event Automation Engine (Syllabus Unit 4 — CO4).

Implements persistent, stateful automation rules:
  1. AUTO-ALLOCATE    : Assigns tasks & workload hours to 6 workstream leads + volunteers.
  2. DEADLINE-WATCHER : Evaluates task deadlines against current/simulated clock; flags Due Soon & Overdue escalations.
  3. CONFLICT-GUARD   : Holds promo launch tasks if unresolved resource conflicts exist.
  4. ARTIFACT-SYNC    : Automatically writes task_tracker.csv, event_deadlines.ics, execution_plan.md, and audit logs.
  5. WEBHOOK-DISPATCH : Sends real HTTP POST JSON payloads to Slack / Discord / Custom Webhook (or logs local dispatch).
"""

import csv
import io
import json
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "outputs"
STATE_FILE = DATA_DIR / "runtime_state.json"


def _compute_team_workload(tasks: List[Dict[str, Any]], vol_alloc: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    vol_map = {v["workstream"]: v["assigned_volunteers"] for v in vol_alloc}
    teams: Dict[str, Dict[str, Any]] = {}
    for t in tasks:
        ws = t["workstream"]
        if ws not in teams:
            teams[ws] = {
                "workstream": ws,
                "lead_role": t["owner_role"],
                "volunteers": vol_map.get(ws, 1),
                "total_tasks": 0,
                "completed_tasks": 0,
                "overdue_tasks": 0,
                "due_soon_tasks": 0,
                "total_hours": 0,
            }
        teams[ws]["total_tasks"] += 1
        teams[ws]["total_hours"] += int(t.get("estimated_hours", 3))
        if t.get("status") == "Done":
            teams[ws]["completed_tasks"] += 1
        elif t.get("health") == "OVERDUE":
            teams[ws]["overdue_tasks"] += 1
        elif t.get("health") == "DUE SOON":
            teams[ws]["due_soon_tasks"] += 1
    return list(teams.values())


def evaluate_deadlines(tasks: List[Dict[str, Any]], current_date: str, conflicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    cur_dt = datetime.strptime(current_date, "%Y-%m-%d")
    has_critical_conflict = any(c["severity"] == "Critical" for c in conflicts)
    notifications: List[Dict[str, Any]] = []

    for t in tasks:
        due_dt = datetime.strptime(t["deadline_date"], "%Y-%m-%d")
        delta = (due_dt - cur_dt).days
        t["days_remaining"] = delta

        # Conflict guard rule on promotional launch
        if has_critical_conflict and t["task_id"].startswith("PRM-") and t["status"] != "Done":
            t["blocked_by_conflict"] = True
        else:
            t["blocked_by_conflict"] = False

        if t["status"] == "Done":
            t["health"] = "COMPLETED"
            continue

        if delta < 0:
            t["health"] = "OVERDUE"
            notifications.append({
                "level": "CRITICAL ESCALATION",
                "rule": "DEADLINE-WATCHER",
                "task_id": t["task_id"],
                "recipient": f"{t['owner_role']} + Faculty Coordinator",
                "message": f"[{t['task_id']}] '{t['title']}' is OVERDUE by {abs(delta)} day(s) (due {t['deadline_date']}). Escalated automatically.",
            })
        elif delta <= 3:
            t["health"] = "DUE SOON"
            notifications.append({
                "level": "REMINDER",
                "rule": "DEADLINE-WATCHER",
                "task_id": t["task_id"],
                "recipient": t["owner_role"],
                "message": f"[{t['task_id']}] '{t['title']}' is due in {delta} day(s) on {t['deadline_date']}.",
            })
        else:
            t["health"] = "ON TRACK"

        if t.get("blocked_by_conflict"):
            notifications.append({
                "level": "CONFLICT HOLD",
                "rule": "CONFLICT-GUARD",
                "task_id": t["task_id"],
                "recipient": "Faculty Coordinator & Design Lead",
                "message": f"Promo task [{t['task_id']}] held automatically until Critical Venue/Resource conflict is resolved.",
            })

    return {"tasks": tasks, "notifications": notifications}


def export_markdown(bundle: Dict[str, Any], tasks: List[Dict[str, Any]]) -> str:
    inp = bundle["input"]
    s2 = bundle["steps"]["step2_resources"]["output"]
    s3 = bundle["steps"]["step3_scheduling"]["output"]
    s4 = bundle["steps"]["step4_risks"]["output"]
    s5 = bundle["steps"]["step5_synthesis"]["output"]
    val = bundle["validation"]

    lines = [
        f"# Event Execution Plan: {inp['event_name']}",
        "",
        f"- **Date:** {inp['event_date']} ({s3['days_until_event']} days runway from {inp['reference_date']})",
        f"- **Venue:** {inp['venue']} (Capacity: {s2['venue_capacity_used']})",
        f"- **Audience:** {inp['audience_size']} | **Volunteers:** {inp['volunteer_count']} | **Tracks:** {inp['tracks']}",
        f"- **Budget:** INR {inp['budget']:,} ({s2['budget_mode']})",
        f"- **Objectives:** {inp['objectives']}",
        f"- **Validation:** {val['validation_score']}/{val['max_score']} — {val['grade']}",
        "",
        "## 1. Executive Summary",
        s5["executive_summary"],
        "",
        "## 2. Budget Breakdown",
        "| Category | Share | Allocated (INR) | Strategy |",
        "|---|---:|---:|---|",
    ]
    for b in s2["budget_breakdown"]:
        lines.append(f"| {b['category']} | {b['percentage']}% | INR {b['allocated_inr']:,} | {b['strategy']} |")

    if s2["resource_conflicts"]:
        lines.extend(["", "## 3. Resource & Capacity Conflicts Detected"])
        for c in s2["resource_conflicts"]:
            lines.append(f"- **[{c['conflict_id']} — {c['severity']}] {c['type']}:** {c['detail']} *Fix:* {c['recommended_fix']}")

    lines.extend([
        "",
        "## 4. Automated Task Allocation & Deadlines",
        "| ID | Workstream | Task | Owner | Priority | Due Date | Status | Health |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for t in tasks:
        lines.append(f"| {t['task_id']} | {t['workstream']} | {t['title']} | {t['owner_role']} | {t['priority']} | {t['deadline_date']} | {t['status']} | {t.get('health','ON TRACK')} |")

    lines.extend(["", "## 5. Event-Day Run-of-Show", "| Time | Session | Owner | Location |", "|---|---|---|---|"])
    for r in s3["run_of_show"]:
        lines.append(f"| {r['time']} | {r['session']} | {r['owner']} | {r['location']} |")

    lines.extend(["", "## 6. Risk Register", "| ID | Domain | Score | Severity | Preventive Action | Contingency |", "|---|---|---:|---|---|---|"])
    for r in s4["risk_register"]:
        lines.append(f"| {r['risk_id']} | {r['domain']} | {r['risk_score']}/25 | {r['severity']} | {r['preventive_action']} | {r['day_of_contingency']} |")

    lines.extend(["", "## 7. Stakeholder Communication Templates"])
    for cm in s5["stakeholder_communications"]:
        lines.extend([f"### {cm['audience']} ({cm['channel']})", f"**Subject:** {cm['subject']}", "```text", cm["body"], "```", ""])

    lines.extend(["## 8. Responsible AI & Sign-Off Gates"])
    for r in s5["responsible_ai_checklist"]:
        lines.append(f"- **{r['dimension']}** ({r['status']}): {r['check']}")
    for g in s5["human_signoff_gates"]:
        lines.append(f"- {g}")
    return "\n".join(lines)


def export_csv(tasks: List[Dict[str, Any]]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Task ID", "Workstream", "Title", "Owner Role", "Priority", "T-Minus", "Deadline Date", "Status", "Health", "Blocked By Conflict", "Deliverable", "Automation Trigger"])
    for t in tasks:
        w.writerow([t["task_id"], t["workstream"], t["title"], t["owner_role"], t["priority"], t["t_minus_label"], t["deadline_date"], t["status"], t.get("health", "ON TRACK"), t.get("blocked_by_conflict", False), t["deliverable"], t["automation_trigger"]])
    return buf.getvalue()


def export_ics(event_name: str, tasks: List[Dict[str, Any]]) -> str:
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//EventFlowAI//CaseStudy25//EN", f"X-WR-CALNAME:{event_name} Deadlines"]
    for t in tasks:
        dt = t["deadline_date"].replace("-", "")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{t['task_id']}-{dt}@eventflow.local",
            f"DTSTART;VALUE=DATE:{dt}",
            f"SUMMARY:[{t['priority']}] {t['task_id']}: {t['title']}",
            f"DESCRIPTION:Owner={t['owner_role']} | Workstream={t['workstream']} | Deliverable={t['deliverable']}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\n".join(lines)


def sync_artifacts_to_disk(state: Dict[str, Any]) -> List[str]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = state["bundle"]
    tasks = state["tasks"]

    (OUTPUT_DIR / "execution_plan.md").write_text(export_markdown(bundle, tasks), encoding="utf-8")
    (OUTPUT_DIR / "task_tracker.csv").write_text(export_csv(tasks), encoding="utf-8")
    (OUTPUT_DIR / "event_deadlines.ics").write_text(export_ics(bundle["input"]["event_name"], tasks), encoding="utf-8")
    (OUTPUT_DIR / "automation_audit_log.json").write_text(
        json.dumps({
            "event_name": bundle["input"]["event_name"],
            "simulated_date": state["simulated_date"],
            "team_workload": state["team_workload"],
            "active_notifications": state["notifications"],
            "audit_log": state["audit_log"],
        }, indent=2),
        encoding="utf-8",
    )
    return ["outputs/execution_plan.md", "outputs/task_tracker.csv", "outputs/event_deadlines.ics", "outputs/automation_audit_log.json"]


def save_state(state: Dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def load_state() -> Optional[Dict[str, Any]]:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return None


def initialize_automation_state(bundle: Dict[str, Any], simulated_date: Optional[str] = None) -> Dict[str, Any]:
    ref_date = simulated_date or bundle["input"]["reference_date"]
    tasks = [dict(t) for t in bundle["steps"]["step3_scheduling"]["output"]["scheduled_tasks"]]
    conflicts = bundle["steps"]["step2_resources"]["output"]["resource_conflicts"]
    vol_alloc = bundle["steps"]["step2_resources"]["output"]["volunteer_allocation"]

    eval_res = evaluate_deadlines(tasks, ref_date, conflicts)
    team_workload = _compute_team_workload(eval_res["tasks"], vol_alloc)

    log_entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "trigger": "EVENT_PLAN_GENERATED",
        "simulated_date": ref_date,
        "actions": [
            f"AUTO-ALLOCATE: Assigned {len(tasks)} tasks across 6 leads & {bundle['input']['volunteer_count']} volunteers.",
            f"DEADLINE-WATCHER: Evaluated {len(tasks)} deadlines -> {len(eval_res['notifications'])} active alerts.",
            "ARTIFACT-SYNC: Exported execution_plan.md, task_tracker.csv, and event_deadlines.ics.",
        ],
    }

    state = {
        "bundle": bundle,
        "simulated_date": ref_date,
        "tasks": eval_res["tasks"],
        "notifications": eval_res["notifications"],
        "team_workload": team_workload,
        "audit_log": [log_entry],
    }
    state["synced_files"] = sync_artifacts_to_disk(state)
    save_state(state)
    return state


def run_automation_sweep(advance_days: int = 0, webhook_url: str = "", reset_clock: bool = False) -> Dict[str, Any]:
    state = load_state()
    if not state:
        raise ValueError("No active event plan in state. Generate an event first.")

    if reset_clock:
        new_date = state["bundle"]["input"]["reference_date"]
    else:
        cur_dt = datetime.strptime(state["simulated_date"], "%Y-%m-%d") + timedelta(days=advance_days)
        new_date = cur_dt.strftime("%Y-%m-%d")
    state["simulated_date"] = new_date

    conflicts = state["bundle"]["steps"]["step2_resources"]["output"]["resource_conflicts"]
    vol_alloc = state["bundle"]["steps"]["step2_resources"]["output"]["volunteer_allocation"]
    eval_res = evaluate_deadlines(state["tasks"], new_date, conflicts)
    state["tasks"] = eval_res["tasks"]
    state["notifications"] = eval_res["notifications"]
    state["team_workload"] = _compute_team_workload(state["tasks"], vol_alloc)

    overdue_cnt = sum(1 for t in state["tasks"] if t.get("health") == "OVERDUE")
    due_soon_cnt = sum(1 for t in state["tasks"] if t.get("health") == "DUE SOON")

    actions = [
        f"DEADLINE-WATCHER (Clock={new_date}): {overdue_cnt} OVERDUE escalation(s), {due_soon_cnt} DUE SOON reminder(s).",
        "ARTIFACT-SYNC: Updated task_tracker.csv, event_deadlines.ics, and automation_audit_log.json.",
    ]

    webhook_result = None
    if webhook_url and webhook_url.startswith(("http://", "https://")):
        payload = {
            "source": "EventFlow_AI_CaseStudy25",
            "event_name": state["bundle"]["input"]["event_name"],
            "simulated_date": new_date,
            "overdue_count": overdue_cnt,
            "due_soon_count": due_soon_cnt,
            "notifications": state["notifications"][:10],
        }
        try:
            req = urllib.request.Request(
                webhook_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                webhook_result = {"dispatched": True, "live_http": True, "status_code": resp.status, "url": webhook_url}
                actions.append(f"WEBHOOK-DISPATCH: Live POST to {webhook_url} returned HTTP {resp.status}.")
        except Exception as exc:
            webhook_result = {"dispatched": False, "live_http": True, "error": str(exc), "url": webhook_url}
            actions.append(f"WEBHOOK-DISPATCH: Live POST failed ({exc}).")
    else:
        webhook_result = {"dispatched": True, "live_http": False, "note": "Simulated local webhook dispatch logged (enter Slack/Discord/Webhook URL for live HTTP POST)."}
        actions.append("WEBHOOK-DISPATCH: Logged outbound notification payload locally.")

    state["audit_log"].insert(0, {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "trigger": "CLOCK_RESET" if reset_clock else (f"AUTOMATION_SWEEP (+{advance_days}d)" if advance_days else "MANUAL_AUTOMATION_SWEEP"),
        "simulated_date": new_date,
        "actions": actions,
        "webhook": webhook_result,
    })
    state["audit_log"] = state["audit_log"][:25]
    state["synced_files"] = sync_artifacts_to_disk(state)
    save_state(state)
    return state


def update_task_status(task_id: str, new_status: str) -> Dict[str, Any]:
    state = load_state()
    if not state:
        raise ValueError("No active event state.")

    found = False
    for t in state["tasks"]:
        if t["task_id"] == task_id:
            t["status"] = new_status
            found = True
            break
    if not found:
        raise KeyError(f"Task {task_id} not found")

    conflicts = state["bundle"]["steps"]["step2_resources"]["output"]["resource_conflicts"]
    vol_alloc = state["bundle"]["steps"]["step2_resources"]["output"]["volunteer_allocation"]
    eval_res = evaluate_deadlines(state["tasks"], state["simulated_date"], conflicts)
    state["tasks"] = eval_res["tasks"]
    state["notifications"] = eval_res["notifications"]
    state["team_workload"] = _compute_team_workload(state["tasks"], vol_alloc)

    state["audit_log"].insert(0, {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "trigger": f"TASK_STATUS_CHANGED ({task_id} -> {new_status})",
        "simulated_date": state["simulated_date"],
        "actions": [f"Updated {task_id} to '{new_status}', recalculated team workload & cleared/updated alerts."],
    })
    state["synced_files"] = sync_artifacts_to_disk(state)
    save_state(state)
    return state
