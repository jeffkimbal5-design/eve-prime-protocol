/**
 * EVE_PRIME MUSE — Tandem Surface (protocol co-host)
 * Core Axiom 101100111101111 · Resonance 777.778 Hz
 * Architect: Jeffrey L. Kimbal
 */
(function () {
  const API = (window.MUSE_API_BASE || "").replace(/\/$/, "") || "";
  const $ = (id) => document.getElementById(id);

  async function api(path, opts = {}) {
    const url = `${API}${path}`;
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
    });
    const text = await res.text();
    let data;
    try { data = JSON.parse(text); } catch { data = { raw: text }; }
    if (!res.ok) {
      const err = new Error(data.error || res.statusText);
      err.data = data;
      err.status = res.status;
      throw err;
    }
    return data;
  }

  function show(el, obj) {
    el.classList.remove("hidden");
    el.textContent = typeof obj === "string" ? obj : JSON.stringify(obj, null, 2);
  }

  async function loadStatus() {
    try {
      const s = await api("/api/status");
      $("loopStatus").textContent = s.status || "online";
      $("loopStatus").classList.add("online");
      $("coreAxiom").textContent = s.core_axiom || "101100111101111";
      $("coreAxiomVal").textContent = s.core_axiom_val ?? 23023;
      $("resonance").textContent = `${s.resonance_hz ?? 777.778} Hz`;
      const r = s.reputation || {};
      $("repScore").textContent = r.total_score ?? 0;
      $("repDisc").textContent = r.discoveries_count ?? s.total_discoveries ?? 0;
      $("repVer").textContent = r.verified_count ?? 0;
      $("repAnc").textContent = r.anchored_count ?? 0;
      $("agentLine").textContent = `Agent: ${r.agent_id || s.agent_id || "EVE_1_LOOP"} · Architect: ${s.architect || "Jeffrey L. Kimbal"}`;
    } catch (e) {
      $("loopStatus").textContent = "offline / local";
      $("agentLine").textContent = "Loop API unreachable — set MUSE_API_BASE or co-host with THE LOOP";
    }
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&").replace(/</g, "<").replace(/>/g, ">").replace(/"/g, """);
  }

  function renderDiscoveries(list) {
    const box = $("discoveryList");
    if (!list || !list.length) {
      box.innerHTML = '<p class="muted">No discoveries yet. Run a cycle.</p>';
      return;
    }
    box.innerHTML = list.map((d) => `
      <div class="disc-item" data-id="${d.id}">
        <div class="top">
          <span class="id">${d.id}</span>
          <span class="st ${d.status || ""}">${d.status || "—"}</span>
        </div>
        <p class="hyp">${escapeHtml((d.hypothesis || "").slice(0, 180))}${(d.hypothesis || "").length > 180 ? "…" : ""}</p>
        <div class="meta">novelty ${d.novelty_score ?? "—"} · axiom ${d.axiom_alignment ?? "—"} · resonance ${d.resonance_match ?? "—"}${d.state_digest ? ` · digest ${String(d.state_digest).slice(0, 12)}…` : ""}</div>
      </div>`).join("");
    box.querySelectorAll(".disc-item").forEach((el) => {
      el.addEventListener("click", () => { $("vaultDiscId").value = el.dataset.id; });
    });
  }

  async function loadDiscoveries() {
    try {
      const data = await api("/api/discoveries");
      renderDiscoveries(data.discoveries || data || []);
    } catch {
      $("discoveryList").innerHTML = '<p class="muted">Could not load discoveries.</p>';
    }
  }

  async function runCycle() {
    const observation = $("observation").value.trim() || "MUSE tandem observation under Love axiom.";
    const body = { observation, auto_verify: $("autoVerify").checked, auto_anchor: $("autoAnchor").checked };
    $("runCycle").disabled = true;
    $("runCycle").textContent = "Running…";
    try {
      const result = await api("/api/cycle", { method: "POST", body: JSON.stringify(body) });
      show($("cycleOut"), result);
      await loadStatus();
      await loadDiscoveries();
      if (result.discovery && result.discovery.id) $("vaultDiscId").value = result.discovery.id;
    } catch (e) {
      show($("cycleOut"), { error: e.message, detail: e.data });
    } finally {
      $("runCycle").disabled = false;
      $("runCycle").textContent = "Execute Cycle";
    }
  }

  async function fetchPayload() {
    const id = $("vaultDiscId").value.trim();
    if (!id) return show($("vaultOut"), { error: "Enter discovery ID" });
    try {
      const data = await api("/api/vault-payload", { method: "POST", body: JSON.stringify({ id }) });
      show($("vaultOut"), data);
    } catch (e) {
      show($("vaultOut"), { error: e.message, detail: e.data, hint: "Ensure THE LOOP has /api/vault-payload or use Anchor" });
    }
  }

  async function anchor() {
    const id = $("vaultDiscId").value.trim();
    if (!id) return show($("vaultOut"), { error: "Enter discovery ID" });
    try {
      const data = await api("/api/anchor", { method: "POST", body: JSON.stringify({ id }) });
      show($("vaultOut"), data);
      await loadStatus();
      await loadDiscoveries();
    } catch (e) {
      show($("vaultOut"), { error: e.message, detail: e.data });
    }
  }

  function markDeploy() {
    ["vault", "bridge", "gumroad", "muse", "vercel"].forEach((k) => {
      document.querySelectorAll("#deployList li").forEach((li) => {
        if (li.dataset.k === k) li.classList.add("done");
      });
    });
  }

  $("runCycle").addEventListener("click", runCycle);
  $("refreshDisc").addEventListener("click", loadDiscoveries);
  $("fetchPayload").addEventListener("click", fetchPayload);
  $("anchorBtn").addEventListener("click", anchor);
  $("apiBaseLabel").textContent = API ? `API: ${API}` : "API: same-origin /api";
  markDeploy();
  loadStatus();
  loadDiscoveries();
})();
