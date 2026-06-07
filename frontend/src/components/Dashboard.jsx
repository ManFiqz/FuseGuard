import { useEffect, useState } from "react";
import { fetchSummary, fetchAlerts, fetchRooms } from "../api";
import { useSocket } from "../hooks/useSocket";
import FloorGrid from "./FloorGrid";

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Initial data load
  useEffect(() => {
    let mounted = true;
    async function load() {
      try {
        const [s, a, r] = await Promise.all([fetchSummary(), fetchAlerts(), fetchRooms()]);
        if (!mounted) return;
        setSummary(s);
        setAlerts(a);
        setRooms(r);
      } catch (err) {
        console.error(err);
        if (mounted) setError("Failed to load dashboard data.");
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => { mounted = false; };
  }, []);

  // Real-time updates via Socket.IO (replaces 5-second polling)
  useSocket({
    breaker_update: (updatedRoom) => {
      setRooms((prev) =>
        prev.map((r) => (r.id === updatedRoom.id ? updatedRoom : r))
      );
      // Refresh summary counts when a room status changes
      fetchSummary().then(setSummary).catch(() => {});
    },
    new_alert: (alert) => {
      setAlerts((prev) => [alert, ...prev]);
      fetchSummary().then(setSummary).catch(() => {});
    },
    alert_resolved: ({ id }) => {
      setAlerts((prev) => prev.filter((a) => a.id !== id));
      fetchSummary().then(setSummary).catch(() => {});
    },
  });

  if (loading) return <div className="content">Loading dashboard…</div>;
  if (error)   return <div className="content error">{error}</div>;

  return (
    <div className="dashboard">
      <section className="stat-row">
        <div className="card">
          <h4>Total Rooms</h4>
          <div className="big">{summary.totalRooms}</div>
        </div>
        <div className="card">
          <h4>Active Alerts</h4>
          <div className="big">{summary.activeAlerts}</div>
        </div>
        <div className="card">
          <h4>Normal Status</h4>
          <div className="big">{summary.normalStatus}</div>
        </div>
        <div className="card">
          <h4>Tripped Breakers</h4>
          <div className="big">{summary.trippedBreakers ?? summary.activeAlerts}</div>
          <div className="muted" style={{ fontSize: 11, marginTop: 4 }}>Reed switches only</div>
        </div>
      </section>

      <section className="floor-visual">
        <h3>Floor / Room Breaker Status</h3>
        <FloorGrid rooms={rooms} />
      </section>

      <section className="recent-alerts">
        <h3>Recent Alerts</h3>
        <ul>
          {alerts.length === 0 && <li>No active alerts</li>}
          {alerts.map((a) => (
            <li key={a.id} className={`alert ${a.severity?.toLowerCase() || ""}`}>
              <strong>{a.room}</strong> — {a.title}{" "}
              <span className="time">{a.time}</span>
              <div className="muted" style={{ marginTop: 3 }}>{a.summary}</div>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
