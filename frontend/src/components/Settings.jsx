import { useEffect, useState } from "react";
import { fetchSettings, saveSettings, fetchSystemInfo, resolveAllAlerts } from "../api";

const DEFAULTS = {
  hotel_name:                "FuseGuard Hotel",
  trip_alert_severity:       "critical",
  auto_resolve_on_reset:     "true",
  alert_repeat_minutes:      "0",
  heartbeat_timeout_seconds: "60",
  offline_alert_enabled:     "true",
};

function Toggle({ value, onChange }) {
  const on = value === "true";
  return (
    <button
      type="button"
      onClick={() => onChange(on ? "false" : "true")}
      style={{
        width: 44, height: 24, borderRadius: 12, border: "none", cursor: "pointer",
        background: on ? "#1f8ef1" : "#2a3a4a", position: "relative", transition: "background 0.2s",
      }}
    >
      <span style={{
        position: "absolute", top: 3, left: on ? 23 : 3,
        width: 18, height: 18, borderRadius: "50%", background: "#fff",
        transition: "left 0.2s",
      }} />
    </button>
  );
}

export default function Settings() {
  const [form,    setForm]    = useState(DEFAULTS);
  const [info,    setInfo]    = useState(null);
  const [status,  setStatus]  = useState("idle"); // idle | saving | saved | error
  const [confirm, setConfirm] = useState(false);
  const [resolving, setResolving] = useState(false);

  useEffect(() => {
    fetchSettings()
      .then((data) => setForm((f) => ({ ...f, ...data })))
      .catch(console.error);
    fetchSystemInfo()
      .then(setInfo)
      .catch(console.error);
  }, []);

  function set(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
    setStatus("idle");
  }

  async function handleSave() {
    setStatus("saving");
    try {
      await saveSettings(form);
      setStatus("saved");
      setTimeout(() => setStatus("idle"), 2500);
    } catch {
      setStatus("error");
    }
  }

  async function handleResolveAll() {
    setResolving(true);
    try {
      const { resolved } = await resolveAllAlerts();
      setConfirm(false);
      setInfo((i) => i ? { ...i, open_alerts: 0, tripped_now: i.tripped_now } : i);
      alert(`${resolved} alert(s) resolved.`);
    } catch {
      alert("Failed to resolve alerts.");
    } finally {
      setResolving(false);
    }
  }

  return (
    <div className="settings-page">
      <h2>System Settings</h2>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, maxWidth: 900 }}>

        {/* ── Alert Behaviour ───────────────────────────────────────────── */}
        <div className="card settings-card">
          <h4 className="settings-section-title">Alert Behaviour</h4>

          <div className="settings-row">
            <div>
              <div className="settings-label">Hotel / Property Name</div>
              <div className="settings-hint">Shown in PDF report headers</div>
            </div>
            <input
              className="settings-input"
              value={form.hotel_name}
              onChange={(e) => set("hotel_name", e.target.value)}
            />
          </div>

          <div className="settings-row">
            <div>
              <div className="settings-label">Trip Alert Severity</div>
              <div className="settings-hint">Severity level created when a breaker trips</div>
            </div>
            <select
              className="settings-input"
              value={form.trip_alert_severity}
              onChange={(e) => set("trip_alert_severity", e.target.value)}
            >
              <option value="critical">Critical</option>
              <option value="warning">Warning</option>
              <option value="info">Info</option>
            </select>
          </div>

          <div className="settings-row">
            <div>
              <div className="settings-label">Auto-Resolve on Reset</div>
              <div className="settings-hint">Resolve alert automatically when breaker resets to ON</div>
            </div>
            <Toggle value={form.auto_resolve_on_reset} onChange={(v) => set("auto_resolve_on_reset", v)} />
          </div>

          <div className="settings-row">
            <div>
              <div className="settings-label">Re-Alert Interval (minutes)</div>
              <div className="settings-hint">Re-notify staff if breaker stays tripped (0 = disabled)</div>
            </div>
            <input
              className="settings-input settings-input--sm"
              type="number" min="0" max="120"
              value={form.alert_repeat_minutes}
              onChange={(e) => set("alert_repeat_minutes", e.target.value)}
            />
          </div>
        </div>

        {/* ── Device & Connectivity ─────────────────────────────────────── */}
        <div className="card settings-card">
          <h4 className="settings-section-title">Device & Connectivity</h4>

          <div className="settings-row">
            <div>
              <div className="settings-label">Heartbeat Timeout (seconds)</div>
              <div className="settings-hint">Seconds before a Pi is considered offline if no heartbeat received</div>
            </div>
            <input
              className="settings-input settings-input--sm"
              type="number" min="10" max="300"
              value={form.heartbeat_timeout_seconds}
              onChange={(e) => set("heartbeat_timeout_seconds", e.target.value)}
            />
          </div>

          <div className="settings-row">
            <div>
              <div className="settings-label">Alert on Pi Offline</div>
              <div className="settings-hint">Create an alert when a room's Pi stops sending heartbeats</div>
            </div>
            <Toggle value={form.offline_alert_enabled} onChange={(v) => set("offline_alert_enabled", v)} />
          </div>

          {/* ── System Info (read-only) ───────────────────────────────── */}
          <hr style={{ margin: "16px 0", borderColor: "rgba(255,255,255,0.06)" }} />
          <h4 className="settings-section-title">System Overview</h4>
          {info ? (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
              {[
                { label: "Rooms Monitored",   value: info.total_rooms },
                { label: "Breakers Monitored", value: info.total_breakers },
                { label: "Currently Tripped",  value: info.tripped_now,  color: info.tripped_now > 0 ? "#ff6b6b" : "#7ed957" },
                { label: "Open Alerts",        value: info.open_alerts,  color: info.open_alerts  > 0 ? "#f39c12" : "#7ed957" },
              ].map(({ label, value, color }) => (
                <div key={label} style={{ background: "#0d1c2e", borderRadius: 6, padding: "10px 12px" }}>
                  <div style={{ fontSize: 11, color: "#7a9cbf", marginBottom: 4 }}>{label}</div>
                  <div style={{ fontSize: 22, fontWeight: 700, color: color || "#e6eef8" }}>{value}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="muted">Loading…</div>
          )}
        </div>
      </div>

      {/* ── Save / Reset row ─────────────────────────────────────────────── */}
      <div style={{ display: "flex", gap: 10, alignItems: "center", marginTop: 16, maxWidth: 900 }}>
        <button className="btn" onClick={handleSave} disabled={status === "saving"}>
          {status === "saving" ? "Saving…" : "Save Settings"}
        </button>
        <button
          className="btn"
          style={{ background: "#2a3a4a" }}
          onClick={() => { setForm(DEFAULTS); setStatus("idle"); }}
        >
          Reset to Defaults
        </button>
        {status === "saved" && <span style={{ color: "#7ed957", fontSize: 13 }}>Settings saved</span>}
        {status === "error" && <span style={{ color: "#e74c3c", fontSize: 13 }}>Save failed — check connection</span>}
      </div>

      {/* ── Danger Zone ──────────────────────────────────────────────────── */}
      <div className="card settings-card" style={{ maxWidth: 900, marginTop: 20, borderColor: "rgba(231,76,60,0.25)", border: "1px solid rgba(231,76,60,0.25)" }}>
        <h4 className="settings-section-title" style={{ color: "#e74c3c" }}>Danger Zone</h4>
        <p className="muted" style={{ marginBottom: 12 }}>
          These actions are immediate and cannot be undone. Manager access only.
        </p>
        {!confirm ? (
          <button
            className="btn"
            style={{ background: "rgba(179,51,51,0.85)" }}
            onClick={() => setConfirm(true)}
          >
            Resolve All Open Alerts
          </button>
        ) : (
          <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
            <span style={{ color: "#f39c12", fontSize: 13 }}>
              This will mark every open alert as resolved. Confirm?
            </span>
            <button
              className="btn"
              style={{ background: "rgba(179,51,51,0.85)" }}
              onClick={handleResolveAll}
              disabled={resolving}
            >
              {resolving ? "Resolving…" : "Yes, Resolve All"}
            </button>
            <button
              className="btn"
              style={{ background: "#2a3a4a" }}
              onClick={() => setConfirm(false)}
            >
              Cancel
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
