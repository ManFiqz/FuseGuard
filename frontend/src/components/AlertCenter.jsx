import { useEffect, useState, useMemo } from "react";
import { fetchAlerts, acknowledgeAlert } from "../api";
import { useSocket } from "../hooks/useSocket";
import { useAuth } from "../auth/AuthContext";
import IncidentReportForm from "./IncidentReportForm";

const SEVERITY_COLOR = { Critical: "#ef4444", Warning: "#f59e0b" };
const STATUS_COLOR   = { open: "#ef4444", acknowledged: "#f59e0b", resolved: "#22c55e" };
const capitalize = s => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;

const STATUS_TABS = ["all", "open", "acknowledged", "resolved"];

function AlertRow({ a, selected, onSelect, onAcknowledge, onResolve, readOnly }) {
  const isResolved = a.status === "resolved";
  return (
    <li
      className={`alert ${a.severity?.toLowerCase()}`}
      style={{
        padding: "12px 14px",
        display: "flex", justifyContent: "space-between", alignItems: "flex-start",
        cursor: "pointer",
        opacity: isResolved ? 0.55 : 1,
        background: selected ? "rgba(59,130,246,0.06)" : undefined,
      }}
      onClick={onSelect}
    >
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 600, fontSize: 13 }}>{a.title}</div>
        <div style={{ fontSize: 12, color: "var(--text-2)", marginTop: 2 }}>
          Room <strong style={{ color: "var(--text)" }}>{a.room}</strong>
          {a.breaker && <> · {a.breaker}</>}
          <span style={{ marginLeft: 8 }}>{a.time}</span>
        </div>
      </div>
      <div style={{ flexShrink: 0, marginLeft: 14, textAlign: "right" }}>
        <div style={{ display: "flex", gap: 5, alignItems: "center", justifyContent: "flex-end", marginBottom: 4 }}>
          <span style={{ fontSize: 10, fontWeight: 700, color: SEVERITY_COLOR[a.severity] ?? "var(--text-2)", textTransform: "uppercase", letterSpacing: "0.4px" }}>
            {a.severity}
          </span>
          <span style={{ color: "var(--text-3)", fontSize: 10 }}>·</span>
          <span style={{ fontSize: 10, fontWeight: 700, color: STATUS_COLOR[a.status] ?? "var(--text-2)", textTransform: "uppercase" }}>
            {a.status}
          </span>
        </div>
        {!isResolved && !readOnly && (
          <div style={{ display: "flex", gap: 5 }}>
            {a.status === "open" && (
              <button
                className="btn btn-secondary"
                style={{ fontSize: 11, padding: "3px 8px" }}
                onClick={e => { e.stopPropagation(); onAcknowledge(); }}
              >
                Acknowledge
              </button>
            )}
            <button
              className="btn"
              style={{ fontSize: 11, padding: "3px 8px", background: "rgba(34,197,94,0.15)", color: "#4ade80", border: "1px solid rgba(34,197,94,0.3)" }}
              onClick={e => { e.stopPropagation(); onResolve(); }}
            >
              File Report
            </button>
          </div>
        )}
      </div>
    </li>
  );
}

