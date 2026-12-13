#!/usr/bin/env python3
"""
EventFlow AI Web Server — Case Study 25.
Serves the clean multi-view UI (frontend/) and persistent REST API endpoints:
  GET  /api/health
  GET  /api/state                    (current persisted event + tasks + automation log)
  GET  /api/scenarios                (5 test scenarios)
  POST /api/generate                 (runs 5-step prompt chain + initializes automation state)
  POST /api/automation/sweep         (runs Deadline-Watcher + Artifact-Sync + optional Webhook POST)
  POST /api/tasks/status             (updates a task status & triggers rule recalculation)
  POST /api/scenarios/run-all        (executes all 5 scenarios & returns validation matrix)
  GET  /api/export/csv               (downloads live task_tracker.csv)
  GET  /api/export/ics               (downloads live event_deadlines.ics)
  GET  /api/export/markdown          (downloads live execution_plan.md)
  GET  /docs/workflow_diagram.svg    (serves vector workflow diagram)
"""

import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
DATA_DIR = ROOT_DIR / "data"
DOCS_DIR = ROOT_DIR / "docs"

sys.path.insert(0, str(ROOT_DIR))

from backend.ai_engine import execute_prompt_chain
from backend.automation_engine import (
    load_state,
    initialize_automation_state,
    run_automation_sweep,
    update_task_status,
    export_csv,
    export_ics,
    export_markdown,
)


def _ensure_initial_state() -> dict:
    st = load_state()
    if st:
        return st
    sc_data = json.loads((DATA_DIR / "test_scenarios.json").read_text(encoding="utf-8"))
    first_inp = {**sc_data["scenarios"][0]["input"], "reference_date": sc_data["reference_date"]}
    bundle = execute_prompt_chain(first_inp, provider="local")
    return initialize_automation_state(bundle, simulated_date=sc_data["reference_date"])


