import { useEffect, useState, useCallback } from "react";
import {
  fetchReportEvents,
  fetchTopRooms,
  fetchTopBreakers,
  downloadReport,
} from "../api";
import ReportsChart from "./ReportsChart";

const SEVERITY_COLOR = { Critical: "#e74c3c", Warning: "#f39c12", Info: "#3498db" };
const STATUS_COLOR   = { open: "#e74c3c", acknowledged: "#f39c12", resolved: "#2ecc71" };
const capitalize = (s) => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;

export default function Reports() {
  const [events,      setEvents]      = useState([]);
  const [topRooms,    setTopRooms]    = useState([]);
  const [topBreakers, setTopBreakers] = useState([]);
  const [page,        setPage]        = useState(1);
  const [totalPages,  setTotalPages]  = useState(1);
  const [totalEvents, setTotalEvents] = useState(0);
  const [roomFilter,  setRoomFilter]  = useState("");
  const [loading,     setLoading]     = useState(true);
  const [exporting,   setExporting]   = useState("");

  // Load analytics (only once)
  useEffect(() => {
    Promise.all([fetchTopRooms(), fetchTopBreakers()])
      .then(([rooms, breakers]) => {
        setTopRooms(rooms);
        setTopBreakers(breakers);
      })
      .catch(console.error);
  }, []);

  // Load event ledger (re-runs on page / filter change)
  const loadEvents = useCallback(() => {
    setLoading(true);
    fetchReportEvents({ page, room: roomFilter })
      .then(({ events, pages, total }) => {
        setEvents(events);
        setTotalPages(pages || 1);
        setTotalEvents(total || 0);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [page, roomFilter]);

  useEffect(() => { loadEvents(); }, [loadEvents]);

  // Reset to page 1 when filter changes
  useEffect(() => { setPage(1); }, [roomFilter]);

  async function handleExport(format) {
    setExporting(format);
    try { await downloadReport(format); }
    catch { alert("Export failed. Please try again."); }
    finally { setExporting(""); }
  }

  const maxRoomTrips    = topRooms[0]?.total    || 1;
  const maxBreakerTrips = topBreakers[0]?.total || 1;

  return (
    <div className="reports-page">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2>Reports & Analytics</h2>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn" onClick={() => handleExport("xlsx")} disabled={!!exporting}>
            {exporting === "xlsx" ? "Exporting…" : "Export Excel"}
          </button>
          <button className="btn" onClick={() => handleExport("pdf")} disabled={!!exporting}>
            {exporting === "pdf" ? "Exporting…" : "Export PDF"}
          </button>
        </div>
      </div>

      {/* ── Top analytics row ──────────────────────────────────────────── */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12, marginBottom: 20 }}>

        {/* Most affected rooms */}
        <div className="card">
          <h4 style={{ marginBottom: 10 }}>Most Affected Rooms</h4>
          {topRooms.length === 0 && <div className="muted">No data yet</div>}
          {topRooms.slice(0, 6).map((r) => (
            <div key={r.room} style={{ marginBottom: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 3 }}>
                <span style={{ fontWeight: 600 }}>Room {r.room}</span>
                <span style={{ color: "#9fb7d6" }}>{r.total} trips</span>
              </div>
              <div style={{ background: "#1a2535", borderRadius: 4, height: 6 }}>
                <div style={{
                  width: `${(r.total / maxRoomTrips) * 100}%`,
                  background: r.total > 3 ? "#e74c3c" : r.total > 1 ? "#f39c12" : "#2ecc71",
                  height: 6, borderRadius: 4, transition: "width 0.4s"
                }} />
              </div>
              <div style={{ fontSize: 11, color: "#7a9cbf", marginTop: 2 }}>
                {r.open} open · {r.resolved} resolved
              </div>
            </div>
          ))}
        </div>

        {/* Most affected breakers */}
        <div className="card">
          <h4 style={{ marginBottom: 10 }}>Most Affected Breakers</h4>
          {topBreakers.length === 0 && <div className="muted">No data yet</div>}
          {topBreakers.slice(0, 6).map((b, i) => (
            <div key={i} style={{ marginBottom: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 3 }}>
                <span style={{ fontWeight: 600 }}>Room {b.room} — {b.breaker}</span>
                <span style={{ color: "#9fb7d6" }}>{b.total} trips</span>
              </div>
              <div style={{ background: "#1a2535", borderRadius: 4, height: 6 }}>
                <div style={{
                  width: `${(b.total / maxBreakerTrips) * 100}%`,
                  background: b.total > 3 ? "#e74c3c" : b.total > 1 ? "#f39c12" : "#1f8ef1",
                  height: 6, borderRadius: 4, transition: "width 0.4s"
                }} />
              </div>
            </div>
          ))}
        </div>

        {/* Weekly trend chart */}
        <div className="card" style={{ display: "flex", flexDirection: "column" }}>
          <h4 style={{ marginBottom: 10 }}>Weekly Trip Trend</h4>
          <div style={{ flex: 1 }}>
            <ReportsChart />
          </div>
        </div>
      </div>

      {/* ── Event ledger ────────────────────────────────────────────────── */}
      <div className="card" style={{ padding: 0 }}>
        <div style={{ padding: "14px 16px", display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
          <h3 style={{ margin: 0 }}>
            Event Ledger
            {totalEvents > 0 && (
              <span className="muted" style={{ fontWeight: 400, fontSize: 13, marginLeft: 8 }}>
                {totalEvents} total
              </span>
            )}
          </h3>
          <input
            placeholder="Filter by room (e.g. 102)"
            value={roomFilter}
            onChange={(e) => setRoomFilter(e.target.value)}
            style={{ width: 200 }}
          />
        </div>

        {loading ? (
          <div style={{ padding: 24 }} className="muted">Loading events…</div>
        ) : events.length === 0 ? (
          <div style={{ padding: 24 }} className="muted">No events found.</div>
        ) : (
          <table className="room-table" style={{ margin: 0 }}>
            <thead>
              <tr>
                <th>ID</th>
                <th>Room</th>
                <th>Breaker</th>
                <th>Severity</th>
                <th>Description</th>
                <th>Status</th>
                <th>Date & Time</th>
              </tr>
            </thead>
            <tbody>
              {events.map((e) => (
                <tr key={e.id}>
                  <td style={{ fontFamily: "monospace", fontSize: 12 }}>{e.id}</td>
                  <td>{e.room}</td>
                  <td>{e.breaker || "—"}</td>
                  <td>
                    <span style={{
                      color: SEVERITY_COLOR[e.severity] || "#9fb7d6",
                      fontWeight: 600, fontSize: 12
                    }}>
                      {e.severity}
                    </span>
                  </td>
                  <td style={{ maxWidth: 260, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    {e.title}
                  </td>
                  <td>
                    <span style={{
                      color: STATUS_COLOR[e.status] || "#9fb7d6",
                      fontSize: 12, fontWeight: 600
                    }}>
                      {capitalize(e.status)}
                    </span>
                  </td>
                  <td style={{ fontSize: 12, color: "#9fb7d6" }}>{e.time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {/* Pagination */}
        <div style={{ padding: "12px 16px", display: "flex", gap: 8, alignItems: "center", borderTop: "1px solid rgba(255,255,255,0.06)" }}>
          <button className="btn" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>
            Previous
          </button>
          <span style={{ fontSize: 13 }}>Page {page} / {totalPages}</span>
          <button className="btn" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
