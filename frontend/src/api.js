const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed with status ${res.status}`);
  }
  return data;
}

export const ingestItem = (payload) =>
  request("/ingest", { method: "POST", body: JSON.stringify(payload) });

export const fetchItems = () => request("/items");

export const queryInbox = (question) =>
  request("/query", { method: "POST", body: JSON.stringify({ question }) });
