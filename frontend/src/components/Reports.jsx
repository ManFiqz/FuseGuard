// Reports.jsx
import { useEffect, useState } from "react";
import ReportsChart from "./ReportsChart";
import { fetchSummary } from "../api";

export default function Reports() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    fetchSummary()
      .then((s) => { if (mounted) setSummary(s); })
      .catch(() => { if (mounted) setSummary(null); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  return (
    <div className="reports-page">
      <h2>Historical Logs & Reports</h2>

      <div className="reports-top" style={{display:"flex",gap:12,flexWrap:"wrap"}}>
        <div className="card" style={{flex:1,minWidth:260}}>
          <h4>System Efficiency</h4>
          <div className="big">{summary ? `${(summary.currentLoadKW / (summary.predictedPeakKW || 1) * 100).toFixed(1)}%` : "—"}</div>
          <div className="muted">Current vs Predicted</div>
        </div>

        <div className="card" style={{flex:2,minWidth:320}}>
          <h4>Weekly Consumption vs. Trips</h4>
          <ReportsChart />
        </div>
      </div>

      <section style={{marginTop:20}}>
        <div style={{display:"flex",justifyContent:"space-between",alignItems:"center"}}>
          <h3>Detailed Event Ledger</h3>
          <div>
            <button className="btn">Export PDF</button>
            <button className="btn">Export Excel</button>
          </div>
        </div>

        <table className="room-table" style={{marginTop:12}}>
          <thead>
            <tr><th>Date & Time</th><th>Room</th><th>Event Type</th><th>Description</th><th>Status</th><th>Assigned Staff</th></tr>
          </thead>
          <tbody>
            <tr><td>2024-05-20 14:32</td><td>Room 402</td><td>Breaker Trip</td><td>Main HVAC Overload</td><td>Critical</td><td>R. Thompson</td></tr>
            <tr><td>2024-05-20 15:10</td><td>Room 105</td><td>Power Surge</td><td>Voltage spike detected</td><td>Warning</td><td>M. Chen</td></tr>
            <tr><td>2024-05-21 09:12</td><td>Room 501</td><td>Breaker Trip</td><td>Circuit short detected</td><td>Critical</td><td>S. Williams</td></tr>
          </tbody>
        </table>
      </section>
    </div>
  );
}
