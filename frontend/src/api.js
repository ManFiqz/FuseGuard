import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  timeout: 7000,
});

// Attach the JWT access token to every request
API.interceptors.request.use((config) => {
  const token = localStorage.getItem("fg_access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// On 401: try to refresh the access token once, then redirect to login
API.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refreshToken = localStorage.getItem("fg_refresh_token");
        const res = await axios.post("/api/auth/refresh", {}, {
          headers: { Authorization: `Bearer ${refreshToken}` },
        });
        const newToken = res.data.access_token;
        localStorage.setItem("fg_access_token", newToken);
        original.headers.Authorization = `Bearer ${newToken}`;
        return API(original);
      } catch {
        localStorage.removeItem("fg_access_token");
        localStorage.removeItem("fg_refresh_token");
        localStorage.removeItem("fg_user");
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

export async function fetchSummary() {
  const res = await API.get("/summary");
  return res.data;
}

export async function fetchRooms() {
  const res = await API.get("/rooms");
  return res.data;
}

export async function fetchRoom(id) {
  const res = await API.get(`/rooms/${id}`);
  return res.data;
}

export async function updateRoom(id, data) {
  const res = await API.patch(`/rooms/${id}`, data);
  return res.data;
}

export async function fetchAlerts({ status = "open", room = "" } = {}) {
  const params = new URLSearchParams({ status });
  if (room) params.append("room", room);
  const res = await API.get(`/alerts?${params}`);
  return res.data;
}

export async function acknowledgeAlert(id) {
  const res = await API.patch(`/alerts/${id}/acknowledge`);
  return res.data;
}

// Note: alerts can no longer be resolved directly — every resolution must go
// through submitIncidentReport below, which resolves the alert as part of
// filing the report.

// ── Incident reports ─────────────────────────────────────────────────────────

export async function submitIncidentReport(alertId, payload) {
  const res = await API.post(`/alerts/${alertId}/report`, payload);
  return res.data;
}

export async function fetchIncidentReports({ status = "all", room = "" } = {}) {
  const params = new URLSearchParams({ status });
  if (room) params.append("room", room);
  const res = await API.get(`/incident-reports?${params}`);
  return res.data;
}

export async function fetchIncidentReport(id) {
  const res = await API.get(`/incident-reports/${id}`);
  return res.data;
}

export async function reviewIncidentReport(id, decision, notes = "") {
  const res = await API.patch(`/incident-reports/${id}/review`, { decision, notes });
  return res.data;
}

export async function uploadIncidentPhoto(id, file) {
  const form = new FormData();
  form.append("photo", file);
  const res = await API.post(`/incident-reports/${id}/photos`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}

export function incidentPhotoUrl(filename) {
  const base = import.meta.env.VITE_API_BASE_URL || "/api";
  return `${base}/incident-reports/photos/${filename}`;
}

export async function exportIncidentReportPdf(id, alertId) {
  const res = await API.get(`/incident-reports/${id}/export`, { responseType: "blob" });
  const url = URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = `incident-report-${alertId || id}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}

// ── Maintenance history ──────────────────────────────────────────────────────

export async function fetchBreakerHistory(roomId, breakerLabel) {
  const res = await API.get(`/rooms/${roomId}/breakers/${breakerLabel}/history`);
  return res.data;
}

// ── Staff ─────────────────────────────────────────────────────────────────────

export async function fetchStaff() {
  const res = await API.get("/staff");
  return res.data;
}

export async function createStaff(data) {
  const res = await API.post("/staff", data);
  return res.data;
}

export async function updateStaff(id, data) {
  const res = await API.patch(`/staff/${id}`, data);
  return res.data;
}

export async function deleteStaff(id) {
  const res = await API.delete(`/staff/${id}`);
  return res.data;
}

// ── Settings ─────────────────────────────────────────────────────────────────

export async function fetchSettings() {
  const res = await API.get("/settings");
  return res.data;
}

export async function saveSettings(patch) {
  const res = await API.patch("/settings", patch);
  return res.data;
}

export async function fetchSystemInfo() {
  const res = await API.get("/settings/system-info");
  return res.data;
}

// ── Reports ──────────────────────────────────────────────────────────────────

export async function fetchReportEvents({ page = 1, room = "" } = {}) {
  const params = new URLSearchParams({ page, per_page: 20 });
  if (room) params.append("room", room);
  const res = await API.get(`/reports/events?${params}`);
  return res.data;
}

export async function fetchTopRooms() {
  const res = await API.get("/reports/top-rooms");
  return res.data;
}

export async function fetchTopBreakers() {
  const res = await API.get("/reports/top-breakers");
  return res.data;
}

export async function downloadReport(format) {
  const res = await API.get(`/reports/export?format=${format}`, {
    responseType: "blob",
  });
  const ext  = format === "pdf" ? "pdf" : "xlsx";
  const mime = format === "pdf"
    ? "application/pdf"
    : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
  const url = URL.createObjectURL(new Blob([res.data], { type: mime }));
  const a   = document.createElement("a");
  a.href     = url;
  a.download = `fuseguard-report.${ext}`;
  a.click();
  URL.revokeObjectURL(url);
}

export default API;
