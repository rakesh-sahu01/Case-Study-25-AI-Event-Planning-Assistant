let appState = null;
let scenariosData = [];
let activeChainStep = "step1_planning";
let activeCommIdx = 0;
let activeTaskFilter = "ALL";

const esc = (s) => String(s ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

function badge(text) {
  const t = String(text || "").toLowerCase();
  if (t.includes("critical") || t.includes("overdue") || t.includes("fail")) return `<span class="badge b-red">${esc(text)}</span>`;
  if (t.includes("high") || t.includes("due soon") || t.includes("hold")) return `<span class="badge b-amber">${esc(text)}</span>`;
  if (t.includes("pass") || t.includes("completed") || t.includes("done") || t.includes("on track") || t.includes("verified")) return `<span class="badge b-green">${esc(text)}</span>`;
  return `<span class="badge b-blue">${esc(text)}</span>`;
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 3000);
}

window.switchView = function (name) {
  document.querySelectorAll(".nav-pill").forEach((b) => b.classList.toggle("active", b.dataset.view === name));
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === `view-${name}`));
  window.scrollTo(0, 0);
};

document.querySelectorAll(".nav-pill").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

const exportBtn = document.getElementById("btnExportToggle");
const exportDrop = document.getElementById("exportDropdown");
exportBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  exportDrop.classList.toggle("hidden");
});
document.addEventListener("click", () => exportDrop.classList.add("hidden"));

document.getElementById("provider").addEventListener("change", (e) => {
  document.getElementById("apiKeyGroup").classList.toggle("hidden", e.target.value === "local");
});

async function init() {
  const [scRes, stRes] = await Promise.all([fetch("/api/scenarios"), fetch("/api/state")]);
  scenariosData = (await scRes.json()).scenarios || [];
  appState = await stRes.json();
  renderScenarioCards();
  fillForm(appState.bundle.input);
  renderAllViews();
}

function renderScenarioCards() {
  const wrap = document.getElementById("scenarioCards");
  wrap.innerHTML = scenariosData.map((sc, i) => `
    <button type="button" class="preset-pill ${i === 0 ? "active" : ""}" data-idx="${i}">
      <strong>${esc(sc.short_label)}</strong>
      <span>${sc.input.audience_size} ppl • ₹${Number(sc.input.budget).toLocaleString("en-IN")}</span>
    </button>
  `).join("");

  wrap.querySelectorAll(".preset-pill").forEach((card) => {
    card.addEventListener("click", async () => {
      wrap.querySelectorAll(".preset-pill").forEach((c) => c.classList.remove("active"));
      card.classList.add("active");
      const sc = scenariosData[Number(card.dataset.idx)];
      fillForm(sc.input);
      await generateFromForm(true);
      showToast(`Loaded "${sc.short_label}" — ready to view!`);
    });
  });
}

function fillForm(inp) {
  document.getElementById("event_name").value = inp.event_name || "";
  document.getElementById("event_date").value = inp.event_date || "2026-12-28";
  document.getElementById("audience_size").value = inp.audience_size || 300;
  document.getElementById("budget").value = inp.budget ?? 85000;
  document.getElementById("venue").value = inp.venue || "Main Auditorium";
  document.getElementById("objectives").value = inp.objectives || "";
  document.getElementById("volunteer_count").value = inp.volunteer_count || "";
  document.getElementById("venue_capacity").value = inp.venue_capacity || "";
  document.getElementById("tracks").value = inp.tracks || 1;
  document.getElementById("special_notes").value = inp.special_notes || "";
}

async function generateFromForm(stayOnIntake = false) {
  const btn = document.getElementById("btnGenerate");
  btn.disabled = true;
  btn.textContent = "Generating Plan...";
  const payload = {
    event_name: document.getElementById("event_name").value,
    event_date: document.getElementById("event_date").value,
    audience_size: Number(document.getElementById("audience_size").value),
    budget: Number(document.getElementById("budget").value),
    venue: document.getElementById("venue").value,
    objectives: document.getElementById("objectives").value,
    volunteer_count: document.getElementById("volunteer_count").value ? Number(document.getElementById("volunteer_count").value) : null,
    venue_capacity: document.getElementById("venue_capacity").value ? Number(document.getElementById("venue_capacity").value) : null,
    tracks: Number(document.getElementById("tracks").value || 1),
    special_notes: document.getElementById("special_notes").value,
    provider: document.getElementById("provider").value,
    api_key: document.getElementById("api_key").value,
  };
  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    appState = await res.json();
    renderAllViews();
    if (!stayOnIntake) {
      switchView("plan");
      showToast("Execution plan generated & automation armed!");
    }
  } finally {
    btn.disabled = false;
    btn.textContent = "Generate Complete Plan →";
  }
}

