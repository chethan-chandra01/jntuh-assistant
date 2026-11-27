// All communication with the FastAPI backend lives here, so pages/components never build URLs themselves.
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

const REQUEST_TIMEOUT_MS = 60000;

// Turn FastAPI error bodies ({detail: "..."} or validation arrays) into a readable message
function extractErrorMessage(body, status) {
  const detail = body && body.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) return detail[0].msg || "Invalid request.";
  return `Request failed (status ${status}).`;
}

async function request(path, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...options, signal: controller.signal });
  } catch (err) {
    if (err.name === "AbortError") throw new Error("The request took too long. Please try again.");
    throw new Error("Cannot reach the server. Please check that the backend is running.");
  } finally {
    clearTimeout(timer);
  }

  let body = null;
  try {
    body = await response.json();
  } catch {
    /* non-JSON response */
  }

  if (!response.ok) throw new Error(extractErrorMessage(body, response.status));
  return body;
}

// POST /api/chat  ->  { answer, sources: [{ source_file, page, similarity_score }] }
export function sendChatMessage(question, topK) {
  const payload = { question };
  if (topK) payload.top_k = topK; // optional - backend default is used otherwise
  return request("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

// GET /health  ->  { status: "ok", ... }
export function checkHealth() {
  return request("/health");
}
