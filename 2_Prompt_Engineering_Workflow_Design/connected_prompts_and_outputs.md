# 5 Connected Prompts & Chained Outputs (Unit 2 — CO2)

**Baseline Event:** TechNova Annual Symposium 2026 (2026-12-28, Main Auditorium, 300 attendees, INR 85,000)

## Step 1: Task Decomposition & Workstream Planning
**Syllabus:** Unit 2 (CO2): Task Decomposition | **Mode:** `local_chain_engine`

### Prompt Template (Role, Context, Task, Constraints, Example, Output Format)
```text
STEP 1: Task Decomposition & Workstream Planning
Syllabus Alignment: Unit 2 (CO2): Task Decomposition

[1. ROLE]
Senior College Event Operations Lead

[2. CONTEXT]
Organizing 'TechNova Annual Symposium 2026' on 2026-12-28 at 'Main Auditorium' for 300 attendees. Approved budget: INR 85000. Volunteers available: 18. Tracks: 1. Objectives: Host 2 industry AI keynotes, a hands-on prompt engineering lab, and a student project expo.

[3. TASK]
Break the event into non-overlapping actionable tasks across 6 mandatory college workstreams: Registrations, Venue Arrangements, Speakers, Volunteers, Promotional Activities, and Technical & Logistics.

[4. CONSTRAINTS]
  - Minimum 3 tasks per workstream with concrete deliverables and estimated effort hours.
  - Do not fabricate real speaker names, phone numbers, or room approvals.
  - Log any missing or ambiguous input data in 'assumptions_and_gaps'.

[5. FEW-SHOT EXAMPLE]
{
  "input": "Cloud Bootcamp | 150 attendees | Seminar Hall A",
  "output": {
    "task_id": "REG-01",
    "workstream": "Registrations",
    "title": "Launch Registration Form with Roll-Number Validation",
    "deliverable": "Live registration form + waitlist cap",
    "estimated_hours": 4
  }
}

[6. OUTPUT FORMAT]
JSON: { event_summary, workstreams[], tasks[], assumptions_and_gaps[] }
```
### JSON Output
```json
{
  "event_summary": {
    "event_name": "TechNova Annual Symposium 2026",
    "event_date": "2026-12-28",
    "venue": "Main Auditorium",
    "audience_size": 300,
    "budget_inr": 85000,
    "tracks": 1,
    "total_tasks": 18
  },
  "workstreams": [
    "Registrations",
    "Venue Arrangements",
    "Speakers",
    "Volunteers",
    "Promotional Activities",
    "Technical & Logistics"
  ],
  "tasks": [
    {
      "task_id": "REG-01",
      "workstream": "Registrations",
      "title": "Configure Registration Portal & QR Cap (400)",
      "deliverable": "Live registration form + waitlist",
      "owner_role": "Registration Lead",
      "estimated_hours": 4,
      "t_minus_days": 15,
      "priority": "Critical"
    },
    {
      "task_id": "REG-02",
      "workstream": "Registrations",
      "title": "Automate QR Pass Confirmation & T-24h Reminder",
      "deliverable": "Auto-email QR pass pipeline",
      "owner_role": "Registration Lead",
      "estimated_hours": 3,
      "t_minus_days": 9,
      "priority": "High"
    },
    {
      "task_id": "REG-03",
      "workstream": "Registrations",
      "title": "Set Up QR Check-In Counters & E-Certificate Merge",
      "deliverable": "3 check-in desks + cert template",
      "owner_role": "Registration Team",
      "estimated_hours": 4,
      "t_minus_days": 2,
      "priority": "High"
    },
    {
      "task_id": "VEN-01",
      "workstream": "Venue Arrangements",
      "title": "Secure HOD & Estate Booking NOC for Main Auditorium",
      "deliverable": "Signed Venue & Power NOC",
      "owner_role": "Venue Coordinator",
      "estimated_hours": 3,
      "t_minus_days": 16,
      "priority": "Critical"
    },
    {
      "task_id": "VEN-02",
      "workstream": "Venue Arrangements",
      "title": "Prepare Seating Plan, Exits & Accessibility Layout",
      "deliverable": "Floor plan + directional signage",
      "owner_role": "Venue Coordinator",
      "estimated_hours": 4,
      "t_minus_days": 5,
      "priority": "High"
    },
    {
      "task_id": "VEN-03",
      "workstream": "Venue Arrangements",
      "title": "Run AV, Mic, Projector & Wi-Fi Load Dry-Run",
      "deliverable": "Signed AV pre-flight checklist",
      "owner_role": "Tech & Venue Lead",
      "estimated_hours": 3,
      "t_minus_days": 1,
      "priority": "Critical"
    },
    {
      "task_id": "SPK-01",
      "workstream": "Speakers",
      "title": "Confirm 2 Speakers/Mentors & Send Formal Invites",
      "deliverable": "Speaker confirmations + bios",
      "owner_role": "Program & Speaker Lead",
      "estimated_hours": 5,
      "t_minus_days": 14,
      "priority": "Critical"
    },
    {
      "task_id": "SPK-02",
      "workstream": "Speakers",
      "title": "Collect Presentation Decks & Prep Faculty Backup Talk",
      "deliverable": "Verified slides + backup speaker",
      "owner_role": "Program & Speaker Lead",
      "estimated_hours": 4,
      "t_minus_days": 3,
      "priority": "High"
    },
    {
      "task_id": "SPK-03",
      "workstream": "Speakers",
      "title": "Arrange Speaker Escort, Hospitality & Mementos",
      "deliverable": "Hospitality sheet + mementos",
      "owner_role": "Hospitality Lead",
      "estimated_hours": 3,
      "t_minus_days": 2,
      "priority": "Medium"
    },
    {
      "task_id": "VOL-01",
      "workstream": "Volunteers",
      "title": "Recruit & Roster 18 Volunteers Across 6 Teams",
      "deliverable": "Shift matrix + phone directory",
      "owner_role": "Volunteer Coordinator",
      "estimated_hours": 4,
      "t_minus_days": 12,
      "priority": "High"
    },
    {
      "task_id": "VOL-02",
      "workstream": "Volunteers",
      "title": "Conduct Mandatory Pre-Event Briefing & Dry Run",
      "deliverable": "Briefing attendance + escalation sheet",
      "owner_role": "Volunteer Coordinator",
      "estimated_hours": 2,
      "t_minus_days": 1,
      "priority": "Critical"
    },
    {
      "task_id": "VOL-03",
      "workstream": "Volunteers",
      "title": "Launch Live Ops Channel & Day-Of Checkpoints",
      "deliverable": "Ops group + duty cards",
      "owner_role": "Student General Secretary",
      "estimated_hours": 2,
      "t_minus_days": 4,
      "priority": "Medium"
    },
    {
      "task_id": "PRM-01",
      "workstream": "Promotional Activities",
      "title": "Create Digital Poster Kit, Promo Reel & Dept Notice",
      "deliverable": "Poster pack + QR campaign",
      "owner_role": "Design & Media Lead",
      "estimated_hours": 5,
      "t_minus_days": 14,
      "priority": "High"
    },
    {
      "task_id": "PRM-02",
      "workstream": "Promotional Activities",
      "title": "Execute Classroom Pitches & Club Cross-Promotion",
      "deliverable": "Outreach tracker",
      "owner_role": "Outreach Coordinator",
      "estimated_hours": 4,
      "t_minus_days": 10,
      "priority": "High"
    },
    {
      "task_id": "PRM-03",
      "workstream": "Promotional Activities",
      "title": "Publish Event Photos & Post-Event Impact Summary",
      "deliverable": "Media folder + newsletter brief",
      "owner_role": "Design & Media Lead",
      "estimated_hours": 4,
      "t_minus_days": -2,
      "priority": "Medium"
    },
    {
      "task_id": "LOG-01",
      "workstream": "Technical & Logistics",
      "title": "Procure Water, Refreshment Kits & First-Aid Box",
      "deliverable": "Vendor PO + inventory sheet",
      "owner_role": "Logistics Lead",
      "estimated_hours": 4,
      "t_minus_days": 6,
      "priority": "High"
    },
    {
      "task_id": "LOG-02",
      "workstream": "Technical & Logistics",
      "title": "Configure QR Feedback Form & Auto-Certificate Trigger",
      "deliverable": "Feedback QR + automation hook",
      "owner_role": "Automation Lead",
      "estimated_hours": 3,
      "t_minus_days": 3,
      "priority": "High"
    },
    {
      "task_id": "LOG-03",
      "workstream": "Technical & Logistics",
      "title": "Reconcile Bills & Submit Final Audit Report",
      "deliverable": "Signed financial closure",
      "owner_role": "Finance Lead",
      "estimated_hours": 3,
      "t_minus_days": -2,
      "priority": "High"
    }
  ],
  "assumptions_and_gaps": []
}
```

