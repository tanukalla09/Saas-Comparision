/**
 * auth.js — SaaS Stack 2026
 * All auth goes through the Python server API.
 * Token stored in sessionStorage (clears on tab close).
 */

const API = window.location.origin;

// ── signup ────────────────────────────────────────────────────────────────────
export async function signup({ name, email, password }) {
  const res  = await fetch(`${API}/api/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password })
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Signup failed");
  return data;
}

// ── login ─────────────────────────────────────────────────────────────────────
export async function login({ email, password }) {
  const res  = await fetch(`${API}/api/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Login failed");
  sessionStorage.setItem("token", data.token);
  sessionStorage.setItem("role",  data.role);
  sessionStorage.setItem("name",  data.name || "");
  return data;
}

// ── logout ────────────────────────────────────────────────────────────────────
export async function logout() {
  const token = sessionStorage.getItem("token");
  if (token) {
    await fetch(`${API}/api/logout`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token })
    }).catch(() => {});
  }
  sessionStorage.clear();
  location.href = "login.html";
}

// ── requireUser ───────────────────────────────────────────────────────────────
// Call at top of index.html — hides page until session is verified,
// then reveals it. Redirects to login if invalid.
export async function requireUser() {
  const token = sessionStorage.getItem("token");
  if (!token) {
    location.href = "login.html";
    return null;
  }
  try {
    const res  = await fetch(`${API}/api/verify?token=${encodeURIComponent(token)}`);
    if (!res.ok) {
      sessionStorage.clear();
      location.href = "login.html";
      return null;
    }
    const data = await res.json();
    if (!data.valid) {
      sessionStorage.clear();
      location.href = "login.html";
      return null;
    }
    return data;
  } catch {
    sessionStorage.clear();
    location.href = "login.html";
    return null;
  }
}

// ── requireAdmin ──────────────────────────────────────────────────────────────
export async function requireAdmin() {
  const token = sessionStorage.getItem("token");
  const role  = sessionStorage.getItem("role");
  if (!token || role !== "admin") {
    location.href = "login.html";
    return null;
  }
  try {
    const res  = await fetch(`${API}/api/verify?token=${encodeURIComponent(token)}`);
    if (!res.ok) {
      sessionStorage.clear();
      location.href = "login.html";
      return null;
    }
    const data = await res.json();
    if (!data.valid || data.role !== "admin") {
      sessionStorage.clear();
      location.href = "login.html";
      return null;
    }
    return data;
  } catch {
    sessionStorage.clear();
    location.href = "login.html";
    return null;
  }
}

// ── admin data ────────────────────────────────────────────────────────────────
export async function fetchAdminUsers() {
  const token = sessionStorage.getItem("token");
  const res   = await fetch(`${API}/api/admin/users?token=${encodeURIComponent(token)}`);
  if (!res.ok) throw new Error("Unauthorized");
  return res.json();
}

export async function fetchAdminStats() {
  const token = sessionStorage.getItem("token");
  const res   = await fetch(`${API}/api/admin/stats?token=${encodeURIComponent(token)}`);
  if (!res.ok) throw new Error("Unauthorized");
  return res.json();
}

// ── helpers ───────────────────────────────────────────────────────────────────
export const getToken = () => sessionStorage.getItem("token");
export const getRole  = () => sessionStorage.getItem("role");
export const getName  = () => sessionStorage.getItem("name");