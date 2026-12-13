"""
AI Prompt-Chain Execution Engine (Offline Deterministic + Live OpenAI/Gemini API).
"""

import json
import math
import urllib.request
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

from .prompt_chain import PROMPT_CHAIN_SPECS, render_prompt_text


DEFAULT_REFERENCE_DATE = "2026-12-09"

VENUE_CAPACITIES = {
    "main auditorium": 400,
    "auditorium": 400,
    "seminar hall": 200,
    "computer lab block b": 120,
    "computer lab": 100,
    "main ground + 3 seminar halls": 1000,
    "main ground": 900,
    "conference room": 60,
}


def resolve_venue_capacity(venue: str, explicit: Optional[int] = None) -> int:
    if explicit and int(explicit) > 0:
        return int(explicit)
    vl = (venue or "").lower()
    for name, cap in VENUE_CAPACITIES.items():
        if name in vl:
            return cap
    return 250


def parse_iso_date(date_str: str, fallback_days: int = 21) -> datetime:
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(date_str).strip(), fmt)
        except Exception:
            continue
    return datetime.strptime(DEFAULT_REFERENCE_DATE, "%Y-%m-%d") + timedelta(days=fallback_days)


def call_live_llm(provider: str, api_key: str, prompt_text: str) -> Dict[str, Any]:
    if provider == "openai":
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps({
                "model": "gpt-4o-mini",
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": "Return strict JSON matching the requested schema."},
                    {"role": "user", "content": prompt_text},
                ],
                "temperature": 0.25,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(json.loads(resp.read())["choices"][0]["message"]["content"])

    if provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps({
                "contents": [{"parts": [{"text": prompt_text + "\nReturn JSON only."}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.25},
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(json.loads(resp.read())["candidates"][0]["content"]["parts"][0]["text"])

    raise ValueError(f"Unsupported provider: {provider}")


class LocalChainEngine:
    """Deterministic prompt-chain simulator executing each step with full constraint math."""

    def run_step(self, step_id: str, ctx: Dict[str, Any]) -> Dict[str, Any]:
        handlers = {
            "step1_planning": self._step1,
            "step2_resources": self._step2,
            "step3_scheduling": self._step3,
            "step4_risks": self._step4,
            "step5_synthesis": self._step5,
        }
        return handlers[step_id](ctx)

    def _step1(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        ev = ctx["event_name"]
        audience = ctx["audience_size"]
        budget = ctx["budget"]
        venue = ctx["venue"]
        vols = ctx["volunteer_count"]
        tracks = ctx["tracks"]
        obj = ctx["objectives"]

        assumptions = []
        if not ctx.get("venue_capacity"):
            assumptions.append(f"Estimated capacity of '{venue}' at {ctx['venue_capacity_resolved']} seats; verify with Estate Office.")
        if budget / max(audience, 1) < 100:
            assumptions.append(f"Low per-attendee budget (INR {budget/max(audience,1):.2f}); assuming digital-first assets.")

        tasks = [
            {"task_id": "REG-01", "workstream": "Registrations", "title": f"Configure Registration Portal & QR Cap ({ctx['venue_capacity_resolved']})", "deliverable": "Live registration form + waitlist", "owner_role": "Registration Lead", "estimated_hours": 4, "t_minus_days": 15, "priority": "Critical"},
            {"task_id": "REG-02", "workstream": "Registrations", "title": "Automate QR Pass Confirmation & T-24h Reminder", "deliverable": "Auto-email QR pass pipeline", "owner_role": "Registration Lead", "estimated_hours": 3, "t_minus_days": 9, "priority": "High"},
            {"task_id": "REG-03", "workstream": "Registrations", "title": "Set Up QR Check-In Counters & E-Certificate Merge", "deliverable": f"{max(2, math.ceil(audience/120))} check-in desks + cert template", "owner_role": "Registration Team", "estimated_hours": 4, "t_minus_days": 2, "priority": "High"},

            {"task_id": "VEN-01", "workstream": "Venue Arrangements", "title": f"Secure HOD & Estate Booking NOC for {venue}", "deliverable": "Signed Venue & Power NOC", "owner_role": "Venue Coordinator", "estimated_hours": 3, "t_minus_days": 16, "priority": "Critical"},
            {"task_id": "VEN-02", "workstream": "Venue Arrangements", "title": "Prepare Seating Plan, Exits & Accessibility Layout", "deliverable": "Floor plan + directional signage", "owner_role": "Venue Coordinator", "estimated_hours": 4, "t_minus_days": 5, "priority": "High"},
            {"task_id": "VEN-03", "workstream": "Venue Arrangements", "title": "Run AV, Mic, Projector & Wi-Fi Load Dry-Run", "deliverable": "Signed AV pre-flight checklist", "owner_role": "Tech & Venue Lead", "estimated_hours": 3, "t_minus_days": 1, "priority": "Critical"},

            {"task_id": "SPK-01", "workstream": "Speakers", "title": f"Confirm {max(2, tracks*2)} Speakers/Mentors & Send Formal Invites", "deliverable": "Speaker confirmations + bios", "owner_role": "Program & Speaker Lead", "estimated_hours": 5, "t_minus_days": 14, "priority": "Critical"},
            {"task_id": "SPK-02", "workstream": "Speakers", "title": "Collect Presentation Decks & Prep Faculty Backup Talk", "deliverable": "Verified slides + backup speaker", "owner_role": "Program & Speaker Lead", "estimated_hours": 4, "t_minus_days": 3, "priority": "High"},
            {"task_id": "SPK-03", "workstream": "Speakers", "title": "Arrange Speaker Escort, Hospitality & Mementos", "deliverable": "Hospitality sheet + mementos", "owner_role": "Hospitality Lead", "estimated_hours": 3, "t_minus_days": 2, "priority": "Medium"},

            {"task_id": "VOL-01", "workstream": "Volunteers", "title": f"Recruit & Roster {vols} Volunteers Across 6 Teams", "deliverable": "Shift matrix + phone directory", "owner_role": "Volunteer Coordinator", "estimated_hours": 4, "t_minus_days": 12, "priority": "High"},
            {"task_id": "VOL-02", "workstream": "Volunteers", "title": "Conduct Mandatory Pre-Event Briefing & Dry Run", "deliverable": "Briefing attendance + escalation sheet", "owner_role": "Volunteer Coordinator", "estimated_hours": 2, "t_minus_days": 1, "priority": "Critical"},
            {"task_id": "VOL-03", "workstream": "Volunteers", "title": "Launch Live Ops Channel & Day-Of Checkpoints", "deliverable": "Ops group + duty cards", "owner_role": "Student General Secretary", "estimated_hours": 2, "t_minus_days": 4, "priority": "Medium"},

            {"task_id": "PRM-01", "workstream": "Promotional Activities", "title": "Create Digital Poster Kit, Promo Reel & Dept Notice", "deliverable": "Poster pack + QR campaign", "owner_role": "Design & Media Lead", "estimated_hours": 5, "t_minus_days": 14, "priority": "High"},
            {"task_id": "PRM-02", "workstream": "Promotional Activities", "title": "Execute Classroom Pitches & Club Cross-Promotion", "deliverable": "Outreach tracker", "owner_role": "Outreach Coordinator", "estimated_hours": 4, "t_minus_days": 10, "priority": "High"},
            {"task_id": "PRM-03", "workstream": "Promotional Activities", "title": "Publish Event Photos & Post-Event Impact Summary", "deliverable": "Media folder + newsletter brief", "owner_role": "Design & Media Lead", "estimated_hours": 4, "t_minus_days": -2, "priority": "Medium"},

            {"task_id": "LOG-01", "workstream": "Technical & Logistics", "title": "Procure Water, Refreshment Kits & First-Aid Box", "deliverable": "Vendor PO + inventory sheet", "owner_role": "Logistics Lead", "estimated_hours": 4, "t_minus_days": 6, "priority": "High"},
            {"task_id": "LOG-02", "workstream": "Technical & Logistics", "title": "Configure QR Feedback Form & Auto-Certificate Trigger", "deliverable": "Feedback QR + automation hook", "owner_role": "Automation Lead", "estimated_hours": 3, "t_minus_days": 3, "priority": "High"},
            {"task_id": "LOG-03", "workstream": "Technical & Logistics", "title": "Reconcile Bills & Submit Final Audit Report", "deliverable": "Signed financial closure", "owner_role": "Finance Lead", "estimated_hours": 3, "t_minus_days": -2, "priority": "High"},
        ]

        if tracks > 1 or audience >= 500:
            tasks.append({"task_id": "VEN-04", "workstream": "Venue Arrangements", "title": f"Coordinate {tracks} Parallel Track Rooms & Buffers", "deliverable": "Multi-track room matrix", "owner_role": "Operations Co-Chair", "estimated_hours": 4, "t_minus_days": 7, "priority": "Critical"})
        elif "hackathon" in (ev + " " + obj).lower():
            tasks.append({"task_id": "LOG-04", "workstream": "Technical & Logistics", "title": "Provision Power Strips, Problem Statements & Rubric", "deliverable": "Power map + judging sheet", "owner_role": "Hackathon Tech Lead", "estimated_hours": 5, "t_minus_days": 4, "priority": "Critical"})

        return {
            "event_summary": {"event_name": ev, "event_date": ctx["event_date"], "venue": venue, "audience_size": audience, "budget_inr": budget, "tracks": tracks, "total_tasks": len(tasks)},
            "workstreams": ["Registrations", "Venue Arrangements", "Speakers", "Volunteers", "Promotional Activities", "Technical & Logistics"],
            "tasks": tasks,
            "assumptions_and_gaps": assumptions,
        }

    def _step2(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        budget = int(ctx["budget"])
        audience = int(ctx["audience_size"])
        vols = int(ctx["volunteer_count"])
        cap = int(ctx["venue_capacity_resolved"])
        tracks = int(ctx["tracks"])
        per_head = budget / max(audience, 1)

        if budget <= 15000 or per_head < 90:
            mode = "Micro-Budget Frugal Mode (Digital-First & Zero-Waste)"
            weights = {"Registrations": 0.05, "Venue Arrangements": 0.15, "Speakers": 0.18, "Volunteers": 0.12, "Promotional Activities": 0.05, "Technical & Logistics": 0.40, "Contingency Reserve": 0.05}
            notes = {
                "Registrations": "Free Google Forms + QR check-in + digital certificates (INR 0 print).",
                "Venue Arrangements": "Campus auditorium AV & power only (no external rental).",
                "Speakers": "Alumni/local mentor digital appreciation + modest memento.",
                "Volunteers": "Digital volunteer certificates & basic water/light snacks.",
                "Promotional Activities": "100% digital posters & WhatsApp club outreach (no flex banners).",
                "Technical & Logistics": "Water dispensers, minimal prizes, BYOD participant laptops.",
                "Contingency Reserve": "5% emergency buffer for cables/adapters.",
            }
        elif budget >= 150000 or audience >= 500:
            mode = "Multi-Track Flagship Scale Mode"
            weights = {"Registrations": 0.07, "Venue Arrangements": 0.18, "Speakers": 0.22, "Volunteers": 0.10, "Promotional Activities": 0.10, "Technical & Logistics": 0.25, "Contingency Reserve": 0.08}
            notes = {
                "Registrations": "Printed lanyards, VIP badges & multi-desk QR kiosks.",
                "Venue Arrangements": "Multi-hall AV sync, stage backdrop & backup power.",
                "Speakers": "Keynote travel/honorarium, stage mementos & hospitality.",
                "Volunteers": "Volunteer t-shirts, walkie-talkies & meal boxes.",
                "Promotional Activities": "Campus standees, video reels & inter-college outreach.",
                "Technical & Logistics": "Refreshments, prize pool, photography & medical kit.",
                "Contingency Reserve": "8% reserve for multi-track equipment escalation.",
            }
        else:
            mode = "Standard Balanced Departmental Mode"
            weights = {"Registrations": 0.06, "Venue Arrangements": 0.14, "Speakers": 0.22, "Volunteers": 0.10, "Promotional Activities": 0.08, "Technical & Logistics": 0.32, "Contingency Reserve": 0.08}
            notes = {
                "Registrations": "QR check-in + speaker badges + automated e-certificates.",
                "Venue Arrangements": "Stage banner, mic/projector calibration & campus seating.",
                "Speakers": "Guest travel reimbursement, mementos & refreshments.",
                "Volunteers": "Volunteer meal boxes & ID ribbons.",
                "Promotional Activities": "Digital campaign + 2 departmental notice posters.",
                "Technical & Logistics": "Attendee tea/snacks, stationery & winner trophies.",
                "Contingency Reserve": "8% emergency buffer.",
            }

        breakdown = []
        running = 0
        items = list(weights.items())
        for i, (cat, w) in enumerate(items):
            amt = max(0, budget - running) if i == len(items) - 1 else min(budget - running, int(round((budget * w) / 100.0) * 100))
            running += amt
            breakdown.append({"category": cat, "percentage": round((amt / budget) * 100, 1) if budget > 0 else 0, "allocated_inr": amt, "strategy": notes[cat]})

        ws_list = ["Registrations", "Venue Arrangements", "Speakers", "Volunteers", "Promotional Activities", "Technical & Logistics"]
        ratios = [0.22, 0.15, 0.13, 0.15, 0.15, 0.20]
        vol_alloc = []
        assigned = 0
        for i, ws in enumerate(ws_list):
            cnt = max(0, vols - assigned) if i == len(ws_list) - 1 else min(vols - assigned, max(1, round(vols * ratios[i])) if vols >= len(ws_list) else (1 if i < vols else 0))
            assigned += cnt
            vol_alloc.append({"workstream": ws, "assigned_volunteers": cnt})

        conflicts: List[Dict[str, Any]] = []
        if audience > cap:
            conflicts.append({"conflict_id": "CONF-CAP-01", "type": "Venue Capacity Mismatch", "severity": "Critical", "detail": f"Expected audience ({audience}) exceeds '{ctx['venue']}' capacity ({cap}) by {audience - cap} seats.", "recommended_fix": f"Cap QR registrations at {cap} physical seats and live-stream overflow to an adjacent seminar room."})
        if (audience / max(vols, 1)) > 25 or vols < 6:
            need = max(8, math.ceil(audience / 20))
            conflicts.append({"conflict_id": "CONF-VOL-02", "type": "Volunteer Staffing Shortage", "severity": "High", "detail": f"Only {vols} volunteers for {audience} attendees (ratio 1:{audience/max(vols,1):.1f}; safe limit 1:20).", "recommended_fix": f"Recruit {max(1, need - vols)} more student volunteers (target {need}) or deploy self-service QR check-in."})
        if per_head < 60:
            conflicts.append({"conflict_id": "CONF-BUD-03", "type": "Severe Budget Limitation", "severity": "High", "detail": f"Per-attendee budget is only INR {per_head:.2f} (total INR {budget:,} for {audience} students).", "recommended_fix": "Enforce Micro-Budget Frugal Mode: zero-cost campus venue, digital certificates, BYOD format, and club micro-sponsors."})
        if any(w in (ctx.get("special_notes") or "").lower() for w in ["clash", "overlap", "exam", "conflict", "booking"]):
            conflicts.append({"conflict_id": "CONF-SCH-04", "type": "Operational / Schedule Clash Flagged", "severity": "High", "detail": f"Constraint reported: {ctx['special_notes']}", "recommended_fix": "Confirm alternate slot / written NOC from Timetable & Estate Coordinator before releasing registration."})
        if tracks > 1 and vols < tracks * 4:
            conflicts.append({"conflict_id": "CONF-TRK-05", "type": "Multi-Track Staffing Strain", "severity": "High", "detail": f"{tracks} simultaneous tracks require {tracks * 4}+ volunteers, only {vols} available.", "recommended_fix": "Assign 1 Lead + 2 AV volunteers per track and centralize registration."})

        return {
            "budget_mode": mode,
            "total_budget": budget,
            "total_allocated": running,
            "per_attendee_budget_inr": round(per_head, 2),
            "contingency_reserve": next(b["allocated_inr"] for b in breakdown if b["category"] == "Contingency Reserve"),
            "venue_capacity_used": cap,
            "budget_breakdown": breakdown,
            "volunteer_allocation": vol_alloc,
            "resource_conflicts": conflicts,
        }

    def _step3(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        s1 = ctx["step1_output"]
        ref_dt = parse_iso_date(ctx["reference_date"], 0)
        ev_dt = parse_iso_date(ctx["event_date"], 17)
        days_left = max(1, (ev_dt - ref_dt).days)
        compressed = days_left < 10
        mode = f"Compressed Sprint Schedule ({days_left} days left)" if compressed else f"Standard Backward Schedule ({days_left} days runway)"

        scheduled = []
        for t in s1["tasks"]:
            tm = t["t_minus_days"]
            if tm > 0:
                scaled = max(1, min(days_left, round((tm / 18.0) * days_left))) if compressed else min(days_left, tm)
                due_dt = max(ref_dt, ev_dt - timedelta(days=scaled))
                t_label, phase = f"T-{scaled}d", "Pre-Event"
            else:
                due_dt = ev_dt + timedelta(days=abs(tm))
                t_label, phase = f"T+{abs(tm)}d", "Post-Event"

            scheduled.append({
                "task_id": t["task_id"],
                "workstream": t["workstream"],
                "title": t["title"],
                "deliverable": t["deliverable"],
                "owner_role": t["owner_role"],
                "priority": "Critical" if (compressed and t["priority"] == "High") else t["priority"],
                "phase": phase,
                "t_minus_label": t_label,
                "deadline_date": due_dt.strftime("%Y-%m-%d"),
                "estimated_hours": t["estimated_hours"],
                "status": "Pending",
                "automation_trigger": f"Notify {t['owner_role']} 48h prior ({due_dt.strftime('%Y-%m-%d')}); escalate to Faculty Advisor if overdue.",
            })
        scheduled.sort(key=lambda x: x["deadline_date"])

        milestones = [
            {"milestone": "Venue NOC & Core Team Locked", "target_date": max(ref_dt, ev_dt - timedelta(days=min(days_left, 15 if not compressed else days_left))).strftime("%Y-%m-%d"), "gate": "Signed venue NOC + volunteer roster"},
            {"milestone": "Registrations & Speakers Live", "target_date": max(ref_dt, ev_dt - timedelta(days=min(days_left, 11 if not compressed else max(1, days_left - 1)))).strftime("%Y-%m-%d"), "gate": "QR form active + speaker confirmation"},
            {"milestone": "AV Dry-Run & Volunteer Briefing", "target_date": (ev_dt - timedelta(days=1)).strftime("%Y-%m-%d"), "gate": "AV tested + slides archived"},
            {"milestone": "Event Execution Day", "target_date": ev_dt.strftime("%Y-%m-%d"), "gate": "Run-of-show + QR attendance"},
            {"milestone": "E-Certificates & Bill Closure", "target_date": (ev_dt + timedelta(days=2)).strftime("%Y-%m-%d"), "gate": "100% certs sent + bills settled"},
        ]

        ros = [
            {"time": "08:30 - 09:30", "session": "Volunteer Setup, AV Final Test & Registration Check-In", "owner": "Venue & Registration Leads", "location": ctx["venue"]},
            {"time": "09:30 - 10:00", "session": "Inauguration & Objectives Briefing", "owner": "Faculty Advisor & Host", "location": ctx["venue"]},
            {"time": "10:00 - 11:15", "session": f"Keynote Session: {ctx['event_name']}", "owner": "[SPEAKER_1]", "location": ctx["venue"]},
            {"time": "11:15 - 11:30", "session": "Networking Break & Lab Check", "owner": "Hospitality Team", "location": "Lobby"},
            {"time": "11:30 - 13:15", "session": f"Main Technical Workshop / Track ({ctx['tracks']} Track(s))", "owner": "Mentors & Track Leads", "location": ctx["venue"]},
            {"time": "13:15 - 14:00", "session": "Refreshments / Lunch Break", "owner": "Logistics Lead", "location": "Courtyard"},
            {"time": "14:00 - 15:45", "session": "Hands-On Demo / Evaluation & Panel Q&A", "owner": "Jury & Speakers", "location": ctx["venue"]},
            {"time": "15:45 - 16:30", "session": "Valedictory, Feedback QR Scan & Vote of Thanks", "owner": "Organizing Chair", "location": ctx["venue"]},
        ]
        return {"schedule_mode": mode, "days_until_event": days_left, "scheduled_tasks": scheduled, "milestones": milestones, "run_of_show": ros}

    def _step4(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        s2, s3 = ctx["step2_output"], ctx["step3_output"]
        risks = []
        for idx, c in enumerate(s2["resource_conflicts"], start=1):
            l, im = (5, 5) if c["severity"] == "Critical" else (4, 4)
            risks.append({"risk_id": f"RSK-{idx:02d}", "domain": c["type"], "likelihood": l, "impact": im, "risk_score": l * im, "severity": c["severity"], "description": c["detail"], "preventive_action": c["recommended_fix"], "day_of_contingency": "Escalate immediately to Faculty Coordinator & activate fallback room/staffing.", "owner": "Faculty Coordinator"})

        defaults = [
            ("Speakers/Schedule", 3, 4, "High", "External speaker delay or last-minute cancellation.", "Confirm 72h & 24h prior; collect slide deck early.", "Run pre-prepped internal faculty backup session.", "Program Lead"),
            ("Tech/Safety", 3, 5, "High", "AV projector failure, campus Wi-Fi drop, or power trip.", "T-1d load test, UPS backup & offline slide copies.", "Switch demo host to mobile hotspot + local backup slides.", "Tech Lead"),
            ("Registrations/Crowd", 4, 3, "Medium", "Typical 25% no-show drop or sudden walk-in crowd.", "Automated T-24h RSVP ping + 15% waitlist.", "Release unclaimed seats 15m post-start to waitlist.", "Registration Lead"),
            ("Budget/Finance", 2, 3, "Medium", "Vendor price escalation exceeding line-item cap.", "Lock written quotes 7d prior; freeze unapproved spends.", "Draw from ring-fenced Contingency Reserve.", "Finance Lead"),
            ("Volunteers/Staffing", 3, 3, "Medium", "Volunteer timetable/class clashes on event morning.", "Issue official On-Duty (OD) letters 5d early.", "Deploy 2 standby floater volunteers to front desk.", "Volunteer Lead"),
        ]
        if s3["days_until_event"] < 10:
            defaults.insert(0, ("Compressed Timeline", 4, 4, "Critical", f"Only {s3['days_until_event']} days until event; approvals may bottleneck outreach.", "Single-window HOD sign-off today + parallel promo launch.", "Target high-conversion department class groups directly.", "General Secretary"))

        start = len(risks) + 1
        for off, (dom, l, im, sev, desc, prev, cont, own) in enumerate(defaults):
            risks.append({"risk_id": f"RSK-{start+off:02d}", "domain": dom, "likelihood": l, "impact": im, "risk_score": l * im, "severity": sev, "description": desc, "preventive_action": prev, "day_of_contingency": cont, "owner": own})

        risks.sort(key=lambda r: r["risk_score"], reverse=True)
        crit = sum(1 for r in risks if r["severity"] == "Critical")
        readiness = max(45, 95 - crit * 12 - len(s2["resource_conflicts"]) * 6)
        return {"overall_readiness_score": readiness, "conflict_count": len(s2["resource_conflicts"]), "risk_register": risks}

    def _step5(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        s1, s2, s3, s4 = ctx["step1_output"], ctx["step2_output"], ctx["step3_output"], ctx["step4_output"]
        ev, dt, ven, aud, bud = ctx["event_name"], ctx["event_date"], ctx["venue"], ctx["audience_size"], ctx["budget"]

        summary = (
            f"Execution Plan for '{ev}' ({dt} at {ven}) decomposes operations into {s1['event_summary']['total_tasks']} tasks "
            f"across 6 college teams for {aud} attendees within INR {bud:,} ({s2['budget_mode']}). "
            f"Timeline: {s3['schedule_mode']}. Flagged {s4['conflict_count']} conflict(s); readiness score: {s4['overall_readiness_score']}/100."
        )
        comms = [
            {"audience": "Guest Speaker", "channel": "Formal Email", "subject": f"Invitation to Speak at {ev} — [DEPARTMENT_NAME]", "body": f"Dear [SPEAKER_NAME],\n\nWe invite you to deliver a keynote/session at '{ev}' on {dt} at {ven} ({aud} students).\nObjectives: {ctx['objectives']}\nProposed Slot: [SESSION_TIME]. Kindly confirm by [CONFIRMATION_DATE].\n\nRegards,\n[FACULTY_COORDINATOR_NAME]"},
            {"audience": "HOD & Estate Office", "channel": "Approval Memo", "subject": f"Venue & Budget Permission: {ev} ({dt})", "body": f"Respected Sir/Madam,\n\nWe seek approval for '{ev}' on {dt} at {ven} for {aud} participants (Budget: INR {bud:,}, {s2['budget_mode']}).\nResource conflicts flagged: {s4['conflict_count']}. Attached: full task & risk plan.\n\nSubmitted by [STUDENT_LEAD] | Endorsed by [FACULTY_COORDINATOR_NAME]"},
            {"audience": "Student Volunteers", "channel": "Briefing Notice", "subject": f"Volunteer Roster & Briefing — {ev}", "body": f"Hi Team ({ctx['volunteer_count']} Volunteers),\n\nDuty assignments across all 6 teams are live. Mandatory briefing on {(parse_iso_date(dt)-timedelta(days=1)).strftime('%Y-%m-%d')} at 16:00 in {ven}.\nReport at 08:15 sharp on event day. Ops Contact: [VOLUNTEER_LEAD_PHONE]."},
            {"audience": "Students & Attendees", "channel": "Promo Blast", "subject": f"Registrations Open: {ev} | {dt}", "body": f"Join '{ev}' on {dt} at {ven}! Seats capped at {s2['venue_capacity_used']}.\nHighlights: {ctx['objectives']}\nVerified attendees receive e-certificates. Register: [REGISTRATION_LINK]"},
        ]
        rai = [
            {"dimension": "Hallucination Guardrail", "status": "Verified", "check": "All unverified names, phones, and links use explicit [PLACEHOLDER] tags."},
            {"dimension": "Arithmetic Integrity", "status": "Passed", "check": f"Total allocated (INR {s2['total_allocated']:,}) <= budget cap (INR {s2['total_budget']:,})."},
            {"dimension": "Student Data Privacy", "status": "Policy Applied", "check": "Registration collects only Name, Roll No, Dept, College Email; auto-purge raw CSV 30d post-event."},
            {"dimension": "Accessibility & Fairness", "status": "Policy Applied", "check": "Wheelchair seating, clear signage, and unbiased competition rubric included."},
        ]
        gates = [
            "Gate 1: Faculty Coordinator approves budget & signed Estate Venue NOC before promo launch.",
            "Gate 2: Program Lead verifies confirmed speaker bios & slides 48h pre-event.",
            "Gate 3: Finance Lead reconciles actual receipts against planned INR allocation within 48h post-event.",
        ]
        return {"executive_summary": summary, "stakeholder_communications": comms, "responsible_ai_checklist": rai, "human_signoff_gates": gates}


def normalize_input(raw: Dict[str, Any]) -> Dict[str, Any]:
    aud = int(raw.get("audience_size", 300))
    venue = str(raw.get("venue", "Main Auditorium")).strip()
    cap_raw = raw.get("venue_capacity")
    cap = int(cap_raw) if cap_raw not in (None, "", 0, "0") else None
    return {
        "event_name": str(raw.get("event_name", "TechNova Annual Symposium 2026")).strip(),
        "event_date": str(raw.get("event_date", "2026-12-26")).strip(),
        "audience_size": aud,
        "budget": int(float(raw.get("budget", 85000))),
        "venue": venue,
        "venue_capacity": cap,
        "venue_capacity_resolved": resolve_venue_capacity(venue, cap),
        "volunteer_count": int(raw.get("volunteer_count") or max(6, round(aud / 18))),
        "tracks": int(raw.get("tracks") or 1),
        "objectives": str(raw.get("objectives", "Conduct AI keynotes, hands-on workshop, and student project showcase.")).strip(),
        "special_notes": str(raw.get("special_notes", "")).strip(),
        "reference_date": str(raw.get("reference_date", DEFAULT_REFERENCE_DATE)).strip(),
    }


def execute_prompt_chain(raw_input: Dict[str, Any], provider: str = "local", api_key: Optional[str] = None) -> Dict[str, Any]:
    from .validator import validate_plan

    ctx = normalize_input(raw_input)
    local = LocalChainEngine()
    steps: Dict[str, Any] = {}

    for spec in PROMPT_CHAIN_SPECS:
        sid = spec["id"]
        fmt = {
            **ctx,
            "venue_capacity": ctx["venue_capacity_resolved"],
            "task_count": len(ctx["step1_output"]["tasks"]) if "step1_output" in ctx else 18,
            "days_until_event": ctx["step3_output"]["days_until_event"] if "step3_output" in ctx else 17,
            "conflict_count": len(ctx["step2_output"]["resource_conflicts"]) if "step2_output" in ctx else 0,
        }
        prompt_text = render_prompt_text(spec, fmt)

        upstream = {}
        if sid == "step2_resources":
            upstream = {"tasks_count": len(ctx["step1_output"]["tasks"]), "workstreams": ctx["step1_output"]["workstreams"]}
        elif sid == "step3_scheduling":
            upstream = {"tasks_count": len(ctx["step1_output"]["tasks"]), "conflicts": ctx["step2_output"]["resource_conflicts"]}
        elif sid == "step4_risks":
            upstream = {"budget_mode": ctx["step2_output"]["budget_mode"], "conflicts": ctx["step2_output"]["resource_conflicts"], "schedule_mode": ctx["step3_output"]["schedule_mode"]}
        elif sid == "step5_synthesis":
            upstream = {"readiness": ctx["step4_output"]["overall_readiness_score"], "top_risks": [r["risk_id"] for r in ctx["step4_output"]["risk_register"][:3]]}

        if provider in ("openai", "gemini") and api_key:
            try:
                out = call_live_llm(provider, api_key, prompt_text + "\n\nUPSTREAM JSON:\n" + json.dumps(upstream))
                mode = f"live_{provider}"
            except Exception as exc:
                out = local.run_step(sid, ctx)
                mode = f"local_fallback ({type(exc).__name__})"
        else:
            out = local.run_step(sid, ctx)
            mode = "local_chain_engine"

        ctx[f"step{spec['step']}_output"] = out
        steps[sid] = {
            "step": spec["step"],
            "title": spec["title"],
            "syllabus_tag": spec["syllabus_tag"],
            "execution_mode": mode,
            "rendered_prompt": prompt_text,
            "upstream_context": upstream,
            "output": out,
        }

    bundle = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "input": {k: v for k, v in ctx.items() if not k.startswith("step")},
        "steps": steps,
    }
    bundle["validation"] = validate_plan(bundle["input"], bundle)
    return bundle