## Step 2: Resource Allocation & Budget Optimization
**Syllabus:** Unit 2 & 4 (CO2/CO4): Chained Constraint Math | **Mode:** `local_chain_engine`

### Prompt Template (Role, Context, Task, Constraints, Example, Output Format)
```text
STEP 2: Resource Allocation & Budget Optimization
Syllabus Alignment: Unit 2 & 4 (CO2/CO4): Chained Constraint Math

[1. ROLE]
College Finance & Resource Allocation Coordinator

[2. CONTEXT]
Using 18 tasks from Step 1 for 'TechNova Annual Symposium 2026', distribute INR 85000 and 18 volunteers across all 6 workstreams for 300 attendees at 'Main Auditorium' (capacity: 400).

[3. TASK]
Produce an itemized budget split, assign volunteer counts per workstream, and detect any budget shortfalls, venue capacity mismatches, or staffing bottlenecks.

[4. CONSTRAINTS]
  - Total allocated budget MUST be <= INR 85000 (no overruns).
  - Activate Micro-Budget Frugal Mode if total budget <= INR 15,000 or per-head < INR 90.
  - Trigger CONF-CAP-01 if audience_size > venue_capacity; trigger CONF-VOL-02 if audience/volunteers > 25.

[5. FEW-SHOT EXAMPLE]
{
  "input": "Audience: 450 | Venue: Seminar Hall (cap 200) | Volunteers: 6",
  "output": {
    "resource_conflicts": [
      {
        "conflict_id": "CONF-CAP-01",
        "severity": "Critical",
        "type": "Venue Capacity Mismatch"
      }
    ]
  }
}

[6. OUTPUT FORMAT]
JSON: { budget_mode, total_budget, total_allocated, contingency_reserve, budget_breakdown[], volunteer_allocation[], resource_conflicts[] }
```
### Chained Upstream Context
```json
{
  "tasks_count": 18,
  "workstreams": [
    "Registrations",
    "Venue Arrangements",
    "Speakers",
    "Volunteers",
    "Promotional Activities",
    "Technical & Logistics"
  ]
}
```
### JSON Output
```json
{
  "budget_mode": "Standard Balanced Departmental Mode",
  "total_budget": 85000,
  "total_allocated": 85000,
  "per_attendee_budget_inr": 283.33,
  "contingency_reserve": 6800,
  "venue_capacity_used": 400,
  "budget_breakdown": [
    {
      "category": "Registrations",
      "percentage": 6.0,
      "allocated_inr": 5100,
      "strategy": "QR check-in + speaker badges + automated e-certificates."
    },
    {
      "category": "Venue Arrangements",
      "percentage": 14.0,
      "allocated_inr": 11900,
      "strategy": "Stage banner, mic/projector calibration & campus seating."
    },
    {
      "category": "Speakers",
      "percentage": 22.0,
      "allocated_inr": 18700,
      "strategy": "Guest travel reimbursement, mementos & refreshments."
    },
    {
      "category": "Volunteers",
      "percentage": 10.0,
      "allocated_inr": 8500,
      "strategy": "Volunteer meal boxes & ID ribbons."
    },
    {
      "category": "Promotional Activities",
      "percentage": 8.0,
      "allocated_inr": 6800,
      "strategy": "Digital campaign + 2 departmental notice posters."
    },
    {
      "category": "Technical & Logistics",
      "percentage": 32.0,
      "allocated_inr": 27200,
      "strategy": "Attendee tea/snacks, stationery & winner trophies."
    },
    {
      "category": "Contingency Reserve",
      "percentage": 8.0,
      "allocated_inr": 6800,
      "strategy": "8% emergency buffer."
    }
  ],
  "volunteer_allocation": [
    {
      "workstream": "Registrations",
      "assigned_volunteers": 4
    },
    {
      "workstream": "Venue Arrangements",
      "assigned_volunteers": 3
    },
    {
      "workstream": "Speakers",
      "assigned_volunteers": 2
    },
    {
      "workstream": "Volunteers",
      "assigned_volunteers": 3
    },
    {
      "workstream": "Promotional Activities",
      "assigned_volunteers": 3
    },
    {
      "workstream": "Technical & Logistics",
      "assigned_volunteers": 3
    }
  ],
  "resource_conflicts": []
}
```

