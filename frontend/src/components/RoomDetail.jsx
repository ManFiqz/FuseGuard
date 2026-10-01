import { useEffect, useState, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { fetchRoom, fetchAlerts, fetchReportEvents, fetchBreakerHistory } from "../api";
import { useSocket } from "../hooks/useSocket";
import { useAuth } from "../auth/AuthContext";
import IncidentReportForm from "./IncidentReportForm";

const STATUS_COLOR = { Normal: "#22c55e", Tripped: "#ef4444", Warning: "#f59e0b" };

function BreakerCard({ breaker, onClick, selected }) {
  const tripped = breaker.status === "TRIPPED";
  const color = tripped ? "#f87171" : "#4ade80";
  return (
    <div
      onClick={onClick}
      style={{
        width: 110, padding: "14px 10px", borderRadius: 8, textAlign: "center", cursor: "pointer",
        background: tripped ? "rgba(239,68,68,0.1)"  : "rgba(34,197,94,0.07)",
        border:     `1px solid ${selected ? "var(--accent)" : tripped ? "rgba(239,68,68,0.35)" : "rgba(34,197,94,0.25)"}`,
        transition: "all 0.2s",
      }}
    >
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

const HCAUSE_LABEL = {
  overload: "Overload", short_circuit: "Short circuit", ground_fault: "Ground fault",
  equipment_failure: "Equipment failure", water_moisture: "Water / moisture intrusion",
  wear_and_tear: "Wear and tear / aging component", external_power_event: "External power event",
  human_error: "Human error", unknown: "Unknown / undetermined", other: "Other",
};

function BreakerHistoryPanel({ roomId, breakerLabel, onClose }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    setLoading(true);
    fetchBreakerHistory(roomId, breakerLabel)
      .then(d => { if (mounted) setData(d); })
      .catch(() => { if (mounted) setData({ reports: [] }); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, [roomId, breakerLabel]);

  return (
    <div className="card" style={{ padding: 0 }}>
      <div style={{ padding: "14px 16px", borderBottom: "1px solid var(--border-light)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h3 style={{ margin: 0 }}>Maintenance History — {breakerLabel}</h3>
        <button className="btn btn-secondary" style={{ fontSize: 11, padding: "4px 9px" }} onClick={onClose}>Close</button>
      </div>
      {loading ? (
        <div className="muted" style={{ padding: 16 }}>Loading history…</div>
      ) : !data?.reports?.length ? (
        <div className="muted" style={{ padding: 16 }}>No incident reports recorded for this breaker yet.</div>
      ) : (
        <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
          {data.reports.map(r => (
            <li key={r.id} style={{ padding: "12px 16px", borderBottom: "1px solid var(--border-light)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12 }}>
                <span style={{ fontWeight: 600 }}>{HCAUSE_LABEL[r.causeCategory] || r.causeCategory}</span>
                <span style={{ color: "var(--text-2)" }}>{r.submittedAt}</span>
              </div>
              <div style={{ fontSize: 12, color: "var(--text-2)", marginTop: 4 }}>{r.narrative}</div>
              <div style={{ fontSize: 11, color: "var(--text-3)", marginTop: 4 }}>
                By {r.submittedBy || "Unknown"} · {(r.status || "").replace("_", " ")}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

const SEVERITY_COLOR = { Critical: "#ef4444", Warning: "#f59e0b" };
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
  const [reportAlert,  setReportAlert]  = useState(null); // alert currently being resolved via report
  const [historyBreaker, setHistoryBreaker] = useState(null); // breaker label whose maintenance history is shown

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

  function openReport(alert) {
    setReportAlert(alert);
  }

  function handleReportSubmitted(updatedAlert) {
    setOpenAlerts(prev => prev.filter(a => a.id !== updatedAlert.id));
    // Refresh history so the resolved alert shows up there
    fetchReportEvents({ room: id, per_page: 10 })
      .then(e => setHistory(e.events ?? []))
      .catch(() => {});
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
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 300px", gap: 14 }}>
        {/* ── Left column ─────────────────────────────────────────────────── */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>

          {/* Breaker panel */}
          <div className="card">
            <h3 style={{ marginBottom: 14 }}>Breaker Panel</h3>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              {(room.breakers ?? []).map(b => (
                <BreakerCard
                  key={b.id}
                  breaker={b}
                  selected={historyBreaker === b.id}
                  onClick={() => setHistoryBreaker(prev => prev === b.id ? null : b.id)}
                />
              ))}
            </div>
            <p className="muted" style={{ marginTop: 10, fontSize: 11 }}>Click a breaker to view its maintenance history.</p>
            {trippedCount > 0 && (
              <div style={{ marginTop: 14, fontSize: 12, color: "#f87171" }}>
                {trippedCount} breaker{trippedCount > 1 ? "s" : ""} currently tripped — check the distribution board.
              </div>
            )}
          </div>

          {historyBreaker && (
            <BreakerHistoryPanel
              roomId={room.id}
              breakerLabel={historyBreaker}
              onClose={() => setHistoryBreaker(null)}
            />
          )}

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
                {!readOnly && (
                  <p className="muted" style={{ margin: "3px 0 0", fontSize: 11 }}>
                    File a report to resolve an alert.
                  </p>
                )}
              </div>
              <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
                {openAlerts.map(a => (
                  <li key={a.id} style={{ padding: "12px 14px", borderBottom: "1px solid var(--border-light)", fontSize: 13 }}>
                    <div style={{ fontWeight: 600 }}>{a.title}</div>
                    <div style={{ fontSize: 11, color: "var(--text-2)", marginTop: 2, marginBottom: !readOnly ? 10 : 0 }}>
                      {a.breaker && `${a.breaker} · `}{a.time}
                    </div>
                    {!readOnly && (
                      <button
                        className="btn"
                        style={{
                          width: "100%", fontSize: 12, fontWeight: 700, padding: "8px 10px",
                          background: "#22c55e", color: "#06210f", border: "none",
                          display: "flex", alignItems: "center", justifyContent: "center", gap: 6,
                          boxShadow: "0 1px 4px rgba(34,197,94,0.35)",
                        }}
                        onClick={() => openReport(a)}
                      >
                        File Report &amp; Resolve
                      </button>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      {reportAlert && (
        <IncidentReportForm
          alert={reportAlert}
          onClose={() => setReportAlert(null)}
          onSubmitted={handleReportSubmitted}
        />
      )}
    </div>
  );
}
