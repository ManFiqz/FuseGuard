import { useEffect, useMemo, useState } from "react";
import { fetchIncidentReports, reviewIncidentReport, incidentPhotoUrl, exportIncidentReportPdf } from "../api";
import { useSocket } from "../hooks/useSocket";

const STATUS_TABS = ["pending_review", "approved", "rejected", "all"];
const STATUS_LABEL = { pending_review: "Pending Review", approved: "Approved", rejected: "Rejected", all: "All" };
const STATUS_COLOR = { pending_review: "#f59e0b", approved: "#22c55e", rejected: "#ef4444" };

const CAUSE_LABEL = {
  overload: "Overload",
  short_circuit: "Short circuit",
  ground_fault: "Ground fault",
  equipment_failure: "Equipment failure",
  water_moisture: "Water / moisture intrusion",
  wear_and_tear: "Wear and tear / aging component",
  external_power_event: "External power event",
  human_error: "Human error",
  unknown: "Unknown / undetermined",
  other: "Other",
};

function DetailRow({ label, children }) {
  if (children === null || children === undefined || children === "") return null;
  return (
    <div style={{ marginBottom: 12 }}>
      <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-3)", textTransform: "uppercase", letterSpacing: "0.4px", marginBottom: 3 }}>
        {label}
      </div>
      <div style={{ fontSize: 13, color: "var(--text)", lineHeight: 1.5, whiteSpace: "pre-wrap" }}>{children}</div>
    </div>
  );
}

