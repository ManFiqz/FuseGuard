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

export async function fetchAlerts() {
  const res = await API.get("/alerts");
  return res.data;
}

export async function acknowledgeAlert(id) {
  const res = await API.patch(`/alerts/${id}/acknowledge`);
  return res.data;
}

export async function resolveAlert(id) {
  const res = await API.patch(`/alerts/${id}/resolve`);
  return res.data;
}

export default API;
