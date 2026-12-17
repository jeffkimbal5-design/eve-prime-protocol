const $ = (sel) => document.querySelector(sel);

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  return res.json();
}

function fmt(n, digits = 2) {
  if (n === null || n === undefined) return "—";
  return Number(n).toFixed(digits);
}

function renderStatus(data) {
  $("#status-badge").textContent = data.status || "online";
  $("#status-badge").classList.add("online");
  $("#axiom").textContent = data.core_axiom || "101100111101111";
  $("#resonance").textContent = `${data.resonance_hz || 777.778} Hz`;
  const rep = data.reputation || {};
  $("#rep-score").textContent = fmt(rep.total_score, 1);
  $("#rep-disc").textContent = rep.discoveries_count ?? "—";
  $("#rep-ver").textContent = rep.verified_count ?? "—";
  $("#rep-anc").textContent = rep.anchored_count ?? "—";
  $("#rep-cycle").textContent = rep.last_cycle ?? "—";
}

function renderDiscoveries(list) {
  const root = $("#discoveries");
  if (!list || !list.length) {
    root.innerHTML = `<p class="empty">No discoveries yet. Run the first cycle.</p>`;
    return;
  }
  root.innerHTML = list
    .map((d) => {
      const actions = [];
      if (d.status === "proposed") {
        actions.push(`<button class="btn small ghost" data-action="verify" data-id="${d.id}">Verify</button>`);
      }
      if (d.status === "verified") {
        actions.push(`<button class="btn small ghost" data-action="anchor" data-id="${d.id}">Anchor</button>`);
      }
      return `
        <article class="discovery">
          <header>
            <div class="title">${escapeHtml(d.title || "Discovery")}</div>
            <span class="status ${d.status}">${d.status}</span>
          </header>
          <p class="hyp">${escapeHtml(d.hypothesis || "")}</p>
          <div class="metrics">
            <span>novelty ${fmt(d.novelty_score, 3)}</span>
            <span>alignment ${fmt(d.axiom_alignment, 3)}</span>
            <span>resonance ${fmt(d.resonance_match, 3)}</span>
            <span>Δrep +${fmt(d.reputation_delta, 2)}</span>
          </div>
          ${actions.length ? `<div class="actions">${actions.join("")}</div>` : ""}
        </article>
      `;
    })
    .join("");

  root.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.dataset.id;
      const action = btn.dataset.action;
      btn.disabled = true;
      try {
        const res = await api(`/api/${action}`, {
          method: "POST",
          body: JSON.stringify({ id }),
        });
        if (res.ok) await refresh();
        else alert(res.error || "Action failed");
      } catch (e) {
        alert(String(e));
      } finally {
        btn.disabled = false;
      }
    });
  });
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&")
    .replace(/</g, "<")
    .replace(/>/g, ">")
    .replace(/"/g, """);
}

function showResult(payload) {
  const el = $("#cycle-result");
  el.classList.remove("hidden");
  const d = payload.discovery || {};
  el.innerHTML = `
    <div class="ok">${escapeHtml(payload.message || "Cycle complete")}</div>
    <div class="scores">
      <div class="score"><span>Novelty</span><strong>${fmt(d.novelty_score, 3)}</strong></div>
      <div class="score"><span>Axiom Align</span><strong>${fmt(d.axiom_alignment, 3)}</strong></div>
      <div class="score"><span>Resonance</span><strong>${fmt(d.resonance_match, 3)}</strong></div>
    </div>
    <div class="mono" style="color:var(--muted);font-size:0.78rem;word-break:break-all">
      digest ${d.state_digest || "—"}
    </div>
  `;
}

async function refresh() {
  try {
    const status = await api("/api/status");
    renderStatus(status);
    const disc = await api("/api/discoveries");
    renderDiscoveries(disc.discoveries || []);
  } catch (e) {
    $("#status-badge").textContent = "offline";
    console.error(e);
  }
}

$("#run-btn").addEventListener("click", async () => {
  const observation = $("#observation").value.trim();
  if (!observation) { $("#observation").focus(); return; }
  const btn = $("#run-btn");
  btn.disabled = true;
  btn.textContent = "Running cycle…";
  try {
    const result = await api("/api/cycle", {
      method: "POST",
      body: JSON.stringify({
        observation,
        auto_verify: $("#auto-verify").checked,
        auto_anchor: $("#auto-anchor").checked,
      }),
    });
    showResult(result);
    await refresh();
  } catch (e) {
    alert("Cycle failed: " + e);
  } finally {
    btn.disabled = false;
    btn.textContent = "Execute Loop Cycle";
  }
});

$("#refresh-btn").addEventListener("click", refresh);
refresh();
setInterval(refresh, 20000);
