import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchRooms } from "../api";
import { useSocket } from "../hooks/useSocket";

const PAGE_SIZE = 15;

const STATUS_STYLE = {
  Normal:  { color: "#22c55e", bg: "rgba(34,197,94,0.1)",   border: "rgba(34,197,94,0.25)"  },
  Tripped: { color: "#ef4444", bg: "rgba(239,68,68,0.1)",   border: "rgba(239,68,68,0.25)"  },
  Warning: { color: "#f59e0b", bg: "rgba(245,158,11,0.1)",  border: "rgba(245,158,11,0.25)" },
};

function StatusPill({ status }) {
  const s = STATUS_STYLE[status] ?? { color: "#6b8cb5", bg: "rgba(107,140,181,0.1)", border: "rgba(107,140,181,0.2)" };
  return (
    <span style={{
      fontSize: 11, fontWeight: 700, padding: "2px 9px", borderRadius: 20,
      background: s.bg, color: s.color, border: `1px solid ${s.border}`,
      textTransform: "uppercase", letterSpacing: "0.4px",
    }}>
      {status}
    </span>
  );
}

function BreakerDots({ breakers = [] }) {
  return (
    <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
      {breakers.map(b => (
        <span
          key={b.id}
          title={`${b.id}: ${b.status}`}
          style={{
            fontSize: 10, fontWeight: 700, padding: "2px 6px", borderRadius: 3,
            background: b.status === "TRIPPED" ? "rgba(239,68,68,0.18)" : "rgba(34,197,94,0.12)",
            color:      b.status === "TRIPPED" ? "#f87171" : "#4ade80",
            border:     `1px solid ${b.status === "TRIPPED" ? "rgba(239,68,68,0.3)" : "rgba(34,197,94,0.25)"}`,
          }}
        >
          {b.name}
        </span>
      ))}
    </div>
  );
}

export default function RoomList() {
  const navigate = useNavigate();
  const [rooms,   setRooms]   = useState([]);
  const [loading, setLoading] = useState(true);
  const [query,   setQuery]   = useState("");
  const [floor,   setFloor]   = useState("");
  const [status,  setStatus]  = useState("");
  const [page,    setPage]    = useState(1);

  useEffect(() => {
    let mounted = true;
    fetchRooms()
      .then(r => { if (mounted) setRooms(r || []); })
      .catch(() => { if (mounted) setRooms([]); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  // Keep room list in sync with live breaker changes
  useSocket({
    breaker_update: updatedRoom =>
      setRooms(prev => prev.map(r => r.id === updatedRoom.id ? updatedRoom : r)),
    new_room: newRoom =>
      setRooms(prev => prev.some(r => r.id === newRoom.id) ? prev : [...prev, newRoom]),
  });

  // Derive available floors from loaded data
  const floors = useMemo(
    () => [...new Set(rooms.map(r => r.floor).filter(Boolean))].sort((a, b) => a - b),
    [rooms]
  );

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return rooms.filter(r => {
      if (status && r.status !== status) return false;
      if (floor  && String(r.floor) !== floor) return false;
      if (q && !String(r.id).toLowerCase().includes(q) && !String(r.floor).includes(q)) return false;
      return true;
    });
  }, [rooms, query, floor, status]);

  // Reset to page 1 whenever filters change
  useEffect(() => { setPage(1); }, [query, floor, status]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const pageItems  = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const hasFilter = query || floor || status;

  function clearAll() { setQuery(""); setFloor(""); setStatus(""); }

  if (loading) return <div className="muted" style={{ padding: 24 }}>Loading rooms…</div>;

  return (
    <div>
      {/* ── Header ──────────────────────────────────────────────────────── */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <div>
          <h2 style={{ marginBottom: 2 }}>Room List</h2>
          <p className="muted">
            {filtered.length} of {rooms.length} rooms
            {hasFilter && " (filtered)"}
          </p>
        </div>
      </div>

      {/* ── Toolbar ─────────────────────────────────────────────────────── */}
      <div className="rl-toolbar">
        {/* Search */}
        <div style={{ position: "relative", flex: "1 1 200px", minWidth: 0 }}>
          <input
            placeholder="Search by room number…"
            value={query}
            onChange={e => setQuery(e.target.value)}
            style={{ paddingRight: query ? 30 : 10 }}
          />
          {query && (
            <button
              onClick={() => setQuery("")}
              style={{
                position: "absolute", right: 8, top: "50%", transform: "translateY(-50%)",
                background: "none", border: "none", color: "var(--text-2)",
                cursor: "pointer", fontSize: 16, lineHeight: 1, padding: 0,
              }}
            >
              ×
            </button>
          )}
        </div>

        {/* Floor filter */}
        <select
          value={floor}
          onChange={e => setFloor(e.target.value)}
          style={{ flex: "0 0 130px" }}
        >
          <option value="">All Floors</option>
          {floors.map(f => (
            <option key={f} value={String(f)}>Floor {f}</option>
          ))}
        </select>

        {/* Status filter */}
        <select
          value={status}
          onChange={e => setStatus(e.target.value)}
          style={{ flex: "0 0 140px" }}
        >
          <option value="">All Statuses</option>
          <option value="Normal">Normal</option>
          <option value="Tripped">Tripped</option>
        </select>

        {/* Clear all */}
        {hasFilter && (
          <button className="btn btn-secondary" style={{ fontSize: 12, whiteSpace: "nowrap" }} onClick={clearAll}>
            Clear filters
          </button>
        )}
      </div>

      {/* ── Table ───────────────────────────────────────────────────────── */}
      <div className="card" style={{ padding: 0, marginTop: 12 }}>
        {pageItems.length === 0 ? (
          <div className="muted" style={{ padding: 24 }}>
            {hasFilter ? "No rooms match the current filters." : "No rooms found."}
          </div>
        ) : (
          <table className="room-table">
            <thead>
              <tr>
                <th>Room</th>
                <th>Floor</th>
                <th>Status</th>
                <th>Breakers</th>
                <th>Last Updated</th>
                <th style={{ width: 70 }} />
              </tr>
            </thead>
            <tbody>
              {pageItems.map(r => (
                <tr
                  key={r.id}
                  style={{ cursor: "pointer" }}
                  onClick={() => navigate(`/rooms/${r.id}`)}
                >
                  <td style={{ fontWeight: 600 }}>Room {r.id}</td>
                  <td style={{ color: "var(--text-2)" }}>Floor {r.floor ?? "—"}</td>
                  <td><StatusPill status={r.status} /></td>
                  <td><BreakerDots breakers={r.breakers} /></td>
                  <td style={{ color: "var(--text-2)", fontSize: 12 }}>{r.lastUpdated ?? "—"}</td>
                  <td onClick={e => e.stopPropagation()}>
                    <button
                      className="btn btn-secondary"
                      style={{ fontSize: 12, padding: "4px 10px" }}
                      onClick={() => navigate(`/rooms/${r.id}`)}
                    >
                      Open
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {/* ── Pagination ────────────────────────────────────────────────── */}
        {totalPages > 1 && (
          <div style={{
            padding: "10px 14px", display: "flex", gap: 8, alignItems: "center",
            borderTop: "1px solid var(--border-light)",
          }}>
            <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>
              Previous
            </button>
            <span style={{ fontSize: 13 }}>Page {page} of {totalPages}</span>
            <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}>
              Next
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