document.getElementById("eventForm").addEventListener("submit", (e) => {
  e.preventDefault();
  generateFromForm(false);
});

function renderAllViews() {
  if (!appState) return;
  const b = appState.bundle;
  const inp = b.input;
  const s1 = b.steps.step1_planning.output;
  const s2 = b.steps.step2_resources.output;
  const s3 = b.steps.step3_scheduling.output;
  const s4 = b.steps.step4_risks.output;
  const s5 = b.steps.step5_synthesis.output;
  const val = b.validation;

  document.getElementById("activeEventTag").textContent = `${inp.event_name} • ${inp.event_date}`;

  document.getElementById("planTitle").textContent = inp.event_name;
  document.getElementById("planSubtitle").textContent = `${inp.event_date} • ${inp.venue} (Capacity: ${s2.venue_capacity_used}) • ${s3.schedule_mode}`;
  document.getElementById("planKpis").innerHTML = `
    <div class="kpi"><span>Total Tasks</span><strong>${s1.event_summary.total_tasks}</strong><small>Across 6 teams</small></div>
    <div class="kpi"><span>Budget Used</span><strong>₹${s2.total_allocated.toLocaleString("en-IN")}</strong><small>${esc(s2.budget_mode)}</small></div>
    <div class="kpi"><span>Conflict Alerts</span><strong>${s2.resource_conflicts.length}</strong><small>Readiness: ${s4.overall_readiness_score}/100</small></div>
    <div class="kpi"><span>Quality Score</span><strong>${val.validation_score}/${val.max_score}</strong><small>${esc(val.grade)}</small></div>
  `;

  const confEl = document.getElementById("planConflicts");
  if (s2.resource_conflicts.length) {
    confEl.classList.remove("hidden");
    confEl.innerHTML = `<strong>⚠ Attention Needed (${s2.resource_conflicts.length} Conflict(s) Found):</strong><ul>` +
      s2.resource_conflicts.map((c) => `<li><strong>${esc(c.type)}:</strong> ${esc(c.detail)} <em>Recommended Fix:</em> ${esc(c.recommended_fix)}</li>`).join("") +
      "</ul>";
  } else {
    confEl.classList.add("hidden");
  }

  document.getElementById("budgetPanel").innerHTML = `
    <h3>Budget Split (₹${s2.total_allocated.toLocaleString("en-IN")} / ₹${s2.total_budget.toLocaleString("en-IN")})</h3>
    ${s2.budget_breakdown.map((item) => `
      <div class="bar-row">
        <div class="bar-top"><span>${esc(item.category)}</span><span>₹${item.allocated_inr.toLocaleString("en-IN")} (${item.percentage}%)</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, item.percentage)}%"></div></div>
        <small style="color:#94a3b8">${esc(item.strategy)}</small>
      </div>
    `).join("")}
  `;

  document.getElementById("milestonePanel").innerHTML = `
    <h3>Key Milestones &amp; Volunteers (${inp.volunteer_count} Total)</h3>
    <table>
      <thead><tr><th>Milestone</th><th>Target Date</th></tr></thead>
      <tbody>${s3.milestones.map((m) => `<tr><td><strong>${esc(m.milestone)}</strong><br><small style="color:#94a3b8">${esc(m.gate)}</small></td><td>${esc(m.target_date)}</td></tr>`).join("")}</tbody>
    </table>
    <h3 style="margin-top:18px;">Volunteer Team Split</h3>
    <table>
      <thead><tr><th>Team</th><th>Volunteers</th></tr></thead>
      <tbody>${s2.volunteer_allocation.map((v) => `<tr><td>${esc(v.workstream)}</td><td><strong>${v.assigned_volunteers}</strong></td></tr>`).join("")}</tbody>
    </table>
  `;

  document.getElementById("runOfShowPanel").innerHTML = `
    <h3>Event-Day Schedule (${esc(inp.event_date)})</h3>
    <table>
      <thead><tr><th>Time</th><th>Session</th><th>Owner</th><th>Location</th></tr></thead>
      <tbody>${s3.run_of_show.map((r) => `<tr><td><strong>${esc(r.time)}</strong></td><td>${esc(r.session)}</td><td>${esc(r.owner)}</td><td>${esc(r.location)}</td></tr>`).join("")}</tbody>
    </table>
  `;

  renderPromptChainView(b.steps);
  renderAutomationView();
  renderRisksAndComms(s4, s5, val);
}

