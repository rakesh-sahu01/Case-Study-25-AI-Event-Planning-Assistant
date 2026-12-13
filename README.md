# Case Study 25: AI-Based College Event Planning & Management Assistant (EventFlow AI)

**ITM Skills University • School of Future Tech**  
**Subject:** AI Tools & Prompt Engineering (Semester III)

An end-to-end AI Event Planning & Management Assistant built around a **5-step connected prompt chain**, a **dark-mode 6-view web interface**, **stateful rule-based automation**, and **CO5 Responsible AI validation**.

---

## What You Need to Submit (All 6 Case Study Items Included)

| # | Required Submission Item | Location in This Repository |
|---|---|---|
| **1** | **Functional event planning assistant** | [`1_Working_Prototype_Implementation/`](./1_Working_Prototype_Implementation) (`backend/`, `frontend/`, `data/`) |
| **2** | **Three or more connected prompts and outputs** | [`2_Prompt_Engineering_Workflow_Design/connected_prompts_and_outputs.md`](./2_Prompt_Engineering_Workflow_Design/connected_prompts_and_outputs.md) & [`prompt_comparison_and_iteration.md`](./2_Prompt_Engineering_Workflow_Design/prompt_comparison_and_iteration.md) |
| **3** | **Event execution plan and workflow diagram** | [`4_Automation_Demonstration_Explanation/execution_plan.md`](./4_Automation_Demonstration_Explanation/execution_plan.md) & [`2_Prompt_Engineering_Workflow_Design/workflow_diagram.svg`](./2_Prompt_Engineering_Workflow_Design/workflow_diagram.svg) |
| **4** | **Five test cases and validation report** | [`3_Output_Validation_Testing/test_scenarios.json`](./3_Output_Validation_Testing/test_scenarios.json), [`run_all_tests.py`](./3_Output_Validation_Testing/run_all_tests.py) & [`validation_report.md`](./3_Output_Validation_Testing/validation_report.md) (**5/5 Passed • 100/100**) |
| **5** | **Task tracker and automation evidence** | [`4_Automation_Demonstration_Explanation/automation_engine.py`](./4_Automation_Demonstration_Explanation/automation_engine.py), [`task_tracker.csv`](./4_Automation_Demonstration_Explanation/task_tracker.csv), [`event_deadlines.ics`](./4_Automation_Demonstration_Explanation/event_deadlines.ics) & [`automation_audit_log.json`](./4_Automation_Demonstration_Explanation/automation_audit_log.json) |
| **6** | **Final PDF report and demonstration video** | [`4_Automation_Demonstration_Explanation/Final_Project_Report_Case_Study_25.pdf`](./4_Automation_Demonstration_Explanation/Final_Project_Report_Case_Study_25.pdf) & [`Demonstration_Video.mp4`](./4_Automation_Demonstration_Explanation/Demonstration_Video.mp4) |

---

## Quickstart: Run the Assistant Locally

```bash
cd 1_Working_Prototype_Implementation
python3 backend/server.py
```
Then open **`http://127.0.0.1:8030`** in your browser.

- Works **100% offline** with the built-in `LocalChainEngine`.
- Optionally supports live **OpenAI (`gpt-4o-mini`)** and **Google Gemini (`gemini-2.5-flash`)** API keys under `+ Optional Settings`.
