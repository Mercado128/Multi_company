const API = "";

// ---------- STATE ----------
let token = null;

// ---------- HELPERS ----------
function qs(id) {
  return document.getElementById(id);
}

function show(output) {
  qs("output").textContent = JSON.stringify(output, null, 2);
}

function headers(extra = {}) {
  const h = { "Content-Type": "application/json", ...extra };
  if (token) h["Authorization"] = "Bearer " + token;
  const companyId = qs("companyId").value;
  if (companyId) h["X-Company-Id"] = companyId;
  return h;
}

// ---------- AUTH ----------
async function register() {
  const body = {
    email: qs("email").value,
    password: qs("password").value,
    full_name: qs("fullName").value,
  };

  const r = await fetch("/auth/register", {
    method: "POST",
    headers: headers(),
    body: JSON.stringify(body),
  });

  show(await r.json());
}

async function login() {
  const body = {
    email: qs("email").value,
    password: qs("password").value,
  };

  const r = await fetch("/auth/login", {
    method: "POST",
    headers: headers(),
    body: JSON.stringify(body),
  });

  const data = await r.json();
  if (data.access_token) {
    token = data.access_token;
    qs("status").textContent = "connecté";
  }

  show(data);
}

function logout() {
  token = null;
  qs("status").textContent = "déconnecté";
  show({ message: "Logged out" });
}

// ---------- API CALLS ----------
async function callGET(path) {
  const r = await fetch(path, { headers: headers() });
  show(await r.json());
}

// ---------- BIND ----------
window.onload = () => {
  qs("btnRegister").onclick = register;
  qs("btnLogin").onclick = login;
  qs("btnLogout").onclick = logout;

  qs("btnHealth").onclick = () => callGET("/health");
  qs("btnMe").onclick = () => callGET("/users/me");
  qs("btnCompanies").onclick = () => callGET("/companies");
  qs("btnProjects").onclick = () => callGET("/projects");
  qs("btnTasks").onclick = () => callGET("/tasks");
};