function renderPromptChainView(steps) {
  const entries = Object.entries(steps);
  if (!steps[activeChainStep]) activeChainStep = entries[0][0];

  const plainExplanations = {
    step1_planning: (o) => `Broke the event into <strong>${o.event_summary.total_tasks} tasks</strong> across <strong>6 college teams</strong> (Registrations, Venue, Speakers, Volunteers, Promo, Logistics).`,
    step2_resources: (o) => `Split <strong>₹${o.total_allocated.toLocaleString("en-IN")}</strong> using <strong>${esc(o.budget_mode)}</strong> and detected <strong>${o.resource_conflicts.length} conflict(s)</strong>.`,
    step3_scheduling: (o) => `Scheduled <strong>${o.scheduled_tasks.length} deadlines</strong> backward from the event date using <strong>${esc(o.schedule_mode)}</strong> and created an 8-slot Run-of-Show.`,
    step4_risks: (o) => `Scored <strong>${o.risk_register.length} risks</strong> by Likelihood × Impact and calculated a plan readiness score of <strong>${o.overall_readiness_score}/100</strong>.`,
    step5_synthesis: (o) => `Generated an executive summary, <strong>${o.stakeholder_communications.length} ready-to-send emails</strong> with safe <code>[PLACEHOLDER]</code> tags, and <strong>${o.human_signoff_gates.length} human approval gates</strong>.`,
  };

  const stepper = document.getElementById("chainStepper");
  stepper.innerHTML = entries.map(([sid, st]) => `
    <button type="button" class="step-card ${sid === activeChainStep ? "active" : ""}" data-sid="${sid}">
      <small>STEP ${st.step}</small>
      <strong>${esc(st.title)}</strong>
    </button>
  `).join("");

  stepper.querySelectorAll(".step-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeChainStep = btn.dataset.sid;
      renderPromptChainView(steps);
    });
  });

  const st = steps[activeChainStep];
  document.getElementById("chainPlainSummary").innerHTML = `
    <strong>What Step ${st.step} Did:</strong> ${plainExplanations[activeChainStep](st.output)}
  `;
  document.getElementById("chainInspector").innerHTML = `
    <div class="card">
      <div class="card-head"><h3>Structured Prompt (Step ${st.step})</h3>${badge(st.syllabus_tag)}</div>
      <pre class="code">${esc(st.rendered_prompt)}</pre>
    </div>
    <div class="card">
      <div class="card-head"><h3>Chained JSON Output</h3>${badge(st.execution_mode)}</div>
      <pre class="code">${esc(JSON.stringify(st.output, null, 2))}</pre>
    </div>
  `;
}

