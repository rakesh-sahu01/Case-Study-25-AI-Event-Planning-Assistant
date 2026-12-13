"""
5-Step Connected Prompt Chain Definitions (Syllabus Unit 2 — CO2).
Each prompt explicitly defines: Role, Context, Task, Constraints, Few-Shot Example, Output Format.
"""

import json
from typing import Dict, Any, List


PROMPT_CHAIN_SPECS: List[Dict[str, Any]] = [
    {
        "id": "step1_planning",
        "step": 1,
        "title": "Task Decomposition & Workstream Planning",
        "syllabus_tag": "Unit 2 (CO2): Task Decomposition",
        "role": "Senior College Event Operations Lead",
        "context_template": (
            "Organizing '{event_name}' on {event_date} at '{venue}' for {audience_size} attendees. "
            "Approved budget: INR {budget}. Volunteers available: {volunteer_count}. Tracks: {tracks}. "
            "Objectives: {objectives}"
        ),
        "task": (
            "Break the event into non-overlapping actionable tasks across 6 mandatory college workstreams: "
            "Registrations, Venue Arrangements, Speakers, Volunteers, Promotional Activities, and Technical & Logistics."
        ),
        "constraints": [
            "Minimum 3 tasks per workstream with concrete deliverables and estimated effort hours.",
            "Do not fabricate real speaker names, phone numbers, or room approvals.",
            "Log any missing or ambiguous input data in 'assumptions_and_gaps'.",
        ],
        "few_shot_example": {
            "input": "Cloud Bootcamp | 150 attendees | Seminar Hall A",
            "output": {
                "task_id": "REG-01",
                "workstream": "Registrations",
                "title": "Launch Registration Form with Roll-Number Validation",
                "deliverable": "Live registration form + waitlist cap",
                "estimated_hours": 4,
            },
        },
        "output_format": "JSON: { event_summary, workstreams[], tasks[], assumptions_and_gaps[] }",
    },
    {
        "id": "step2_resources",
        "step": 2,
        "title": "Resource Allocation & Budget Optimization",
        "syllabus_tag": "Unit 2 & 4 (CO2/CO4): Chained Constraint Math",
        "role": "College Finance & Resource Allocation Coordinator",
        "context_template": (
            "Using {task_count} tasks from Step 1 for '{event_name}', distribute INR {budget} and {volunteer_count} "
            "volunteers across all 6 workstreams for {audience_size} attendees at '{venue}' (capacity: {venue_capacity})."
        ),
        "task": (
            "Produce an itemized budget split, assign volunteer counts per workstream, and detect any "
            "budget shortfalls, venue capacity mismatches, or staffing bottlenecks."
        ),
        "constraints": [
            "Total allocated budget MUST be <= INR {budget} (no overruns).",
            "Activate Micro-Budget Frugal Mode if total budget <= INR 15,000 or per-head < INR 90.",
            "Trigger CONF-CAP-01 if audience_size > venue_capacity; trigger CONF-VOL-02 if audience/volunteers > 25.",
        ],
        "few_shot_example": {
            "input": "Audience: 450 | Venue: Seminar Hall (cap 200) | Volunteers: 6",
            "output": {
                "resource_conflicts": [
                    {"conflict_id": "CONF-CAP-01", "severity": "Critical", "type": "Venue Capacity Mismatch"}
                ]
            },
        },
        "output_format": "JSON: { budget_mode, total_budget, total_allocated, contingency_reserve, budget_breakdown[], volunteer_allocation[], resource_conflicts[] }",
    },
    {
        "id": "step3_scheduling",
        "step": 3,
        "title": "Milestone Scheduling & Event-Day Timeline",
        "syllabus_tag": "Unit 2 & 4 (CO2/CO4): Backward Scheduling & Triggers",
        "role": "Academic Critical-Path Scheduler",
        "context_template": (
            "Event '{event_name}' is on {event_date} ({days_until_event} days from {reference_date}). "
            "Chaining {task_count} tasks from Step 1 and {conflict_count} conflict alerts from Step 2."
        ),
        "task": (
            "Assign backward T-minus deadlines (YYYY-MM-DD) for all tasks, define milestone gates, "
            "generate an event-day Run-of-Show, and attach automated reminder rules to every task."
        ),
        "constraints": [
            "All pre-event deadlines must be >= {reference_date} and <= {event_date}.",
            "If days_until_event < 10, activate Compressed Sprint Schedule and compress T-minus dates proportionally.",
            "Every task must carry an automation_trigger rule specifying reminder timing and escalation owner.",
        ],
        "few_shot_example": {
            "input": "Event: 2026-12-26 | Reference: 2026-12-09 (17 days)",
            "output": {
                "task_id": "VEN-01",
                "t_minus": "T-16d",
                "deadline_date": "2026-12-10",
                "automation_trigger": "Remind Venue Coordinator 48h prior; escalate to Faculty Advisor if overdue.",
            },
        },
        "output_format": "JSON: { schedule_mode, days_until_event, scheduled_tasks[], milestones[], run_of_show[] }",
    },
    {
        "id": "step4_risks",
        "step": 4,
        "title": "Risk Identification & Conflict Mitigation",
        "syllabus_tag": "Unit 5 (CO5): Reliability & Failure-Mode Audit",
        "role": "Campus Risk & Operations Auditor",
        "context_template": (
            "Audit Steps 1-3 for '{event_name}' (Audience: {audience_size}, Budget: INR {budget}, "
            "Days left: {days_until_event}, Conflicts detected: {conflict_count})."
        ),
        "task": (
            "Build a scored Risk Register (Likelihood x Impact) covering Budget, Venue/Capacity, Volunteers, "
            "Speakers/Schedule, and Tech/Safety, with concrete preventive actions and day-of contingencies."
        ),
        "constraints": [
            "Every conflict from Step 2 must appear as a High or Critical risk with an actionable fix.",
            "Cover at least 5 distinct operational risk domains.",
            "Specify a clear owner and day-of fallback action for each risk.",
        ],
        "few_shot_example": {
            "input": "Conflict: 450 attendees in 200-seat hall",
            "output": {
                "risk_id": "RSK-01",
                "domain": "Venue Capacity Mismatch",
                "severity": "Critical",
                "risk_score": 25,
            },
        },
        "output_format": "JSON: { overall_readiness_score, risk_register[] }",
    },
    {
        "id": "step5_synthesis",
        "step": 5,
        "title": "Executive Brief, Stakeholder Emails & CO5 Guardrails",
        "syllabus_tag": "Unit 3 & 5 (CO3/CO5): Professional Comms & Responsible AI",
        "role": "Faculty Advisor & Responsible AI Reviewer",
        "context_template": (
            "Synthesize Steps 1-4 for '{event_name}' ({event_date}, {venue}) into an executive summary, "
            "4 tailored stakeholder emails, and a CO5 Responsible AI verification checklist."
        ),
        "task": (
            "Generate ready-to-send templates (Speaker Invite, HOD/Estate Permission, Volunteer Roster Notice, "
            "Student Promo Post) plus human sign-off gates and student PII privacy controls."
        ),
        "constraints": [
            "Use explicit [PLACEHOLDER] tags for unverified names/links/phones — zero invented PII.",
            "Enforce minimal student registration data collection and 30-day post-event purge rule.",
            "Include 3 mandatory human approval gates before launch and closure.",
        ],
        "few_shot_example": {
            "input": "Speaker Invite for Technical Symposium",
            "output": {
                "audience": "Guest Speaker",
                "subject": "Invitation to Speak at [EVENT_NAME] — [DEPARTMENT_NAME]",
            },
        },
        "output_format": "JSON: { executive_summary, stakeholder_communications[], responsible_ai_checklist[], human_signoff_gates[] }",
    },
]


SINGLE_PROMPT_BASELINE = (
    'Role: Event Planner. Task: Plan "{event_name}" on {event_date} for {audience_size} students at {venue} '
    "with budget INR {budget}. Objectives: {objectives}. Include tasks, budget, schedule, and risks."
)


def render_prompt_text(spec: Dict[str, Any], params: Dict[str, Any]) -> str:
    """Format a structured 6-part prompt string from spec + runtime context."""
    ctx = spec["context_template"].format(**params)
    constraints = "\n".join(f"  - {c.format(**params)}" for c in spec["constraints"])
    ex = json.dumps(spec["few_shot_example"], indent=2)
    return (
        f"STEP {spec['step']}: {spec['title']}\n"
        f"Syllabus Alignment: {spec['syllabus_tag']}\n\n"
        f"[1. ROLE]\n{spec['role']}\n\n"
        f"[2. CONTEXT]\n{ctx}\n\n"
        f"[3. TASK]\n{spec['task']}\n\n"
        f"[4. CONSTRAINTS]\n{constraints}\n\n"
        f"[5. FEW-SHOT EXAMPLE]\n{ex}\n\n"
        f"[6. OUTPUT FORMAT]\n{spec['output_format']}"
    )