export default function AlertCenter() {
  const { user } = useAuth();
  const readOnly = user?.role === "frontdesk";

  const [alerts,      setAlerts]      = useState([]);
  const [selected,    setSelected]    = useState(null);
  const [loading,     setLoading]     = useState(true);
  const [actionError, setActionError] = useState("");
  const [statusTab,   setStatusTab]   = useState("open");
  const [severity,    setSeverity]    = useState("");
  const [roomSearch,  setRoomSearch]  = useState("");
  const [reportAlert, setReportAlert] = useState(null); // alert currently being resolved via report

  // Fetch all alerts once; filter client-side
  useEffect(() => {
    let mounted = true;
    fetchAlerts({ status: "all" })
      .then(a => { if (mounted) setAlerts(a || []); })
      .catch(() => { if (mounted) setAlerts([]); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  useSocket({
    new_alert: alert =>
      setAlerts(prev => [alert, ...prev]),
    alert_resolved: ({ id }) =>
      setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: "resolved" } : a)),
    breaker_update: updatedRoom =>
      setSelected(s => s && s.room === updatedRoom.id ? { ...s, _roomStatus: updatedRoom.status } : s),
  });

  // Client-side filtering
  const visible = useMemo(() => {
    const q = roomSearch.trim().toLowerCase();
    return alerts.filter(a => {
      if (statusTab !== "all" && a.status !== statusTab) return false;
      if (severity && a.severity !== severity) return false;
      if (q && !a.room.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [alerts, statusTab, severity, roomSearch]);

  const openCount = alerts.filter(a => a.status === "open").length;

  async function handleAcknowledge(alert) {
    setActionError("");
    try {
      const numId = parseInt(alert.id.replace("AL-", ""), 10);
      const updated = await acknowledgeAlert(numId);
      setAlerts(prev => prev.map(a => a.id === alert.id ? updated : a));
      if (selected?.id === alert.id) setSelected(updated);
    } catch {
      setActionError("Could not acknowledge alert.");
    }
  }

  function openReport(alert) {
    setActionError("");
    setReportAlert(alert);
  }

  function handleReportSubmitted(updatedAlert) {
    setAlerts(prev => prev.map(a => a.id === updatedAlert.id ? updatedAlert : a));
    if (selected?.id === updatedAlert.id) setSelected(updatedAlert);
  }

  async function handleAcknowledgeAll() {
    setActionError("");
    const toAck = alerts.filter(a => a.status === "open");
    try {
      await Promise.all(toAck.map(a => acknowledgeAlert(parseInt(a.id.replace("AL-", ""), 10))));
      setAlerts(prev => prev.map(a => a.status === "open" ? { ...a, status: "acknowledged" } : a));
      if (selected?.status === "open") setSelected(s => ({ ...s, status: "acknowledged" }));
    } catch {
      setActionError("Could not acknowledge all alerts.");
    }
  }

  if (loading) return <div className="muted" style={{ padding: 24 }}>Loading alerts…</div>;

  return (
    <div style={{ display: "flex", gap: 14, height: "calc(100vh - 130px)", minHeight: 400 }}>

      {/* ── Left: list ──────────────────────────────────────────────────── */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        {/* Title row */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <div>
            <h2 style={{ marginBottom: 2 }}>Alert Center</h2>
            <p className="muted">{visible.length} alert{visible.length !== 1 ? "s" : ""} shown</p>
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            {actionError && <span style={{ color: "var(--red)", fontSize: 12 }}>{actionError}</span>}
            {openCount > 0 && !readOnly && (
              <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={handleAcknowledgeAll}>
                Acknowledge All ({openCount})
              </button>
            )}
          </div>
        </div>

        {/* Filters */}
        <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 10, flexWrap: "wrap" }}>
          {/* Status tabs */}
          <div style={{ display: "flex", background: "var(--bg-card)", border: "1px solid var(--border)", borderRadius: 6, overflow: "hidden" }}>
            {STATUS_TABS.map(tab => (
              <button
                key={tab}
                onClick={() => setStatusTab(tab)}
                style={{
                  padding: "5px 13px", border: "none", cursor: "pointer", fontSize: 12, fontWeight: 600,
                  background: statusTab === tab ? "var(--accent)" : "transparent",
                  color:      statusTab === tab ? "#fff" : "var(--text-2)",
                  transition: "all 0.15s",
                  textTransform: "capitalize",
                }}
              >
                {tab === "all" ? "All" : capitalize(tab)}
                {tab === "open" && openCount > 0 && (
                  <span style={{ marginLeft: 5, background: "var(--red)", color: "#fff", borderRadius: 8, fontSize: 10, padding: "1px 5px", fontWeight: 700 }}>
                    {openCount}
                  </span>
                )}
              </button>
            ))}
          </div>

          {/* Severity */}
          <select
            value={severity}
            onChange={e => setSeverity(e.target.value)}
            style={{ flex: "0 0 130px" }}
          >
            <option value="">All Severities</option>
            <option value="Critical">Critical</option>
            <option value="Warning">Warning</option>
          </select>

          {/* Room search */}
          <div style={{ position: "relative", flex: "1 1 140px" }}>
            <input
              placeholder="Filter by room…"
              value={roomSearch}
              onChange={e => setRoomSearch(e.target.value)}
              style={{ paddingRight: roomSearch ? 28 : 10 }}
            />
            {roomSearch && (
              <button
                onClick={() => setRoomSearch("")}
                style={{ position: "absolute", right: 8, top: "50%", transform: "translateY(-50%)", background: "none", border: "none", color: "var(--text-2)", cursor: "pointer", fontSize: 16, lineHeight: 1, padding: 0 }}
              >×</button>
            )}
          </div>
        </div>

        {/* List */}
        <div className="card" style={{ padding: 0, flex: 1, overflowY: "auto" }}>
          <ul className="alert-list">
            {visible.length === 0 ? (
              <li className="muted" style={{ padding: 16 }}>No alerts match the current filters.</li>
            ) : (
              visible.map(a => (
                <AlertRow
                  key={a.id}
                  a={a}
                  selected={selected?.id === a.id}
                  onSelect={() => setSelected(a)}
                  onAcknowledge={() => handleAcknowledge(a)}
                  onResolve={() => openReport(a)}
                  readOnly={readOnly}
                />
              ))
            )}
          </ul>
        </div>
      </div>

      {/* ── Right: detail panel ──────────────────────────────────────────── */}
      <aside style={{ width: 380, flexShrink: 0, overflowY: "auto" }}>
        <div className="card" style={{ position: "sticky", top: 0 }}>
          <h3 style={{ marginBottom: 12 }}>Alert Details</h3>
          {!selected ? (
            <p className="muted">Select an alert from the list to view details.</p>
          ) : (
            <>
              <div style={{
                display: "flex", gap: 8, alignItems: "flex-start",
                padding: "10px 12px", borderRadius: 6, marginBottom: 14,
                background: "var(--bg-card-alt)", border: "1px solid var(--border)",
              }}>
                <div style={{
                  width: 4, alignSelf: "stretch", borderRadius: 2, flexShrink: 0,
                  background: SEVERITY_COLOR[selected.severity] ?? "var(--text-3)",
                }} />
                <div>
                  <div style={{ fontWeight: 700, fontSize: 15 }}>{selected.title}</div>
                  <div style={{ fontSize: 12, color: "var(--text-2)", marginTop: 3 }}>
                    Room {selected.room}
                    {selected.breaker && <> · {selected.breaker}</>}
                    {" · "}{selected.time}
                  </div>
                </div>
              </div>

              <div style={{ display: "flex", gap: 10, marginBottom: 14 }}>
                {[
                  { label: "Severity", value: selected.severity, color: SEVERITY_COLOR[selected.severity] },
                  { label: "Status",   value: capitalize(selected.status), color: STATUS_COLOR[selected.status] },
                ].map(({ label, value, color }) => (
                  <div key={label} style={{ flex: 1, background: "var(--bg-card-alt)", borderRadius: 5, padding: "8px 10px", border: "1px solid var(--border)" }}>
                    <div style={{ fontSize: 10, color: "var(--text-3)", marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.5px" }}>{label}</div>
                    <div style={{ fontSize: 13, fontWeight: 700, color }}>{value}</div>
                  </div>
                ))}
              </div>

              <h4 style={{ marginBottom: 8 }}>Suggested Resolution Steps</h4>
              <div style={{ display: "flex", flexDirection: "column", gap: 7, marginBottom: 16 }}>
                {[
                  `Go to Room ${selected.room} and inspect the distribution board`,
                  selected.breaker ? `Check and reset reed switch on ${selected.breaker}` : "Inspect all reed switches",
                  "Confirm the circuit has been restored",
                  "Resolve this alert once the breaker is back to normal",
                ].map((step, i) => (
                  <div key={i} style={{ display: "flex", gap: 10, fontSize: 13, alignItems: "flex-start" }}>
                    <span style={{ width: 20, height: 20, borderRadius: "50%", background: "var(--accent-dim)", color: "var(--accent)", fontSize: 11, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                      {i + 1}
                    </span>
                    <span style={{ color: "var(--text-2)", lineHeight: 1.5 }}>{step}</span>
                  </div>
                ))}
              </div>

              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {!readOnly && selected.status === "open" && (
                  <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => handleAcknowledge(selected)}>
                    Acknowledge
                  </button>
                )}
                {!readOnly && selected.status !== "resolved" && (
                  <button
                    className="btn"
                    style={{ fontSize: 12, background: "rgba(34,197,94,0.15)", color: "#4ade80", border: "1px solid rgba(34,197,94,0.3)" }}
                    onClick={() => openReport(selected)}
                  >
                    File Report &amp; Resolve
                  </button>
                )}
                <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => setSelected(null)}>
                  Close
                </button>
              </div>
            </>
          )}
        </div>
      </aside>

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