## Step 3: Milestone Scheduling & Event-Day Timeline
**Syllabus:** Unit 2 & 4 (CO2/CO4): Backward Scheduling & Triggers | **Mode:** `local_chain_engine`

### Prompt Template (Role, Context, Task, Constraints, Example, Output Format)
```text
STEP 3: Milestone Scheduling & Event-Day Timeline
Syllabus Alignment: Unit 2 & 4 (CO2/CO4): Backward Scheduling & Triggers

[1. ROLE]
Academic Critical-Path Scheduler

[2. CONTEXT]
Event 'TechNova Annual Symposium 2026' is on 2026-12-28 (17 days from 2026-12-09). Chaining 18 tasks from Step 1 and 0 conflict alerts from Step 2.

[3. TASK]
Assign backward T-minus deadlines (YYYY-MM-DD) for all tasks, define milestone gates, generate an event-day Run-of-Show, and attach automated reminder rules to every task.

[4. CONSTRAINTS]
  - All pre-event deadlines must be >= 2026-12-09 and <= 2026-12-28.
  - If days_until_event < 10, activate Compressed Sprint Schedule and compress T-minus dates proportionally.
  - Every task must carry an automation_trigger rule specifying reminder timing and escalation owner.

[5. FEW-SHOT EXAMPLE]
{
  "input": "Event: 2026-12-26 | Reference: 2026-12-09 (17 days)",
  "output": {
    "task_id": "VEN-01",
    "t_minus": "T-16d",
    "deadline_date": "2026-12-10",
    "automation_trigger": "Remind Venue Coordinator 48h prior; escalate to Faculty Advisor if overdue."
  }
}

[6. OUTPUT FORMAT]
JSON: { schedule_mode, days_until_event, scheduled_tasks[], milestones[], run_of_show[] }
```
### Chained Upstream Context
```json
{
  "tasks_count": 18,
  "conflicts": []
}
```
### JSON Output
```json
{
  "schedule_mode": "Standard Backward Schedule (19 days runway)",
  "days_until_event": 19,
  "scheduled_tasks": [
    {
      "task_id": "VEN-01",
      "workstream": "Venue Arrangements",
      "title": "Secure HOD & Estate Booking NOC for Main Auditorium",
      "deliverable": "Signed Venue & Power NOC",
      "owner_role": "Venue Coordinator",
      "priority": "Critical",
      "phase": "Pre-Event",
      "t_minus_label": "T-16d",
      "deadline_date": "2026-12-12",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Venue Coordinator 48h prior (2026-12-12); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "REG-01",
      "workstream": "Registrations",
      "title": "Configure Registration Portal & QR Cap (400)",
      "deliverable": "Live registration form + waitlist",
      "owner_role": "Registration Lead",
      "priority": "Critical",
      "phase": "Pre-Event",
      "t_minus_label": "T-15d",
      "deadline_date": "2026-12-13",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Registration Lead 48h prior (2026-12-13); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "SPK-01",
      "workstream": "Speakers",
      "title": "Confirm 2 Speakers/Mentors & Send Formal Invites",
      "deliverable": "Speaker confirmations + bios",
      "owner_role": "Program & Speaker Lead",
      "priority": "Critical",
      "phase": "Pre-Event",
      "t_minus_label": "T-14d",
      "deadline_date": "2026-12-14",
      "estimated_hours": 5,
      "status": "Pending",
      "automation_trigger": "Notify Program & Speaker Lead 48h prior (2026-12-14); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "PRM-01",
      "workstream": "Promotional Activities",
      "title": "Create Digital Poster Kit, Promo Reel & Dept Notice",
      "deliverable": "Poster pack + QR campaign",
      "owner_role": "Design & Media Lead",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-14d",
      "deadline_date": "2026-12-14",
      "estimated_hours": 5,
      "status": "Pending",
      "automation_trigger": "Notify Design & Media Lead 48h prior (2026-12-14); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "VOL-01",
      "workstream": "Volunteers",
      "title": "Recruit & Roster 18 Volunteers Across 6 Teams",
      "deliverable": "Shift matrix + phone directory",
      "owner_role": "Volunteer Coordinator",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-12d",
      "deadline_date": "2026-12-16",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Volunteer Coordinator 48h prior (2026-12-16); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "PRM-02",
      "workstream": "Promotional Activities",
      "title": "Execute Classroom Pitches & Club Cross-Promotion",
      "deliverable": "Outreach tracker",
      "owner_role": "Outreach Coordinator",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-10d",
      "deadline_date": "2026-12-18",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Outreach Coordinator 48h prior (2026-12-18); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "REG-02",
      "workstream": "Registrations",
      "title": "Automate QR Pass Confirmation & T-24h Reminder",
      "deliverable": "Auto-email QR pass pipeline",
      "owner_role": "Registration Lead",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-9d",
      "deadline_date": "2026-12-19",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Registration Lead 48h prior (2026-12-19); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "LOG-01",
      "workstream": "Technical & Logistics",
      "title": "Procure Water, Refreshment Kits & First-Aid Box",
      "deliverable": "Vendor PO + inventory sheet",
      "owner_role": "Logistics Lead",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-6d",
      "deadline_date": "2026-12-22",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Logistics Lead 48h prior (2026-12-22); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "VEN-02",
      "workstream": "Venue Arrangements",
      "title": "Prepare Seating Plan, Exits & Accessibility Layout",
      "deliverable": "Floor plan + directional signage",
      "owner_role": "Venue Coordinator",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-5d",
      "deadline_date": "2026-12-23",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Venue Coordinator 48h prior (2026-12-23); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "VOL-03",
      "workstream": "Volunteers",
      "title": "Launch Live Ops Channel & Day-Of Checkpoints",
      "deliverable": "Ops group + duty cards",
      "owner_role": "Student General Secretary",
      "priority": "Medium",
      "phase": "Pre-Event",
      "t_minus_label": "T-4d",
      "deadline_date": "2026-12-24",
      "estimated_hours": 2,
      "status": "Pending",
      "automation_trigger": "Notify Student General Secretary 48h prior (2026-12-24); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "SPK-02",
      "workstream": "Speakers",
      "title": "Collect Presentation Decks & Prep Faculty Backup Talk",
      "deliverable": "Verified slides + backup speaker",
      "owner_role": "Program & Speaker Lead",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-3d",
      "deadline_date": "2026-12-25",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Program & Speaker Lead 48h prior (2026-12-25); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "LOG-02",
      "workstream": "Technical & Logistics",
      "title": "Configure QR Feedback Form & Auto-Certificate Trigger",
      "deliverable": "Feedback QR + automation hook",
      "owner_role": "Automation Lead",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-3d",
      "deadline_date": "2026-12-25",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Automation Lead 48h prior (2026-12-25); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "REG-03",
      "workstream": "Registrations",
      "title": "Set Up QR Check-In Counters & E-Certificate Merge",
      "deliverable": "3 check-in desks + cert template",
      "owner_role": "Registration Team",
      "priority": "High",
      "phase": "Pre-Event",
      "t_minus_label": "T-2d",
      "deadline_date": "2026-12-26",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Registration Team 48h prior (2026-12-26); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "SPK-03",
      "workstream": "Speakers",
      "title": "Arrange Speaker Escort, Hospitality & Mementos",
      "deliverable": "Hospitality sheet + mementos",
      "owner_role": "Hospitality Lead",
      "priority": "Medium",
      "phase": "Pre-Event",
      "t_minus_label": "T-2d",
      "deadline_date": "2026-12-26",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Hospitality Lead 48h prior (2026-12-26); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "VEN-03",
      "workstream": "Venue Arrangements",
      "title": "Run AV, Mic, Projector & Wi-Fi Load Dry-Run",
      "deliverable": "Signed AV pre-flight checklist",
      "owner_role": "Tech & Venue Lead",
      "priority": "Critical",
      "phase": "Pre-Event",
      "t_minus_label": "T-1d",
      "deadline_date": "2026-12-27",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Tech & Venue Lead 48h prior (2026-12-27); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "VOL-02",
      "workstream": "Volunteers",
      "title": "Conduct Mandatory Pre-Event Briefing & Dry Run",
      "deliverable": "Briefing attendance + escalation sheet",
      "owner_role": "Volunteer Coordinator",
      "priority": "Critical",
      "phase": "Pre-Event",
      "t_minus_label": "T-1d",
      "deadline_date": "2026-12-27",
      "estimated_hours": 2,
      "status": "Pending",
      "automation_trigger": "Notify Volunteer Coordinator 48h prior (2026-12-27); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "PRM-03",
      "workstream": "Promotional Activities",
      "title": "Publish Event Photos & Post-Event Impact Summary",
      "deliverable": "Media folder + newsletter brief",
      "owner_role": "Design & Media Lead",
      "priority": "Medium",
      "phase": "Post-Event",
      "t_minus_label": "T+2d",
      "deadline_date": "2026-12-30",
      "estimated_hours": 4,
      "status": "Pending",
      "automation_trigger": "Notify Design & Media Lead 48h prior (2026-12-30); escalate to Faculty Advisor if overdue."
    },
    {
      "task_id": "LOG-03",
      "workstream": "Technical & Logistics",
      "title": "Reconcile Bills & Submit Final Audit Report",
      "deliverable": "Signed financial closure",
      "owner_role": "Finance Lead",
      "priority": "High",
      "phase": "Post-Event",
      "t_minus_label": "T+2d",
      "deadline_date": "2026-12-30",
      "estimated_hours": 3,
      "status": "Pending",
      "automation_trigger": "Notify Finance Lead 48h prior (2026-12-30); escalate to Faculty Advisor if overdue."
    }
  ],
  "milestones": [
    {
      "milestone": "Venue NOC & Core Team Locked",
      "target_date": "2026-12-13",
      "gate": "Signed venue NOC + volunteer roster"
    },
    {
      "milestone": "Registrations & Speakers Live",
      "target_date": "2026-12-17",
      "gate": "QR form active + speaker confirmation"
    },
    {
      "milestone": "AV Dry-Run & Volunteer Briefing",
      "target_date": "2026-12-27",
      "gate": "AV tested + slides archived"
    },
    {
      "milestone": "Event Execution Day",
      "target_date": "2026-12-28",
      "gate": "Run-of-show + QR attendance"
    },
    {
      "milestone": "E-Certificates & Bill Closure",
      "target_date": "2026-12-30",
      "gate": "100% certs sent + bills settled"
    }
  ],
  "run_of_show": [
    {
      "time": "08:30 - 09:30",
      "session": "Volunteer Setup, AV Final Test & Registration Check-In",
      "owner": "Venue & Registration Leads",
      "location": "Main Auditorium"
    },
    {
      "time": "09:30 - 10:00",
      "session": "Inauguration & Objectives Briefing",
      "owner": "Faculty Advisor & Host",
      "location": "Main Auditorium"
    },
    {
      "time": "10:00 - 11:15",
      "session": "Keynote Session: TechNova Annual Symposium 2026",
      "owner": "[SPEAKER_1]",
      "location": "Main Auditorium"
    },
    {
      "time": "11:15 - 11:30",
      "session": "Networking Break & Lab Check",
      "owner": "Hospitality Team",
      "location": "Lobby"
    },
    {
      "time": "11:30 - 13:15",
      "session": "Main Technical Workshop / Track (1 Track(s))",
      "owner": "Mentors & Track Leads",
      "location": "Main Auditorium"
    },
    {
      "time": "13:15 - 14:00",
      "session": "Refreshments / Lunch Break",
      "owner": "Logistics Lead",
      "location": "Courtyard"
    },
    {
      "time": "14:00 - 15:45",
      "session": "Hands-On Demo / Evaluation & Panel Q&A",
      "owner": "Jury & Speakers",
      "location": "Main Auditorium"
    },
    {
      "time": "15:45 - 16:30",
      "session": "Valedictory, Feedback QR Scan & Vote of Thanks",
      "owner": "Organizing Chair",
      "location": "Main Auditorium"
    }
  ]
}
```

