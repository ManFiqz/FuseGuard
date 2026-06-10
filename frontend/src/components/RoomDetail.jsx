import { useEffect, useState, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { fetchRoom, fetchAlerts, resolveAlert, fetchReportEvents } from "../api";
import { useSocket } from "../hooks/useSocket";
import { useAuth } from "../auth/AuthContext";

const STATUS_COLOR = { Normal: "#22c55e", Tripped: "#ef4444", Warning: "#f59e0b" };

function BreakerCard({ breaker }) {
  const tripped = breaker.status === "TRIPPED";
  const color = tripped ? "#f87171" : "#4ade80";
  return (
    <div style={{
      width: 110, padding: "14px 10px", borderRadius: 8, textAlign: "center",
      background: tripped ? "rgba(239,68,68,0.1)"  : "rgba(34,197,94,0.07)",
      border:     `1px solid ${tripped ? "rgba(239,68,68,0.35)" : "rgba(34,197,94,0.25)"}`,
      transition: "all 0.2s",
    }}>
      <div style={{ fontSize: 15, fontWeight: 700, color }}>{breaker.name}</div>
      <div style={{ fontSize: 10, color: "var(--text-3)", marginTop: 2 }}>{breaker.id}</div>
      <div style={{
        marginTop: 6, fontSize: 10, fontWeight: 700, letterSpacing: "0.6px",
        textTransform: "uppercase", color,
      }}>
        {tripped ? "Tripped" : "Normal"}
      </div>
      <div style={{
        width: 10, height: 10, borderRadius: "50%", margin: "8px auto 0",
        background: tripped ? "#ef4444" : "#22c55e",
        boxShadow: `0 0 8px ${tripped ? "#ef4444" : "#22c55e"}`,
      }} />
    </div>
  );
}

const SEVERITY_COLOR = { Critical: "#ef4444", Warning: "#f59e0b", Info: "#3b82f6" };
const ASTAT_COLOR    = { open: "#ef4444", acknowledged: "#f59e0b", resolved: "#22c55e" };
const capitalize = s => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;

export default function RoomDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const readOnly = user?.role === "frontdesk";
  const [room,         setRoom]         = useState(null);
  const [history,      setHistory]      = useState([]);
  const [openAlerts,   setOpenAlerts]   = useState([]);
  const [loading,      setLoading]      = useState(true);
  const [resolving,    setResolving]    = useState(false);
  const [resolveMsg,   setResolveMsg]   = useState("");

  const load = useCallback(() => {
    Promise.all([
      fetchRoom(id),
      fetchReportEvents({ room: id, per_page: 10 }),
      fetchAlerts({ status: "open", room: id }),
    ])
      .then(([r, events, open]) => {
        setRoom(r);
        setHistory(events.events ?? []);
        setOpenAlerts(open);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => { load(); }, [load]);

  // Live breaker updates
  useSocket({
    breaker_update: updated => {
      if (updated.id === id) setRoom(updated);
    },
    new_alert: alert => {
      if (alert.room === id) {
        setOpenAlerts(prev => [alert, ...prev]);
        setHistory(prev => [alert, ...prev].slice(0, 10));
      }
    },
    alert_resolved: ({ id: alertId }) => {
      setOpenAlerts(prev => prev.filter(a => a.id !== alertId));
    },
  });

  async function handleResolveAll() {
    if (openAlerts.length === 0) return;
    setResolving(true);
    setResolveMsg("");
    try {
      await Promise.all(
        openAlerts.map(a => resolveAlert(parseInt(a.id.replace("AL-", ""), 10)))
      );
      setOpenAlerts([]);
      setResolveMsg(`${openAlerts.length} alert(s) resolved.`);
      setTimeout(() => setResolveMsg(""), 3000);
      // Refresh history
      fetchReportEvents({ room: id, per_page: 10 })
        .then(e => setHistory(e.events ?? []))
        .catch(() => {});
    } catch {
      setResolveMsg("Failed to resolve some alerts.");
    } finally {
      setResolving(false);
    }
  }

  if (loading) return <div className="muted" style={{ padding: 24 }}>Loading room {id}…</div>;
  if (!room)   return <div className="muted" style={{ padding: 24 }}>Room not found.</div>;

  const trippedCount = (room.breakers ?? []).filter(b => b.status === "TRIPPED").length;
  const statusColor  = STATUS_COLOR[room.status] ?? "#6b8cb5";

  return (
    <div>
      {/* ── Header ────────────────────────────────────────────────────────── */}
      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 20 }}>
        <button
          className="btn btn-secondary"
          style={{ fontSize: 12, padding: "5px 10px" }}
          onClick={() => navigate("/rooms")}
        >
          ← Back
        </button>
        <div style={{ flex: 1 }}>
          <h2 style={{ marginBottom: 2 }}>Room {room.id}</h2>
          <p className="muted">Floor {room.floor} · {room.name}</p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {resolveMsg && (
            <span style={{ fontSize: 13, color: "#22c55e" }}>{resolveMsg}</span>
          )}
          {!readOnly && (
            <button
              className="btn"
              style={{
                background: openAlerts.length > 0 ? "rgba(239,68,68,0.15)" : "rgba(255,255,255,0.05)",
                color:      openAlerts.length > 0 ? "#ef4444" : "var(--text-3)",
                border:     "1px solid",
                borderColor: openAlerts.length > 0 ? "rgba(239,68,68,0.3)" : "transparent",
                fontSize: 12,
              }}
              onClick={handleResolveAll}
              disabled={resolving || openAlerts.length === 0}
            >
              {resolving ? "Resolving…" : `Resolve All${openAlerts.length > 0 ? ` (${openAlerts.length})` : ""}`}
            </button>
          )}
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 300px", gap: 14 }}>
        {/* ── Left column ─────────────────────────────────────────────────── */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>

          {/* Breaker panel */}
          <div className="card">
            <h3 style={{ marginBottom: 14 }}>Breaker Panel</h3>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              {(room.breakers ?? []).map(b => <BreakerCard key={b.id} breaker={b} />)}
            </div>
            {trippedCount > 0 && (
              <div style={{ marginTop: 14, fontSize: 12, color: "#f87171" }}>
                {trippedCount} breaker{trippedCount > 1 ? "s" : ""} currently tripped — check the distribution board.
              </div>
            )}
          </div>

          {/* Alert history */}
          <div className="card" style={{ padding: 0 }}>
            <div style={{ padding: "14px 16px", borderBottom: "1px solid var(--border-light)" }}>
              <h3 style={{ margin: 0 }}>Alert History</h3>
            </div>
            {history.length === 0 ? (
              <div className="muted" style={{ padding: 16 }}>No alerts recorded for this room.</div>
            ) : (
              <table className="room-table" style={{ margin: 0 }}>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Breaker</th>
                    <th>Severity</th>
                    <th>Status</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map(a => (
                    <tr key={a.id}>
                      <td style={{ fontFamily: "monospace", fontSize: 12 }}>{a.id}</td>
                      <td>{a.breaker ?? "—"}</td>
                      <td>
                        <span style={{ color: SEVERITY_COLOR[a.severity] ?? "var(--text-2)", fontWeight: 600, fontSize: 12 }}>
                          {a.severity}
                        </span>
                      </td>
                      <td>
                        <span style={{ color: ASTAT_COLOR[a.status] ?? "var(--text-2)", fontSize: 12, fontWeight: 600 }}>
                          {capitalize(a.status)}
                        </span>
                      </td>
                      <td style={{ color: "var(--text-2)", fontSize: 12 }}>{a.time}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>

        {/* ── Right sidebar ────────────────────────────────────────────────── */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>

          {/* Status card */}
          <div className="card">
            <h4 style={{ marginBottom: 14 }}>Room Status</h4>
            <div style={{ display: "flex", flex: 1, justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 6, padding: "12px 0" }}>
              <div style={{
                width: 16, height: 16, borderRadius: "50%",
                background: statusColor, boxShadow: `0 0 10px ${statusColor}`,
              }} />
              <div style={{ fontSize: 20, fontWeight: 700, color: statusColor }}>{room.status}</div>
            </div>

            {[
              { label: "Last Updated",      value: room.lastUpdated ?? "—"             },
              { label: "Total Breakers",    value: (room.breakers ?? []).length        },
              { label: "Tripped",           value: trippedCount,     color: trippedCount > 0 ? "#ef4444" : undefined },
              { label: "Open Alerts",       value: openAlerts.length, color: openAlerts.length > 0 ? "#f59e0b" : undefined },
            ].map(({ label, value, color }) => (
              <div key={label} style={{ display: "flex", justifyContent: "space-between", padding: "8px 0", borderTop: "1px solid var(--border-light)" }}>
                <span style={{ fontSize: 12, color: "var(--text-2)" }}>{label}</span>
                <span style={{ fontSize: 13, fontWeight: 600, color: color ?? "var(--text)" }}>{value}</span>
              </div>
            ))}
          </div>

          {/* Open alerts list */}
          {openAlerts.length > 0 && (
            <div className="card" style={{ padding: 0 }}>
              <div style={{ padding: "12px 14px", borderBottom: "1px solid var(--border-light)" }}>
                <h4 style={{ margin: 0 }}>Open Alerts</h4>
              </div>
              <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
                {openAlerts.map(a => (
                  <li key={a.id} style={{ padding: "10px 14px", borderBottom: "1px solid var(--border-light)", fontSize: 13 }}>
                    <div style={{ fontWeight: 600 }}>{a.title}</div>
                    <div style={{ fontSize: 11, color: "var(--text-2)", marginTop: 2 }}>
                      {a.breaker && `${a.breaker} · `}{a.time}
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