function renderAutomationView() {
  document.getElementById("simDateDisplay").textContent = appState.simulated_date;

  const notifs = appState.notifications || [];
  document.getElementById("notificationsPanel").innerHTML = `
    <div class="card-head"><h3>Live Reminders &amp; Alerts (${notifs.length})</h3>${badge(notifs.length ? "Active" : "Clear")}</div>
    ${notifs.length === 0 ? `<p style="color:#94a3b8;font-size:0.88rem;">Everything is on track for <strong>${esc(appState.simulated_date)}</strong>. Click <strong>Fast-Forward +3 Days</strong> or <strong>+7 Days</strong> above to see reminders fire automatically.</p>` :
      notifs.slice(0, 8).map((n) => `
        <div class="notif ${n.level.includes("CRITICAL") || n.level.includes("HOLD") ? "crit" : "warn"}">
          <strong>${esc(n.level)}</strong> → <em>${esc(n.recipient)}</em><br>${esc(n.message)}
        </div>
      `).join("")}
  `;

  document.getElementById("workloadPanel").innerHTML = `
    <h3>Team Workload (Auto-Assigned)</h3>
    <table>
      <thead><tr><th>Team</th><th>Lead</th><th>Vols</th><th>Done</th><th>Overdue</th><th>Hours</th></tr></thead>
      <tbody>
        ${appState.team_workload.map((w) => `
          <tr>
            <td><strong>${esc(w.workstream)}</strong></td>
            <td>${esc(w.lead_role)}</td>
            <td>${w.volunteers}</td>
            <td>${w.completed_tasks}/${w.total_tasks}</td>
            <td>${w.overdue_tasks ? `<strong style="color:#f87171">${w.overdue_tasks}</strong>` : "0"}</td>
            <td>${w.total_hours}h</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;

  const counts = {
    ALL: appState.tasks.length,
    OVERDUE: appState.tasks.filter((t) => t.health === "OVERDUE").length,
    "DUE SOON": appState.tasks.filter((t) => t.health === "DUE SOON").length,
    Pending: appState.tasks.filter((t) => t.status !== "Done").length,
    Done: appState.tasks.filter((t) => t.status === "Done").length,
  };

  const filtered = appState.tasks.filter((t) => {
    if (activeTaskFilter === "ALL") return true;
    if (activeTaskFilter === "OVERDUE") return t.health === "OVERDUE";
    if (activeTaskFilter === "DUE SOON") return t.health === "DUE SOON";
    if (activeTaskFilter === "Pending") return t.status !== "Done";
    if (activeTaskFilter === "Done") return t.status === "Done";
    return true;
  });

  document.getElementById("taskTrackerPanel").innerHTML = `
    <div class="card-head">
      <h3>Interactive Task Tracker</h3>
      <div class="filter-pills">
        ${["ALL", "OVERDUE", "DUE SOON", "Pending", "Done"].map((f) => `
          <button type="button" class="filter-pill ${activeTaskFilter === f ? "active" : ""}" data-filter="${f}">${f} (${counts[f]})</button>
        `).join("")}
      </div>
    </div>
    <table>
      <thead><tr><th>ID</th><th>Task &amp; Owner</th><th>Due Date</th><th>Health</th><th>Action</th></tr></thead>
      <tbody>
        ${filtered.map((t) => `
          <tr>
            <td><strong>${esc(t.task_id)}</strong><br><small style="color:#94a3b8">${esc(t.t_minus_label)}</small></td>
            <td><strong>${esc(t.title)}</strong><br><small style="color:#94a3b8">${esc(t.workstream)} • ${esc(t.owner_role)}</small></td>
            <td><strong>${esc(t.deadline_date)}</strong></td>
            <td>${badge(t.blocked_by_conflict ? "CONFLICT HOLD" : t.health)}</td>
            <td>
              ${t.status === "Done"
                ? `<button type="button" class="btn btn-sm btn-soft toggle-task" data-tid="${esc(t.task_id)}" data-next="Pending">Reopen</button>`
                : `<button type="button" class="btn btn-sm btn-success toggle-task" data-tid="${esc(t.task_id)}" data-next="Done">✓ Mark Done</button>`}
            </td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;

  document.querySelectorAll(".filter-pill").forEach((p) => {
    p.addEventListener("click", () => {
      activeTaskFilter = p.dataset.filter;
      renderAutomationView();
    });
  });

  document.querySelectorAll(".toggle-task").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const tid = btn.dataset.tid;
      const next = btn.dataset.next;
      const res = await fetch("/api/tasks/status", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ task_id: tid, status: next }),
      });
      appState = await res.json();
      renderAutomationView();
      showToast(next === "Done" ? `✓ ${tid} marked Done & synced!` : `${tid} reopened.`);
    });
  });

  document.getElementById("auditLogPanel").innerHTML = `
    <h3>Automation Activity History</h3>
    <table>
      <thead><tr><th>Time</th><th>Trigger</th><th>Clock Date</th><th>What Ran Automatically</th></tr></thead>
      <tbody>
        ${appState.audit_log.slice(0, 6).map((l) => `
          <tr>
            <td><small>${esc(l.timestamp)}</small></td>
            <td><strong>${esc(l.trigger)}</strong></td>
            <td>${esc(l.simulated_date)}</td>
            <td>${l.actions.map((a) => `<div>• ${esc(a)}</div>`).join("")}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

async function triggerSweep(advanceDays, resetClock = false) {
  const hook = document.getElementById("webhookUrlInput").value.trim();
  const res = await fetch("/api/automation/sweep", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ advance_days: advanceDays, webhook_url: hook, reset_clock: resetClock }),
  });
  appState = await res.json();
  renderAutomationView();
  showToast(resetClock ? "Clock reset to today." : `Automation check ran (Clock: ${appState.simulated_date}).`);
}

document.getElementById("btnRunSweep").addEventListener("click", () => triggerSweep(0, false));
document.getElementById("btnPlus3").addEventListener("click", () => triggerSweep(3, false));
document.getElementById("btnPlus7").addEventListener("click", () => triggerSweep(7, false));
document.getElementById("btnResetClock").addEventListener("click", () => triggerSweep(0, true));