export default function IncidentReports() {
  const [reports, setReports]   = useState([]);
  const [loading, setLoading]   = useState(true);
  const [statusTab, setStatusTab] = useState("pending_review");
  const [selected, setSelected] = useState(null);
  const [notes, setNotes]       = useState("");
  const [error, setError]       = useState("");
  const [busy, setBusy]         = useState(false);
  const [exporting, setExporting] = useState(false);

  async function handleExportPdf() {
    if (!selected) return;
    setExporting(true);
    try {
      await exportIncidentReportPdf(selected.id, selected.alertId);
    } catch {
      setError("Could not export PDF. Please try again.");
    } finally {
      setExporting(false);
    }
  }

  useEffect(() => {
    let mounted = true;
    setLoading(true);
    fetchIncidentReports({ status: "all" })
      .then(r => { if (mounted) setReports(r || []); })
      .catch(() => { if (mounted) setReports([]); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  useSocket({
    new_incident_report: report => setReports(prev => [report, ...prev]),
    incident_report_reviewed: updated =>
      setReports(prev => prev.map(r => r.id === updated.id ? updated : r)),
  });

  const visible = useMemo(() => {
    if (statusTab === "all") return reports;
    return reports.filter(r => r.status === statusTab);
  }, [reports, statusTab]);

  const pendingCount = reports.filter(r => r.status === "pending_review").length;

  function selectReport(r) {
    setSelected(r);
    setNotes("");
    setError("");
  }

  async function handleReview(decision) {
    if (!selected) return;
    if (decision === "rejected" && !notes.trim()) {
      setError("Add a note explaining why this report is being rejected.");
      return;
    }
    setBusy(true);
    setError("");
    try {
      const updated = await reviewIncidentReport(selected.id, decision, notes);
      setReports(prev => prev.map(r => r.id === updated.id ? updated : r));
      setSelected(updated);
    } catch {
      setError("Could not submit review. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <div className="muted" style={{ padding: 24 }}>Loading incident reports…</div>;

  return (
    <div style={{ display: "flex", gap: 14, height: "calc(100vh - 130px)", minHeight: 400 }}>
      {/* ── Left: list ──────────────────────────────────────────────────── */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <div style={{ marginBottom: 12 }}>
          <h2 style={{ marginBottom: 2 }}>Incident Reports</h2>
          <p className="muted">{visible.length} report{visible.length !== 1 ? "s" : ""} shown</p>
        </div>

        <div style={{ display: "flex", background: "var(--bg-card)", border: "1px solid var(--border)", borderRadius: 6, overflow: "hidden", marginBottom: 10, width: "fit-content" }}>
          {STATUS_TABS.map(tab => (
            <button
              key={tab}
              onClick={() => setStatusTab(tab)}
              style={{
                padding: "5px 13px", border: "none", cursor: "pointer", fontSize: 12, fontWeight: 600,
                background: statusTab === tab ? "var(--accent)" : "transparent",
                color:      statusTab === tab ? "#fff" : "var(--text-2)",
              }}
            >
              {STATUS_LABEL[tab]}
              {tab === "pending_review" && pendingCount > 0 && (
                <span style={{ marginLeft: 5, background: "var(--red)", color: "#fff", borderRadius: 8, fontSize: 10, padding: "1px 5px", fontWeight: 700 }}>
                  {pendingCount}
                </span>
              )}
            </button>
          ))}
        </div>

        <div className="card" style={{ padding: 0, flex: 1, overflowY: "auto" }}>
          <ul className="alert-list">
            {visible.length === 0 ? (
              <li className="muted" style={{ padding: 16 }}>No reports in this view.</li>
            ) : (
              visible.map(r => (
                <li
                  key={r.id}
                  style={{
                    padding: "12px 14px", display: "flex", justifyContent: "space-between", alignItems: "flex-start",
                    cursor: "pointer", background: selected?.id === r.id ? "rgba(59,130,246,0.06)" : undefined,
                  }}
                  onClick={() => selectReport(r)}
                >
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontWeight: 600, fontSize: 13 }}>{r.alertId} · Room {r.room}{r.breaker && ` · ${r.breaker}`}</div>
                    <div style={{ fontSize: 12, color: "var(--text-2)", marginTop: 2 }}>
                      {CAUSE_LABEL[r.causeCategory] || r.causeCategory} · by {r.submittedBy || "Unknown"} · {r.submittedAt}
                    </div>
                  </div>
                  <span style={{ fontSize: 10, fontWeight: 700, color: STATUS_COLOR[r.status] ?? "var(--text-2)", textTransform: "uppercase", flexShrink: 0, marginLeft: 10 }}>
                    {STATUS_LABEL[r.status] || r.status}
                  </span>
                </li>
              ))
            )}
          </ul>
        </div>
      </div>

      {/* ── Right: detail panel ─────────────────────────────────────────── */}
      <aside style={{ width: 420, flexShrink: 0, overflowY: "auto" }}>
        <div className="card" style={{ position: "sticky", top: 0 }}>
          {!selected ? (
            <p className="muted">Select a report from the list to review it.</p>
          ) : (
            <>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 10 }}>
                <div>
                  <div style={{ fontWeight: 700, fontSize: 15 }}>{selected.alertId}</div>
                  <div style={{ fontSize: 12, color: "var(--text-2)" }}>Room {selected.room}{selected.breaker && ` · ${selected.breaker}`}</div>
                </div>
                <span style={{ fontSize: 10, fontWeight: 700, color: STATUS_COLOR[selected.status], textTransform: "uppercase" }}>
                  {STATUS_LABEL[selected.status] || selected.status}
                </span>
              </div>

              <button
                className="btn"
                style={{ width: "100%", fontSize: 12, fontWeight: 600, marginBottom: 14, background: "var(--bg-card)", border: "1px solid var(--border)" }}
                onClick={handleExportPdf}
                disabled={exporting}
              >
                {exporting ? "Exporting…" : "Export PDF"}
              </button>

              <DetailRow label="Submitted by">{selected.submittedBy} · {selected.submittedAt}</DetailRow>
              <DetailRow label="Cause category">{CAUSE_LABEL[selected.causeCategory] || selected.causeCategory}</DetailRow>
              <DetailRow label="Cause detail">{selected.causeDetail}</DetailRow>
              <DetailRow label="Narrative">{selected.narrative}</DetailRow>
              <DetailRow label="Actions taken">{selected.actionsTaken}</DetailRow>
              <DetailRow label="Parts used">{selected.partsUsed}</DetailRow>
              <DetailRow label="Safety observations">{selected.safetyObservations}</DetailRow>
              <DetailRow label="Recommendations">{selected.recommendations}</DetailRow>
              <DetailRow label="Estimated downtime">{selected.downtimeMinutes != null ? `${selected.downtimeMinutes} min` : null}</DetailRow>
              <DetailRow label="Guest impact">{selected.guestImpact ? (selected.guestImpactNotes || "Yes") : null}</DetailRow>

              {selected.photos?.length > 0 && (
                <div style={{ marginBottom: 14 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-3)", textTransform: "uppercase", letterSpacing: "0.4px", marginBottom: 6 }}>Photos</div>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    {selected.photos.map(p => (
                      <a key={p} href={incidentPhotoUrl(p)} target="_blank" rel="noreferrer">
                        <img src={incidentPhotoUrl(p)} alt="Incident" style={{ width: 80, height: 80, objectFit: "cover", borderRadius: 6, border: "1px solid var(--border)" }} />
                      </a>
                    ))}
                  </div>
                </div>
              )}

              {selected.status !== "pending_review" && (
                <DetailRow label={`Reviewed by (${selected.status})`}>
                  {selected.reviewedBy} · {selected.reviewedAt}
                  {selected.reviewNotes && <div style={{ marginTop: 4, color: "var(--text-2)" }}>{selected.reviewNotes}</div>}
                </DetailRow>
              )}

              {selected.status === "pending_review" && (
                <>
                  <label style={{ fontSize: 12, fontWeight: 600, color: "var(--text-2)", marginBottom: 5, display: "block" }}>
                    Review notes {<span style={{ fontWeight: 400, color: "var(--text-3)" }}>(required to reject)</span>}
                  </label>
                  <textarea
                    style={{ width: "100%", minHeight: 60, marginBottom: 10, fontFamily: "inherit" }}
                    value={notes}
                    onChange={e => setNotes(e.target.value)}
                    placeholder="Optional notes for approval, required for rejection…"
                  />
                  {error && <p style={{ color: "var(--red)", fontSize: 12, marginBottom: 8 }}>{error}</p>}
                  <div style={{ display: "flex", gap: 8 }}>
                    <button
                      className="btn"
                      style={{ fontSize: 12, background: "rgba(34,197,94,0.15)", color: "#4ade80", border: "1px solid rgba(34,197,94,0.3)" }}
                      onClick={() => handleReview("approved")}
                      disabled={busy}
                    >
                      Approve
                    </button>
                    <button
                      className="btn"
                      style={{ fontSize: 12, background: "rgba(239,68,68,0.15)", color: "#f87171", border: "1px solid rgba(239,68,68,0.3)" }}
                      onClick={() => handleReview("rejected")}
                      disabled={busy}
                    >
                      Reject
                    </button>
                  </div>
                </>
              )}
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
