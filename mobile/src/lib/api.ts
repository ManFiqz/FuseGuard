import * as SecureStore from 'expo-secure-store';

// Your machine's Wi-Fi IPv4 address (from `ipconfig` -> Wireless LAN adapter Wi-Fi).
// Your phone must be on the same Wi-Fi network for this to work.
const API_BASE_URL = 'http://10.198.162.148:5000';

const ACCESS_TOKEN_KEY = 'fuseguard_access_token';
const REFRESH_TOKEN_KEY = 'fuseguard_refresh_token';

let accessToken: string | null = null;

export type RoomBreaker = {
  id: string;
  name: string;
  status: 'ON' | 'TRIPPED' | 'UNKNOWN';
};

export type Room = {
  id: string;
  floor: number;
  name: string;
  status: 'Normal' | 'Tripped';
  breakers: RoomBreaker[];
  lastUpdated: string;
};

export type Alert = {
  id: string;
  room: string;
  breaker: string | null;
  severity: string;
  title: string;
  summary: string | null;
  status: 'open' | 'acknowledged' | 'resolved';
  time: string;
};

export type AuthUser = {
  id: number;
  name: string;
  email: string;
  role: 'manager' | 'technician' | 'frontdesk';
  floors: number[];
};

/** Restore a previously-stored token into memory. Call once on app start. */
export async function loadStoredToken() {
  accessToken = await SecureStore.getItemAsync(ACCESS_TOKEN_KEY);
  return accessToken;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string> | undefined) ?? {}),
  };
  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  } catch {
    throw new Error('Could not reach the FuseGuard server. Check the API_BASE_URL in src/lib/api.ts and that your phone is on the same network.');
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({}) as Record<string, unknown>);
    const message = typeof body.error === 'string' ? body.error : `Request failed (${res.status})`;
    throw new Error(message);
  }

  return res.json() as Promise<T>;
}

export async function login(email: string, password: string): Promise<AuthUser> {
  const data = await request<{ access_token: string; refresh_token: string; user: AuthUser }>(
    '/api/auth/login',
    { method: 'POST', body: JSON.stringify({ email, password }) },
  );
  accessToken = data.access_token;
  await SecureStore.setItemAsync(ACCESS_TOKEN_KEY, data.access_token);
  await SecureStore.setItemAsync(REFRESH_TOKEN_KEY, data.refresh_token);
  return data.user;
}

export async function logout() {
  accessToken = null;
  await SecureStore.deleteItemAsync(ACCESS_TOKEN_KEY);
  await SecureStore.deleteItemAsync(REFRESH_TOKEN_KEY);
}

export function getMe() {
  return request<AuthUser>('/api/auth/me');
}

export function getRooms() {
  return request<Room[]>('/api/rooms');
}

export type BreakerHistoryReport = {
  id: number;
  causeCategory: string;
  narrative: string;
  submittedBy: string | null;
  submittedAt: string;
  status: 'pending_review' | 'approved' | 'rejected';
};

export function getBreakerHistory(roomId: string, breakerLabel: string) {
  return request<{ reports: BreakerHistoryReport[] }>(
    `/api/rooms/${roomId}/breakers/${breakerLabel}/history`,
  );
}

export function getAlerts(status: 'open' | 'acknowledged' | 'resolved' | 'all' = 'open') {
  return request<Alert[]>(`/api/alerts?status=${status}`);
}

function numericAlertId(alertId: string) {
  return parseInt(alertId.replace('AL-', ''), 10);
}

export function acknowledgeAlert(alertId: string) {
  return request<Alert>(`/api/alerts/${numericAlertId(alertId)}/acknowledge`, { method: 'PATCH' });
}

// Note: alerts can no longer be resolved directly from the mobile app — every
// resolution must go through submitIncidentReport below, which files the
// mandatory incident report and resolves the alert as part of the same
// request. This mirrors the same gate enforced on web.

export type IncidentReportPayload = {
  causeCategory: string;
  narrative: string;
  actionsTaken: string;
  partsUsed?: string;
  safetyObservations?: string;
  recommendations?: string;
  guestImpact?: boolean;
  guestImpactNotes?: string;
  downtimeMinutes?: number;
};

export function submitIncidentReport(alertId: string, payload: IncidentReportPayload) {
  return request<{ alert: Alert; report: unknown }>(
    `/api/alerts/${numericAlertId(alertId)}/report`,
    { method: 'POST', body: JSON.stringify(payload) },
  );
}
