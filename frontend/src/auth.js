const API = "http://localhost:8000";

export async function login(username, password) {
    const form = new FormData();
    form.append("username", username);
    form.append("password", password);
    const res = await fetch(`${API}/api/auth/login`, { method: "POST", body: form });
    if (!res.ok) throw new Error("Invalid credentials");
    const data = await res.json();
    localStorage.setItem("token", data.access_token);
    localStorage.setItem("full_name", data.full_name || "");
    return data;
}

export async function register(username, email, password, fullName) {
    const res = await fetch(`${API}/api/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, email, password, full_name: fullName })
    });
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail);
    }
    return res.json();
}

export function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("full_name");
}

export function getToken() {
    return localStorage.getItem("token");
}

export function isLoggedIn() {
    return !!localStorage.getItem("token");
}

export function getFullName() {
    return localStorage.getItem("full_name") || "";
}
