/* Global UI helpers: theme toggle, toast notifications, API calls, student switcher, demo data */

(function () {
  const savedTheme = localStorage.getItem("studyplanner_theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);
})();

function toggleTheme() {
  const current = document.documentElement.getAttribute("data-theme") || "light";
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("studyplanner_theme", next);
  const label = document.getElementById("themeLabel");
  if (label) label.textContent = next === "dark" ? "Light Mode" : "Dark Mode";
  window.dispatchEvent(new CustomEvent("themeChanged", { detail: next }));
}

function toggleSidebar() {
  const sb = document.getElementById("sidebar");
  if (sb) sb.classList.toggle("open");
}

function showToast(message, type = "info") {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3800);
}

async function apiRequest(url, options = {}) {
  const resp = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(data.error || `Request failed (${resp.status})`);
  }
  return data;
}

async function switchStudent(studentId) {
  if (!studentId) return;
  try {
    await apiRequest("/api/students/select", {
      method: "POST",
      body: JSON.stringify({ student_id: Number(studentId) }),
    });
    showToast("Switched active student profile", "success");
    setTimeout(() => window.location.reload(), 300);
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function loadDemoData() {
  try {
    const res = await apiRequest("/api/demo/load", { method: "POST" });
    showToast(res.message || "Demo data loaded!", "success");
    setTimeout(() => window.location.reload(), 450);
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function resetDemoData() {
  try {
    const res = await apiRequest("/api/demo/reset", { method: "POST" });
    showToast(res.message || "Demo data reset!", "success");
    setTimeout(() => window.location.reload(), 450);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add("open");
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove("open");
}

async function submitRegisterStudent(e) {
  e.preventDefault();
  const form = e.target;
  const payload = {
    name: form.name.value,
    roll_number: form.roll_number.value,
    email: form.email.value,
    semester: Number(form.semester.value),
    branch: form.branch.value,
    daily_target_hours: Number(form.daily_target_hours.value),
  };
  try {
    const res = await apiRequest("/api/students", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showToast(res.message, "success");
    closeModal("studentModal");
    setTimeout(() => window.location.reload(), 400);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

document.addEventListener("DOMContentLoaded", () => {
  const theme = document.documentElement.getAttribute("data-theme") || "light";
  const label = document.getElementById("themeLabel");
  if (label) label.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
});
