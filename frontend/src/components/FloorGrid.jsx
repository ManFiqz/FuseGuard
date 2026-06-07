import { useMemo } from "react";
import { useNavigate } from "react-router-dom";

export default function FloorGrid({ rooms = [] }) {
  const navigate = useNavigate();

  // Only rooms that currently have at least one TRIPPED breaker
  const trippedFloors = useMemo(() => {
    const trippedRooms = rooms.filter((r) =>
      (r.breakers || []).some((b) => b.status === "TRIPPED")
    );
    const map = {};
    trippedRooms.forEach((r) => {
      const f = r.floor ?? "0";
      map[f] = map[f] || [];
      map[f].push(r);
    });
    return Object.keys(map)
      .sort((a, b) => Number(a) - Number(b))
      .map((k) => ({ floor: k, rooms: map[k] }));
  }, [rooms]);

  if (trippedFloors.length === 0) {
    return (
      <div className="card all-normal">
        <span className="all-normal-icon">&#10003;</span>
        All breakers normal — no active trips
      </div>
    );
  }

  return (
    <div className="floor-grid">
      {trippedFloors.map((f) => (
        <div key={f.floor} className="floor-card card">
          <div className="floor-title">Floor {f.floor}</div>
          <div className="rooms">
            {f.rooms.map((r) => {
              const trippedBreakers = (r.breakers || []).filter(
                (b) => b.status === "TRIPPED"
              );
              return (
                <div
                  key={r.id}
                  className="room-tile tripped-tile"
                  onClick={() => navigate(`/rooms/${r.id}`)}
                >
                  <div className="room-id">{r.id}</div>
                  <div className="breaker-row">
                    {trippedBreakers.map((b) => (
                      <div
                        key={b.id}
                        className="breaker tripped"
                        title={`${b.id}: TRIPPED`}
                      >
                        {b.id}
                      </div>
                    ))}
                  </div>
                  <div className="room-meta">
                    <span className="status tripped">Tripped</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
