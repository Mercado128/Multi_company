const API_BASE = "http://127.0.0.1:5000";
let token = null;

function setStatus(connected) {
    document.getElementById("status").textContent =
        connected ? "● connecté" : "● déconnecté";
}

function show(data) {
    document.getElementById("output").textContent =
        JSON.stringify(data, null, 2);
}

async function register() {
    const res = await fetch(API_BASE + "/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            email: email.value,
            password: password.value,
            full_name: full_name.value
        })
    });

    show(await res.json());
}

async function login() {
    const res = await fetch(API_BASE + "/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            email: email.value,
            password: password.value
        })
    });

    const data = await res.json();
    if (data.access_token) {
        token = data.access_token;
        setStatus(true);
    }
    show(data);
}

function logout() {
    token = null;
    setStatus(false);
    show({ message: "déconnecté" });
}

async function callApi(path) {
    const headers = {};
    if (token) headers["Authorization"] = "Bearer " + token;

    const companyId = document.getElementById("company_id").value;
    if (companyId) headers["X-Company-Id"] = companyId;

    const res = await fetch(API_BASE + path, { headers });
    show(await res.json());
}
