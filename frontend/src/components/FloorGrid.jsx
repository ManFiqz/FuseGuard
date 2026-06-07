// src/components/FloorGrid.jsx
import { useMemo } from "react";
import { useNavigate } from "react-router-dom";

export default function FloorGrid({ rooms = [] }) {
  const navigate = useNavigate();

  // group rooms by floor
  const floors = useMemo(() => {
    const map = {};
    (rooms || []).forEach((r) => {
      const f = r.floor ?? "0";
      map[f] = map[f] || [];
      map[f].push(r);
    });
    // sort floors numeric
    return Object.keys(map).sort((a,b)=>Number(a)-Number(b)).map(k=>({ floor:k, rooms: map[k] }));
  }, [rooms]);

  if (floors.length === 0) {
    return <div className="card">No room data available</div>;
  }

  return (
    <div className="floor-grid">
      {floors.map((f) => (
        <div key={f.floor} className="floor-card card">
          <div className="floor-title">Floor {f.floor}</div>
          <div className="rooms">
            {f.rooms.map((r) => (
              <div key={r.id} className="room-tile" onClick={() => navigate(`/rooms/${r.id}`)}>
                <div className="room-id">{r.id}</div>
                <div className="breaker-row">
                  {(r.breakers || []).slice(0,6).map((b) => (
                    <div key={b.id} className={`breaker ${b.status === "TRIPPED" ? "tripped" : "on"}`} title={`${b.id}: ${b.status}`}>
                      {b.id}
                    </div>
                  ))}
                </div>
                <div className="room-meta">
                  <span className={`status ${r.status?.toLowerCase()}`}>{r.status || "Unknown"}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