def run_five_scenarios_summary() -> dict:
    sc_data = json.loads((DATA_DIR / "test_scenarios.json").read_text(encoding="utf-8"))
    ref_date = sc_data["reference_date"]
    rows = []

    for sc in sc_data["scenarios"]:
        inp = {**sc["input"], "reference_date": ref_date}
        bundle = execute_prompt_chain(inp, provider="local")
        s1 = bundle["steps"]["step1_planning"]["output"]
        s2 = bundle["steps"]["step2_resources"]["output"]
        s3 = bundle["steps"]["step3_scheduling"]["output"]
        s4 = bundle["steps"]["step4_risks"]["output"]
        val = bundle["validation"]

        exp = sc["expected"]
        ctypes = " | ".join(c["type"].lower() for c in s2["resource_conflicts"])
        tids = {t["task_id"] for t in s1["tasks"]}

        assertions = {}
        if "must_pass" in exp:
            assertions["co5_validation_passed"] = val["overall_passed"] == exp["must_pass"]
        assertions["budget_under_cap"] = s2["total_allocated"] <= s2["total_budget"]
        if "expect_capacity_conflict" in exp:
            assertions["capacity_conflict_check"] = ("capacity" in ctypes) == exp["expect_capacity_conflict"]
        if "expect_frugal_mode" in exp:
            assertions["frugal_mode_activated"] = "frugal" in s2["budget_mode"].lower()
        if "expect_budget_conflict" in exp:
            assertions["budget_conflict_flagged"] = "budget" in ctypes
        if "expect_volunteer_conflict" in exp:
            assertions["volunteer_conflict_flagged"] = "volunteer" in ctypes
        if "expect_schedule_clash" in exp:
            assertions["schedule_clash_flagged"] = "clash" in ctypes
        if "expect_compressed" in exp:
            assertions["compressed_schedule_check"] = ("compressed" in s3["schedule_mode"].lower()) == exp["expect_compressed"]
        if "expect_multitrack_task" in exp:
            assertions["multitrack_task_created"] = "VEN-04" in tids

        rows.append({
            "scenario_id": sc["scenario_id"],
            "category": sc["category"],
            "scenario_title": sc["scenario_title"],
            "event_name": inp["event_name"],
            "audience_size": inp["audience_size"],
            "budget": inp["budget"],
            "allocated": s2["total_allocated"],
            "budget_mode": s2["budget_mode"],
            "schedule_mode": s3["schedule_mode"],
            "tasks_count": s1["event_summary"]["total_tasks"],
            "conflicts": [c["type"] for c in s2["resource_conflicts"]],
            "readiness": s4["overall_readiness_score"],
            "validation_score": f"{val['validation_score']}/{val['max_score']}",
            "assertions": assertions,
            "passed": all(assertions.values()),
        })

    return {
        "total": len(rows),
        "passed_count": sum(1 for r in rows if r["passed"]),
        "all_passed": all(r["passed"] for r in rows),
        "results": rows,
    }


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, obj: object) -> None:
        raw = json.dumps(obj, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_download(self, content: str, ctype: str, filename: str) -> None:
        raw = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self) -> dict:
        n = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(n).decode("utf-8")) if n > 0 else {}

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/health":
            self._send_json(200, {"status": "ok", "app": "EventFlow AI Case Study 25"})
            return

        if path == "/api/state":
            self._send_json(200, _ensure_initial_state())
            return

        if path == "/api/scenarios":
            self._send_json(200, json.loads((DATA_DIR / "test_scenarios.json").read_text(encoding="utf-8")))
            return

        if path == "/api/export/csv":
            st = _ensure_initial_state()
            self._send_download(export_csv(st["tasks"]), "text/csv", "task_tracker.csv")
            return

        if path == "/api/export/ics":
            st = _ensure_initial_state()
            self._send_download(export_ics(st["bundle"]["input"]["event_name"], st["tasks"]), "text/calendar", "event_deadlines.ics")
            return

        if path == "/api/export/markdown":
            st = _ensure_initial_state()
            self._send_download(export_markdown(st["bundle"], st["tasks"]), "text/markdown", "execution_plan.md")
            return

        if path == "/docs/workflow_diagram.svg":
            svg_file = DOCS_DIR / "workflow_diagram.svg"
            if svg_file.is_file():
                raw = svg_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/svg+xml")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        fpath = (FRONTEND_DIR / rel).resolve()
        if not str(fpath).startswith(str(FRONTEND_DIR.resolve())) or not fpath.is_file():
            self.send_error(404, "Not Found")
            return

        ctype, _ = mimetypes.guess_type(str(fpath))
        raw = fpath.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_body()
        except Exception as exc:
            self._send_json(400, {"error": f"Invalid JSON: {exc}"})
            return

        if path == "/api/generate":
            provider = body.pop("provider", "local")
            api_key = body.pop("api_key", "") or None
            bundle = execute_prompt_chain(body, provider=provider, api_key=api_key)
            state = initialize_automation_state(bundle, simulated_date=bundle["input"]["reference_date"])
            self._send_json(200, state)
            return

        if path == "/api/automation/sweep":
            adv = int(body.get("advance_days", 0))
            hook = str(body.get("webhook_url", "")).strip()
            reset = bool(body.get("reset_clock", False))
            state = run_automation_sweep(advance_days=adv, webhook_url=hook, reset_clock=reset)
            self._send_json(200, state)
            return

        if path == "/api/tasks/status":
            tid = str(body.get("task_id", ""))
            status = str(body.get("status", "Pending"))
            state = update_task_status(tid, status)
            self._send_json(200, state)
            return

        if path == "/api/scenarios/run-all":
            self._send_json(200, run_five_scenarios_summary())
            return

        self.send_error(404, "Unknown API route")

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write(f"[EventFlow] {self.address_string()} - {fmt % args}\n")


class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main(host: str = "127.0.0.1", port: int = 8030) -> None:
    _ensure_initial_state()
    srv = None
    chosen_port = port
    for candidate in range(port, port + 15):
        try:
            srv = ReusableHTTPServer((host, candidate), AppHandler)
            chosen_port = candidate
            break
        except OSError:
            continue
    if srv is None:
        raise RuntimeError(f"No free port found in range {port}-{port + 14}")
    if chosen_port != port:
        print(f"Port {port} was busy; switched automatically to port {chosen_port}.")
    print(f"EventFlow AI running at http://{host}:{chosen_port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.server_close()


if __name__ == "__main__":
    main(port=int(os.environ.get("PORT", "8030")))
