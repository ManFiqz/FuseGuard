import { useEffect, useState } from "react";
import { fetchAlerts, acknowledgeAlert, resolveAlert } from "../api";
import { useSocket } from "../hooks/useSocket";

export default function AlertCenter() {
  const [alerts, setAlerts] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    let mounted = true;
    fetchAlerts()
      .then((a) => { if (mounted) setAlerts(a || []); })
      .catch(() => { if (mounted) setAlerts([]); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  // Real-time: push new alerts in and remove resolved ones
  useSocket({
    new_alert: (alert) => setAlerts((prev) => [alert, ...prev]),
    alert_resolved: ({ id }) => {
      setAlerts((prev) => prev.filter((a) => a.id !== id));
      setSelected((s) => (s?.id === id ? null : s));
    },
    breaker_update: (updatedRoom) => {
      // Reflect breaker status change in any selected alert summary
      setSelected((s) =>
        s && s.room === updatedRoom.id
          ? { ...s, _roomStatus: updatedRoom.status }
          : s
      );
    },
  });

  async function handleAcknowledge(alert) {
    setActionError("");
    try {
      // Extract numeric ID from "AL-0001"
      const numId = parseInt(alert.id.replace("AL-", ""), 10);
      const updated = await acknowledgeAlert(numId);
      setAlerts((prev) => prev.map((a) => (a.id === alert.id ? updated : a)));
      if (selected?.id === alert.id) setSelected(updated);
    } catch {
      setActionError("Could not acknowledge alert. Please try again.");
    }
  }

  async function handleResolve(alert) {
    setActionError("");
    try {
      const numId = parseInt(alert.id.replace("AL-", ""), 10);
      await resolveAlert(numId);
      setAlerts((prev) => prev.filter((a) => a.id !== alert.id));
      if (selected?.id === alert.id) setSelected(null);
    } catch {
      setActionError("Could not resolve alert. Please try again.");
    }
  }

  async function handleAcknowledgeAll() {
    setActionError("");
    const openAlerts = alerts.filter((a) => a.status === "open");
    try {
      await Promise.all(
        openAlerts.map((a) => acknowledgeAlert(parseInt(a.id.replace("AL-", ""), 10)))
      );
      setAlerts((prev) =>
        prev.map((a) => (a.status === "open" ? { ...a, status: "acknowledged" } : a))
      );
      if (selected?.status === "open") setSelected((s) => ({ ...s, status: "acknowledged" }));
    } catch {
      setActionError("Could not acknowledge all alerts.");
    }
  }

  if (loading) return <div className="content">Loading alerts…</div>;

  return (
    <div className="alert-center-page" style={{ display: "flex", gap: 12 }}>
      <div style={{ flex: 1 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <h2>Alert Center</h2>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            {actionError && <span style={{ color: "#e74c3c", fontSize: 13 }}>{actionError}</span>}
            <button className="btn" onClick={handleAcknowledgeAll}>Acknowledge All</button>
          </div>
        </div>

        <ul className="alert-list card" style={{ padding: 0 }}>
          {alerts.length === 0 && (
            <li className="muted" style={{ padding: 12 }}>No active alerts</li>
          )}
          {alerts.map((a) => (
            <li
              key={a.id}
              className={`alert ${a.severity?.toLowerCase()}`}
              style={{ padding: 12, display: "flex", justifyContent: "space-between", alignItems: "flex-start", cursor: "pointer" }}
              onClick={() => setSelected(a)}
            >
              <div>
                <div style={{ fontWeight: 700 }}>{a.title}</div>
                <div style={{ fontSize: 13 }}>
                  <strong>{a.room}</strong> · {a.breaker && <span>{a.breaker} · </span>}
                  <span className="muted">{a.time}</span>
                </div>
                <div style={{ marginTop: 6 }} className="muted">{a.summary}</div>
              </div>
              <div style={{ textAlign: "right", flexShrink: 0, marginLeft: 12 }}>
                <div style={{ fontSize: 12, color: "#9fb7d6" }}>{a.severity}</div>
                <div style={{ fontSize: 11, color: "#7a9cbf", marginTop: 2 }}>{a.status}</div>
                <div style={{ marginTop: 8, display: "flex", gap: 6 }}>
                  {a.status === "open" && (
                    <button className="btn" style={{ fontSize: 12 }}
                      onClick={(e) => { e.stopPropagation(); handleAcknowledge(a); }}>
                      Ack
                    </button>
                  )}
                  <button className="btn" style={{ fontSize: 12, background: "#2ecc71" }}
                    onClick={(e) => { e.stopPropagation(); handleResolve(a); }}>
                    Resolve
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <aside style={{ width: 420 }}>
        <div className="card">
          <h3>Alert Details</h3>
          {!selected && <div className="muted">Select an alert to view details</div>}
          {selected && (
            <>
              <div style={{ fontWeight: 700, fontSize: 16 }}>{selected.title}</div>
              <div className="muted">
                Room {selected.room}
                {selected.breaker && ` · ${selected.breaker}`}
                {` · ${selected.time} · `}
                <span style={{ color: selected.severity === "Critical" ? "#e74c3c" : "#f39c12" }}>
                  {selected.severity}
                </span>
              </div>
              <p style={{ marginTop: 8 }}>{selected.summary}</p>

              <h4>Suggested Resolution</h4>
              <ul>
                <li><input type="checkbox" /> Inspect breaker panel in Room {selected.room}</li>
                <li><input type="checkbox" /> Check and reset reed switch {selected.breaker}</li>
                <li><input type="checkbox" /> Confirm circuit restored before resolving</li>
              </ul>

              <div style={{ display: "flex", gap: 8, marginTop: 12, flexWrap: "wrap" }}>
                {selected.status === "open" && (
                  <button className="btn" onClick={() => handleAcknowledge(selected)}>
                    Acknowledge
                  </button>
                )}
                <button className="btn" style={{ background: "#2ecc71" }}
                  onClick={() => handleResolve(selected)}>
                  Mark Resolved
                </button>
                <button className="btn" style={{ background: "#444" }}
                  onClick={() => setSelected(null)}>
                  Close
                </button>
              </div>
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
