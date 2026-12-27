(() => {
  const API = window.location.origin; // same origin when served by FastAPI
  let token = localStorage.getItem("ctos_token");
  let user = JSON.parse(localStorage.getItem("ctos_user") || "null");

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  // ---------- Helpers ----------
  async function api(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const res = await fetch(`${API}${path}`, { ...options, headers });
    if (res.status === 401) {
      logout();
      throw new Error("Sessão expirada");
    }
    const data = res.status === 204 ? null : await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || data.message || "Erro na requisição");
    return data;
  }

  function show(viewId) {
    $$(".view").forEach(v => v.classList.remove("active"));
    $(`#${viewId}`).classList.add("active");
  }

  function setTab(tab) {
    $$(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
    $$(".tab").forEach(t => t.classList.toggle("active", t.id === `tab-${tab}`));
    if (tab === "dashboard") loadStats();
    if (tab === "devices") loadDevices();
    if (tab === "audit") loadAudit();
  }

  function logout() {
    token = null;
    user = null;
    localStorage.removeItem("ctos_token");
    localStorage.removeItem("ctos_user");
    show("login-view");
  }

  // ---------- Login ----------
  $("#login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = $("#login-error");
    err.hidden = true;
    const btn = $("#login-btn");
    btn.disabled = true;
    btn.textContent = "Entrando…";
    try {
      const data = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: $("#login-email").value.trim(),
          password: $("#login-password").value,
        }),
      });
      token = data.access_token;
      user = data.user;
      localStorage.setItem("ctos_token", token);
      localStorage.setItem("ctos_user", JSON.stringify(user));
      $("#user-name").textContent = user.full_name || user.email;
      show("main-view");
      setTab("dashboard");
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
    } finally {
      btn.disabled = false;
      btn.textContent = "Entrar";
    }
  });

  $("#logout-btn").addEventListener("click", logout);

  // ---------- Navigation ----------
  $$(".nav-item").forEach(btn => {
    btn.addEventListener("click", () => setTab(btn.dataset.tab));
  });

  // ---------- Dashboard ----------
  async function loadStats() {
    try {
      const h = await api("/health");
      $("#api-status").textContent = "ONLINE";
      $("#api-status").className = "badge";
      $("#env-status").textContent = h.environment || "—";
      const s = await api("/api/stats");
      $("#stat-devices").textContent = s.total_devices;
      $("#stat-online").textContent = s.online_devices;
      $("#stat-events").textContent = s.total_audit_events;
      $("#stat-users").textContent = s.active_users;
    } catch {
      $("#api-status").textContent = "OFFLINE";
      $("#api-status").className = "badge off";
    }
  }

  // ---------- Devices ----------
  async function loadDevices() {
    const list = $("#device-list");
    list.innerHTML = "<p class='muted'>Carregando…</p>";
    try {
      const devices = await api("/api/devices");
      if (!devices.length) {
        list.innerHTML = "<p class='muted'>Nenhum dispositivo cadastrado.</p>";
        return;
      }
      list.innerHTML = devices.map(d => `
        <div class="device">
          <b>${escapeHtml(d.name)}</b>
          <span>${escapeHtml(d.platform)} · ${escapeHtml(d.owner_label)}</span>
          <small>${d.authorization_confirmed ? "✓ Autorização registrada" : "Pendente"} · ${d.status}</small>
        </div>
      `).join("");
    } catch (ex) {
      list.innerHTML = `<p class="error">${escapeHtml(ex.message)}</p>`;
    }
  }

  $("#btn-add-device").addEventListener("click", () => {
    $("#device-form-overlay").hidden = false;
    $("#device-error").hidden = true;
  });
  $("#btn-cancel-device").addEventListener("click", () => {
    $("#device-form-overlay").hidden = true;
  });

  $("#device-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = $("#device-error");
    err.hidden = true;
    if (!$("#dev-auth").checked) {
      err.textContent = "Confirme a autorização.";
      err.hidden = false;
      return;
    }
    try {
      await api("/api/devices", {
        method: "POST",
        body: JSON.stringify({
          name: $("#dev-name").value.trim(),
          platform: $("#dev-platform").value,
          owner_label: $("#dev-owner").value.trim(),
          notes: $("#dev-notes").value.trim(),
          authorization_confirmed: true,
        }),
      });
      $("#device-form").reset();
      $("#device-form-overlay").hidden = true;
      loadDevices();
      loadStats();
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
    }
  });

  // ---------- Audit ----------
  async function loadAudit() {
    const list = $("#audit-list");
    list.innerHTML = "<p class='muted'>Carregando…</p>";
    try {
      const events = await api("/api/audit?limit=40");
      if (!events.length) {
        list.innerHTML = "<p class='muted'>Nenhum evento registrado.</p>";
        return;
      }
      list.innerHTML = events.map(e => `
        <div class="audit-item">
          <b>${escapeHtml(e.action)}</b>
          <span>${escapeHtml(e.actor_email)} · ${escapeHtml(e.resource_type)} ${e.resource_id || ""}</span>
          <small>${new Date(e.created_at).toLocaleString("pt-BR")} · ${escapeHtml(e.detail || "")}</small>
        </div>
      `).join("");
    } catch (ex) {
      list.innerHTML = `<p class="error">${escapeHtml(ex.message)}</p>`;
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // ---------- Boot ----------
  if (token && user) {
    $("#user-name").textContent = user.full_name || user.email;
    show("main-view");
    setTab("dashboard");
  } else {
    show("login-view");
  }
})();