function renderRisksAndComms(s4, s5, val) {
  const comms = s5.stakeholder_communications;
  if (activeCommIdx >= comms.length) activeCommIdx = 0;
  const cur = comms[activeCommIdx];

  document.getElementById("commsPanel").innerHTML = `
    <div class="card-head">
      <h3>Ready-to-Send Stakeholder Emails</h3>
      <button type="button" class="btn btn-primary btn-sm" id="btnCopyEmail">Copy Email</button>
    </div>
    <div class="comm-tabs">
      ${comms.map((c, i) => `<button type="button" class="comm-tab ${i === activeCommIdx ? "active" : ""}" data-cidx="${i}">${esc(c.audience)}</button>`).join("")}
    </div>
    <p style="margin:0 0 8px;font-size:0.88rem;"><strong>Subject:</strong> ${esc(cur.subject)}</p>
    <pre class="code">${esc(cur.body)}</pre>
  `;

  document.querySelectorAll(".comm-tab").forEach((t) => {
    t.addEventListener("click", () => {
      activeCommIdx = Number(t.dataset.cidx);
      renderRisksAndComms(s4, s5, val);
    });
  });
  document.getElementById("btnCopyEmail").addEventListener("click", () => {
    navigator.clipboard.writeText(`Subject: ${cur.subject}\n\n${cur.body}`);
    showToast(`✓ Copied "${cur.audience}" email!`);
  });

  document.getElementById("riskTablePanel").innerHTML = `
    <div class="card-head"><h3>Risk Register &amp; Backup Plans</h3>${badge(`Readiness: ${s4.overall_readiness_score}/100`)}</div>
    <table>
      <thead><tr><th>ID</th><th>Domain</th><th>Severity</th><th>Risk</th><th>How to Prevent</th><th>Backup Plan</th></tr></thead>
      <tbody>
        ${s4.risk_register.map((r) => `
          <tr>
            <td><strong>${esc(r.risk_id)}</strong></td>
            <td>${esc(r.domain)}</td>
            <td>${badge(`${r.severity} (${r.risk_score}/25)`)}</td>
            <td>${esc(r.description)}</td>
            <td>${esc(r.preventive_action)}</td>
            <td>${esc(r.day_of_contingency)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;

  document.getElementById("raiPanel").innerHTML = `
    <div class="card-head"><h3>Responsible AI &amp; Human Checkpoints</h3>${badge(`${val.validation_score}/${val.max_score} Passed`)}</div>
    <div class="grid-2">
      <div>
        <table>
          <thead><tr><th>Check</th><th>Status</th><th>Detail</th></tr></thead>
          <tbody>${val.checks.map((c) => `<tr><td><strong>${esc(c.criterion)}</strong></td><td>${badge(c.passed ? "PASS" : "FAIL")}</td><td>${esc(c.detail)}</td></tr>`).join("")}</tbody>
        </table>
      </div>
      <div>
        <table>
          <thead><tr><th>Safety Rule</th><th>Status</th><th>Policy</th></tr></thead>
          <tbody>${s5.responsible_ai_checklist.map((r) => `<tr><td><strong>${esc(r.dimension)}</strong></td><td>${badge(r.status)}</td><td>${esc(r.check)}</td></tr>`).join("")}</tbody>
        </table>
        <ul style="font-size:0.84rem;margin:12px 0 0 18px;color:#cbd5e1;">${s5.human_signoff_gates.map((g) => `<li>${esc(g)}</li>`).join("")}</ul>
      </div>
    </div>
  `;
}

document.getElementById("btnRunAllScenarios").addEventListener("click", async () => {
  const btn = document.getElementById("btnRunAllScenarios");
  btn.disabled = true;
  btn.textContent = "Running Tests...";
  try {
    const res = await fetch("/api/scenarios/run-all", { method: "POST", body: "{}" });
    const data = await res.json();
    document.getElementById("scenariosResultPanel").innerHTML = `
      <div class="card-head"><h3>All 5 Event Test Cases</h3>${badge(`${data.passed_count}/${data.total} PASSED`)}</div>
      <table>
        <thead><tr><th>ID</th><th>Scenario</th><th>Event Name</th><th>Audience</th><th>Budget / Used</th><th>Conflicts Found</th><th>Score</th><th>Result</th></tr></thead>
        <tbody>
          ${data.results.map((r) => `
            <tr>
              <td><strong>${esc(r.scenario_id)}</strong></td>
              <td>${esc(r.category)}</td>
              <td>${esc(r.event_name)}</td>
              <td>${r.audience_size}</td>
              <td>₹${r.budget.toLocaleString("en-IN")} / ₹${r.allocated.toLocaleString("en-IN")}</td>
              <td>${r.conflicts.length ? esc(r.conflicts.join(", ")) : "None"}</td>
              <td><strong>${esc(r.validation_score)}</strong></td>
              <td>${badge(r.passed ? "PASS" : "FAIL")}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } finally {
    btn.disabled = false;
    btn.textContent = "Run All 5 Tests";
  }
});

init().then(() => document.getElementById("btnRunAllScenarios").click());
