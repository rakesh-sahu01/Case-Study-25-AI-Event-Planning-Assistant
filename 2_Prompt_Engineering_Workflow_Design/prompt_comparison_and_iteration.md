# Prompt Iteration & Single-Prompt vs. 5-Step Chain Comparison (Unit 2)

## Single All-in-One Baseline Prompt
```text
Role: Event Planner. Task: Plan "{event_name}" on {event_date} for {audience_size} students at {venue} with budget INR {budget}. Objectives: {objectives}. Include tasks, budget, schedule, and risks.
```

## Why 5 Chained Prompts Outperform a Single Prompt
| Criterion | Single All-in-One Prompt | 5-Step Connected Prompt Chain |
|---|---|---|
| Task Granularity | 4-5 generic bullets | 18-19 tasks across 6 college teams with owners & hours |
| Budget Math | Frequently exceeds cap | Mathematically enforced `allocated <= budget` + Frugal Mode |
| Conflict Detection | Misses hall overflow | Flags `CONF-CAP-01`, `CONF-VOL-02`, `CONF-BUD-03`, `CONF-SCH-04` |
| Automation Readiness | Unstructured text | Strict JSON feeding Deadline-Watcher, CSV & ICS sync |
| Responsible AI | Invents fake names | Enforces `[PLACEHOLDER]` tags + 30-day PII purge + 3 human gates |