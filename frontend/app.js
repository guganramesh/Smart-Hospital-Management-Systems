const API = "";
const state = {
  token: localStorage.getItem("hospital_token"),
  user: JSON.parse(localStorage.getItem("hospital_user") || "null"),
  page: "dashboard",
};

const app = document.getElementById("app");
const toast = document.getElementById("toast");

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;",
  }[char]));
}

function notify(message, error = false) {
  toast.textContent = message;
  toast.className = `toast show${error ? " error" : ""}`;
  setTimeout(() => toast.className = "toast", 2600);
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(`${API}${path}`, { ...options, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

function saveSession(token, user) {
  state.token = token;
  state.user = user;
  localStorage.setItem("hospital_token", token);
  localStorage.setItem("hospital_user", JSON.stringify(user));
}

function logout() {
  localStorage.removeItem("hospital_token");
  localStorage.removeItem("hospital_user");
  state.token = null;
  state.user = null;
  renderAuth("login");
}

function renderAuth(mode = "login") {
  app.innerHTML = `
    <main class="auth-page">
      <section class="auth-panel">
        <div class="brand"><span class="brand-mark">+</span><span>Smart Hospital</span></div>
        <h1>${mode === "login" ? "Welcome back" : "Create account"}</h1>
        <p class="subtitle">${mode === "login" ? "Sign in to manage your hospital workspace." : "Register a patient or staff account."}</p>
        <form id="auth-form" class="form-grid">
          ${mode === "register" ? `
            <div class="field"><label>Full name</label><input name="name" required autocomplete="name"></div>
            <div class="field"><label>Account role</label><select name="role">
              <option value="patient">Patient</option><option value="doctor">Doctor</option>
              <option value="admin">Administrator</option><option value="pharmacist">Pharmacist</option>
              <option value="lab_technician">Laboratory Technician</option>
            </select></div>` : ""}
          <div class="field"><label>Email address</label><input name="email" type="email" required autocomplete="email"></div>
          <div class="field"><label>Password</label><input name="password" type="password" minlength="8" required autocomplete="${mode === "login" ? "current-password" : "new-password"}"></div>
          ${mode === "register" ? `<div class="field"><label>Phone <small>(optional)</small></label><input name="phone"></div>` : ""}
          <button class="btn" type="submit">${mode === "login" ? "Sign in" : "Create account"}</button>
        </form>
        <div class="auth-switch">${mode === "login" ? "New to Smart Hospital?" : "Already have an account?"}
          <button class="text-btn" id="auth-switch">${mode === "login" ? "Create account" : "Sign in"}</button>
        </div>
      </section>
      <aside class="auth-showcase">
        <h2>Connected care, every step of the way.</h2>
        <p>Appointments, clinical records, pharmacy, laboratories, and billing in one secure workspace.</p>
      </aside>
    </main>`;

  document.getElementById("auth-switch").onclick = () => renderAuth(mode === "login" ? "register" : "login");
  document.getElementById("auth-form").onsubmit = async event => {
    event.preventDefault();
    const button = event.currentTarget.querySelector("button");
    button.disabled = true;
    const form = new FormData(event.currentTarget);
    try {
      if (mode === "register") {
        await api("/api/auth/register", {
          method: "POST", body: JSON.stringify(Object.fromEntries(form)),
        });
        notify("Account created. Please sign in.");
        renderAuth("login");
      } else {
        const data = await api("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email: form.get("email"), password: form.get("password") }),
        });
        saveSession(data.access_token, data.user);
        renderShell();
      }
    } catch (error) {
      notify(error.message, true);
      button.disabled = false;
    }
  };
}

const navItems = [
  ["dashboard", "⌂", "Dashboard"],
  ["appointments", "◷", "Appointments"],
  ["patients", "♙", "Patients"],
  ["doctors", "✚", "Doctors"],
  ["pharmacy", "▣", "Pharmacy"],
  ["billing", "₹", "Billing"],
];

function renderShell() {
  const name = state.user?.name || "User";
  app.innerHTML = `
    <main class="shell">
      <aside class="sidebar">
        <div class="brand"><span class="brand-mark">+</span><span>Smart Hospital</span></div>
        <nav>${navItems.map(([page, icon, label]) =>
          `<button class="nav-item ${state.page === page ? "active" : ""}" data-page="${page}">
            <span>${icon}</span><span>${label}</span>
          </button>`).join("")}</nav>
      </aside>
      <section class="main">
        <header class="topbar">
          <h2 id="page-title">Dashboard</h2>
          <div class="user-chip">
            <div><strong>${escapeHtml(name)}</strong><br><small>${escapeHtml(state.user?.role || "")}</small></div>
            <div class="avatar">${escapeHtml(name.charAt(0).toUpperCase())}</div>
            <button class="text-btn" id="logout">Logout</button>
          </div>
        </header>
        <div class="content" id="content"><div class="empty">Loading...</div></div>
      </section>
    </main>`;

  document.querySelectorAll("[data-page]").forEach(button =>
    button.onclick = () => navigate(button.dataset.page));
  document.getElementById("logout").onclick = logout;
  navigate(state.page);
}

function navigate(page) {
  state.page = page;
  document.querySelectorAll("[data-page]").forEach(button =>
    button.classList.toggle("active", button.dataset.page === page));
  const item = navItems.find(([key]) => key === page);
  document.getElementById("page-title").textContent = item ? item[2] : "Dashboard";
  const renderers = { dashboard: renderDashboard, appointments: renderAppointments,
    patients: renderPatients, doctors: renderDoctors, pharmacy: renderPharmacy,
    billing: renderBilling };
  (renderers[page] || renderDashboard)();
}

function table(headers, rows, empty = "No records found") {
  if (!rows.length) return `<div class="empty">${empty}</div>`;
  return `<div class="table-wrap"><table><thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead>
    <tbody>${rows.join("")}</tbody></table></div>`;
}

async function renderDashboard() {
  const content = document.getElementById("content");
  content.innerHTML = `<div class="stats" id="stats"></div><section class="card section-card" id="appointments-preview"></section>`;
  try {
    if (state.user.role === "admin") {
      const stats = await api("/api/reports/dashboard");
      document.getElementById("stats").innerHTML = `
        ${stat("Patients", stats.patients)}${stat("Appointments", stats.appointments)}
        ${stat("Today", stats.appointments_today)}${stat("Pending bills", stats.pending_invoices)}`;
    } else {
      const appointments = await api("/api/appointments");
      document.getElementById("stats").innerHTML =
        `${stat("Appointments", appointments.length)}${stat("Scheduled", appointments.filter(a => a.status === "scheduled").length)}
        ${stat("Completed", appointments.filter(a => a.status === "completed").length)}${stat("Account", state.user.role)}`;
    }
  } catch (error) {
    notify(error.message, true);
  }
  try {
    const appointments = await api("/api/appointments");
    document.getElementById("appointments-preview").innerHTML = `
      <div class="section-head"><h3>Recent appointments</h3><button class="btn" id="new-appointment">New appointment</button></div>
      ${table(["Patient", "Doctor", "Date", "Status"], appointments.slice(0, 8).map(a =>
        `<tr><td>${escapeHtml(a.patient_name)}</td><td>${escapeHtml(a.doctor_name)}</td>
        <td>${escapeHtml(a.scheduled_at?.replace("T", " ").slice(0, 16))}</td>
        <td><span class="badge ${escapeHtml(a.status)}">${escapeHtml(a.status)}</span></td></tr>`))}`;
    document.getElementById("new-appointment").onclick = openAppointmentModal;
  } catch (error) {
    document.getElementById("appointments-preview").innerHTML = `<div class="empty">${escapeHtml(error.message)}</div>`;
  }
}

function stat(label, value) {
  return `<div class="card stat-card"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong></div>`;
}

async function renderAppointments() {
  const content = document.getElementById("content");
  content.innerHTML = `<section class="card section-card"><div class="section-head"><h3>Appointments</h3>
    <button class="btn" id="new-appointment">Book appointment</button></div><div id="appointment-list" class="empty">Loading...</div></section>`;
  document.getElementById("new-appointment").onclick = openAppointmentModal;
  try {
    const appointments = await api("/api/appointments");
    document.getElementById("appointment-list").outerHTML = table(
      ["Patient", "Doctor", "Date & time", "Reason", "Status", "Action"],
      appointments.map(a => `<tr><td>${escapeHtml(a.patient_name)}</td><td>${escapeHtml(a.doctor_name)}</td>
        <td>${escapeHtml(a.scheduled_at?.replace("T", " ").slice(0, 16))}</td><td>${escapeHtml(a.reason)}</td>
        <td><span class="badge ${escapeHtml(a.status)}">${escapeHtml(a.status)}</span></td>
        <td>${a.status !== "cancelled" ? `<button class="btn btn-danger cancel-appt" data-id="${a.id}">Cancel</button>` : "-"}</td></tr>`));
    document.querySelectorAll(".cancel-appt").forEach(button => button.onclick = async () => {
      if (!confirm("Cancel this appointment?")) return;
      try {
        await api(`/api/appointments/${button.dataset.id}/cancel`, { method: "POST", body: "{}" });
        notify("Appointment cancelled");
        renderAppointments();
      } catch (error) { notify(error.message, true); }
    });
  } catch (error) {
    document.getElementById("appointment-list").textContent = error.message;
  }
}

async function openAppointmentModal() {
  let doctors = [], patients = [];
  try {
    doctors = await api("/api/doctors");
    if (["admin", "doctor"].includes(state.user.role)) patients = await api("/api/patients");
  } catch (error) { notify(error.message, true); return; }

  const patientField = ["admin", "doctor"].includes(state.user.role)
    ? `<div class="field"><label>Patient</label><select name="patient_id" required>${patients.map(p =>
      `<option value="${p.id}">${escapeHtml(p.name)}</option>`).join("")}</select></div>`
    : "";
  showModal("Book appointment", `
    <form id="appointment-form" class="form-grid">
      ${patientField}
      <div class="field"><label>Doctor</label><select name="doctor_id" required>${doctors.map(d =>
        `<option value="${d.id}">${escapeHtml(d.name)} - ${escapeHtml(d.specialization)}</option>`).join("")}</select></div>
      <div class="field"><label>Date and time</label><input name="scheduled_at" type="datetime-local" required></div>
      <div class="field"><label>Reason</label><textarea name="reason" rows="3"></textarea></div>
      <div class="actions"><button type="button" class="btn btn-secondary" id="modal-close">Close</button>
        <button type="submit" class="btn">Book appointment</button></div>
    </form>`);
  document.getElementById("modal-close").onclick = closeModal;
  document.getElementById("appointment-form").onsubmit = async event => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    let patientId = form.get("patient_id");
    if (!patientId) {
      try {
        const patient = await api("/api/patients/me");
        patientId = patient.id;
      } catch (_) {
        patientId = null;
      }
    }
    if (!patientId) {
      notify("A patient profile could not be found for this account.", true);
      return;
    }
    try {
      await api("/api/appointments", { method: "POST", body: JSON.stringify({
        patient_id: Number(patientId), doctor_id: Number(form.get("doctor_id")),
        scheduled_at: form.get("scheduled_at"), reason: form.get("reason"),
      }) });
      closeModal();
      notify("Appointment booked");
      navigate(state.page);
    } catch (error) { notify(error.message, true); }
  };
}

async function renderPatients() {
  const content = document.getElementById("content");
  content.innerHTML = `<section class="card section-card"><div class="section-head"><h3>Patient directory</h3></div>
    <div id="patient-list" class="empty">Loading...</div></section>`;
  try {
    const patients = await api("/api/patients");
    document.getElementById("patient-list").outerHTML = table(
      ["Name", "Email", "Phone", "Gender", "Medical history"],
      patients.map(p => `<tr><td>${escapeHtml(p.name)}</td><td>${escapeHtml(p.email)}</td>
        <td>${escapeHtml(p.phone)}</td><td>${escapeHtml(p.gender)}</td>
        <td>${escapeHtml(p.medical_history || "-")}</td></tr>`));
  } catch (error) {
    document.getElementById("patient-list").textContent = error.message;
  }
}

async function renderDoctors() {
  const content = document.getElementById("content");
  content.innerHTML = `<section class="card section-card"><div class="section-head"><h3>Doctors</h3></div>
    <div id="doctor-list" class="empty">Loading...</div></section>`;
  const doctors = await api("/api/doctors");
  document.getElementById("doctor-list").outerHTML = table(
    ["Name", "Specialization", "Qualification", "Experience", "Fee", "Status"],
    doctors.map(d => `<tr><td>${escapeHtml(d.name)}</td><td>${escapeHtml(d.specialization)}</td>
      <td>${escapeHtml(d.qualification || "-")}</td><td>${escapeHtml(d.experience_years)} years</td>
      <td>₹${escapeHtml(d.consultation_fee)}</td><td><span class="badge">${d.is_available ? "Available" : "Unavailable"}</span></td></tr>`));
}

async function renderPharmacy() {
  const content = document.getElementById("content");
  content.innerHTML = `<section class="card section-card"><div class="section-head"><h3>Medicine inventory</h3></div>
    <div id="medicine-list" class="empty">Loading...</div></section>`;
  const medicines = await api("/api/pharmacy/medicines");
  document.getElementById("medicine-list").outerHTML = table(
    ["Medicine", "Category", "Manufacturer", "Stock", "Price", "Expiry"],
    medicines.map(m => `<tr><td>${escapeHtml(m.name)}</td><td>${escapeHtml(m.category)}</td>
      <td>${escapeHtml(m.manufacturer)}</td><td>${escapeHtml(m.stock_quantity)}</td>
      <td>₹${escapeHtml(m.unit_price)}</td><td>${escapeHtml(m.expiry_date || "-")}</td></tr>`));
}

async function renderBilling() {
  const content = document.getElementById("content");
  content.innerHTML = `<section class="card section-card"><div class="section-head"><h3>Invoices</h3></div>
    <div id="invoice-list" class="empty">Loading...</div></section>`;
  const invoices = await api("/api/billing/invoices");
  document.getElementById("invoice-list").outerHTML = table(
    ["Invoice", "Patient", "Amount", "Status", "Due date"],
    invoices.map(i => `<tr><td>#${i.id}</td><td>${escapeHtml(i.patient_id)}</td>
      <td>₹${escapeHtml(i.amount)}</td><td><span class="badge ${escapeHtml(i.status)}">${escapeHtml(i.status)}</span></td>
      <td>${escapeHtml(i.due_date || "-")}</td></tr>`));
}

function showModal(title, body) {
  closeModal();
  const backdrop = document.createElement("div");
  backdrop.className = "modal-backdrop";
  backdrop.innerHTML = `<div class="modal"><h3>${escapeHtml(title)}</h3>${body}</div>`;
  backdrop.onclick = event => { if (event.target === backdrop) closeModal(); };
  document.body.appendChild(backdrop);
}

function closeModal() {
  document.querySelector(".modal-backdrop")?.remove();
}

if (state.token && state.user) {
  renderShell();
} else {
  renderAuth("login");
}