## Step 4: Risk Identification & Conflict Mitigation
**Syllabus:** Unit 5 (CO5): Reliability & Failure-Mode Audit | **Mode:** `local_chain_engine`

### Prompt Template (Role, Context, Task, Constraints, Example, Output Format)
```text
STEP 4: Risk Identification & Conflict Mitigation
Syllabus Alignment: Unit 5 (CO5): Reliability & Failure-Mode Audit

[1. ROLE]
Campus Risk & Operations Auditor

[2. CONTEXT]
Audit Steps 1-3 for 'TechNova Annual Symposium 2026' (Audience: 300, Budget: INR 85000, Days left: 19, Conflicts detected: 0).

[3. TASK]
Build a scored Risk Register (Likelihood x Impact) covering Budget, Venue/Capacity, Volunteers, Speakers/Schedule, and Tech/Safety, with concrete preventive actions and day-of contingencies.

[4. CONSTRAINTS]
  - Every conflict from Step 2 must appear as a High or Critical risk with an actionable fix.
  - Cover at least 5 distinct operational risk domains.
  - Specify a clear owner and day-of fallback action for each risk.

[5. FEW-SHOT EXAMPLE]
{
  "input": "Conflict: 450 attendees in 200-seat hall",
  "output": {
    "risk_id": "RSK-01",
    "domain": "Venue Capacity Mismatch",
    "severity": "Critical",
    "risk_score": 25
  }
}

[6. OUTPUT FORMAT]
JSON: { overall_readiness_score, risk_register[] }
```
### Chained Upstream Context
```json
{
  "budget_mode": "Standard Balanced Departmental Mode",
  "conflicts": [],
  "schedule_mode": "Standard Backward Schedule (19 days runway)"
}
```
### JSON Output
```json
{
  "overall_readiness_score": 95,
  "conflict_count": 0,
  "risk_register": [
    {
      "risk_id": "RSK-02",
      "domain": "Tech/Safety",
      "likelihood": 3,
      "impact": 5,
      "risk_score": 15,
      "severity": "High",
      "description": "AV projector failure, campus Wi-Fi drop, or power trip.",
      "preventive_action": "T-1d load test, UPS backup & offline slide copies.",
      "day_of_contingency": "Switch demo host to mobile hotspot + local backup slides.",
      "owner": "Tech Lead"
    },
    {
      "risk_id": "RSK-01",
      "domain": "Speakers/Schedule",
      "likelihood": 3,
      "impact": 4,
      "risk_score": 12,
      "severity": "High",
      "description": "External speaker delay or last-minute cancellation.",
      "preventive_action": "Confirm 72h & 24h prior; collect slide deck early.",
      "day_of_contingency": "Run pre-prepped internal faculty backup session.",
      "owner": "Program Lead"
    },
    {
      "risk_id": "RSK-03",
      "domain": "Registrations/Crowd",
      "likelihood": 4,
      "impact": 3,
      "risk_score": 12,
      "severity": "Medium",
      "description": "Typical 25% no-show drop or sudden walk-in crowd.",
      "preventive_action": "Automated T-24h RSVP ping + 15% waitlist.",
      "day_of_contingency": "Release unclaimed seats 15m post-start to waitlist.",
      "owner": "Registration Lead"
    },
    {
      "risk_id": "RSK-05",
      "domain": "Volunteers/Staffing",
      "likelihood": 3,
      "impact": 3,
      "risk_score": 9,
      "severity": "Medium",
      "description": "Volunteer timetable/class clashes on event morning.",
      "preventive_action": "Issue official On-Duty (OD) letters 5d early.",
      "day_of_contingency": "Deploy 2 standby floater volunteers to front desk.",
      "owner": "Volunteer Lead"
    },
    {
      "risk_id": "RSK-04",
      "domain": "Budget/Finance",
      "likelihood": 2,
      "impact": 3,
      "risk_score": 6,
      "severity": "Medium",
      "description": "Vendor price escalation exceeding line-item cap.",
      "preventive_action": "Lock written quotes 7d prior; freeze unapproved spends.",
      "day_of_contingency": "Draw from ring-fenced Contingency Reserve.",
      "owner": "Finance Lead"
    }
  ]
}
```

## Step 5: Executive Brief, Stakeholder Emails & CO5 Guardrails
**Syllabus:** Unit 3 & 5 (CO3/CO5): Professional Comms & Responsible AI | **Mode:** `local_chain_engine`

### Prompt Template (Role, Context, Task, Constraints, Example, Output Format)
```text
STEP 5: Executive Brief, Stakeholder Emails & CO5 Guardrails
Syllabus Alignment: Unit 3 & 5 (CO3/CO5): Professional Comms & Responsible AI

[1. ROLE]
Faculty Advisor & Responsible AI Reviewer

[2. CONTEXT]
Synthesize Steps 1-4 for 'TechNova Annual Symposium 2026' (2026-12-28, Main Auditorium) into an executive summary, 4 tailored stakeholder emails, and a CO5 Responsible AI verification checklist.

[3. TASK]
Generate ready-to-send templates (Speaker Invite, HOD/Estate Permission, Volunteer Roster Notice, Student Promo Post) plus human sign-off gates and student PII privacy controls.

[4. CONSTRAINTS]
  - Use explicit [PLACEHOLDER] tags for unverified names/links/phones — zero invented PII.
  - Enforce minimal student registration data collection and 30-day post-event purge rule.
  - Include 3 mandatory human approval gates before launch and closure.

[5. FEW-SHOT EXAMPLE]
{
  "input": "Speaker Invite for Technical Symposium",
  "output": {
    "audience": "Guest Speaker",
    "subject": "Invitation to Speak at [EVENT_NAME] \u2014 [DEPARTMENT_NAME]"
  }
}

[6. OUTPUT FORMAT]
JSON: { executive_summary, stakeholder_communications[], responsible_ai_checklist[], human_signoff_gates[] }
```
### Chained Upstream Context
```json
{
  "readiness": 95,
  "top_risks": [
    "RSK-02",
    "RSK-01",
    "RSK-03"
  ]
}
```
### JSON Output
```json
{
  "executive_summary": "Execution Plan for 'TechNova Annual Symposium 2026' (2026-12-28 at Main Auditorium) decomposes operations into 18 tasks across 6 college teams for 300 attendees within INR 85,000 (Standard Balanced Departmental Mode). Timeline: Standard Backward Schedule (19 days runway). Flagged 0 conflict(s); readiness score: 95/100.",
  "stakeholder_communications": [
    {
      "audience": "Guest Speaker",
      "channel": "Formal Email",
      "subject": "Invitation to Speak at TechNova Annual Symposium 2026 \u2014 [DEPARTMENT_NAME]",
      "body": "Dear [SPEAKER_NAME],\n\nWe invite you to deliver a keynote/session at 'TechNova Annual Symposium 2026' on 2026-12-28 at Main Auditorium (300 students).\nObjectives: Host 2 industry AI keynotes, a hands-on prompt engineering lab, and a student project expo.\nProposed Slot: [SESSION_TIME]. Kindly confirm by [CONFIRMATION_DATE].\n\nRegards,\n[FACULTY_COORDINATOR_NAME]"
    },
    {
      "audience": "HOD & Estate Office",
      "channel": "Approval Memo",
      "subject": "Venue & Budget Permission: TechNova Annual Symposium 2026 (2026-12-28)",
      "body": "Respected Sir/Madam,\n\nWe seek approval for 'TechNova Annual Symposium 2026' on 2026-12-28 at Main Auditorium for 300 participants (Budget: INR 85,000, Standard Balanced Departmental Mode).\nResource conflicts flagged: 0. Attached: full task & risk plan.\n\nSubmitted by [STUDENT_LEAD] | Endorsed by [FACULTY_COORDINATOR_NAME]"
    },
    {
      "audience": "Student Volunteers",
      "channel": "Briefing Notice",
      "subject": "Volunteer Roster & Briefing \u2014 TechNova Annual Symposium 2026",
      "body": "Hi Team (18 Volunteers),\n\nDuty assignments across all 6 teams are live. Mandatory briefing on 2026-12-27 at 16:00 in Main Auditorium.\nReport at 08:15 sharp on event day. Ops Contact: [VOLUNTEER_LEAD_PHONE]."
    },
    {
      "audience": "Students & Attendees",
      "channel": "Promo Blast",
      "subject": "Registrations Open: TechNova Annual Symposium 2026 | 2026-12-28",
      "body": "Join 'TechNova Annual Symposium 2026' on 2026-12-28 at Main Auditorium! Seats capped at 400.\nHighlights: Host 2 industry AI keynotes, a hands-on prompt engineering lab, and a student project expo.\nVerified attendees receive e-certificates. Register: [REGISTRATION_LINK]"
    }
  ],
  "responsible_ai_checklist": [
    {
      "dimension": "Hallucination Guardrail",
      "status": "Verified",
      "check": "All unverified names, phones, and links use explicit [PLACEHOLDER] tags."
    },
    {
      "dimension": "Arithmetic Integrity",
      "status": "Passed",
      "check": "Total allocated (INR 85,000) <= budget cap (INR 85,000)."
    },
    {
      "dimension": "Student Data Privacy",
      "status": "Policy Applied",
      "check": "Registration collects only Name, Roll No, Dept, College Email; auto-purge raw CSV 30d post-event."
    },
    {
      "dimension": "Accessibility & Fairness",
      "status": "Policy Applied",
      "check": "Wheelchair seating, clear signage, and unbiased competition rubric included."
    }
  ],
  "human_signoff_gates": [
    "Gate 1: Faculty Coordinator approves budget & signed Estate Venue NOC before promo launch.",
    "Gate 2: Program Lead verifies confirmed speaker bios & slides 48h pre-event.",
    "Gate 3: Finance Lead reconciles actual receipts against planned INR allocation within 48h post-event."
  ]
}
```
