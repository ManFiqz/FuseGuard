// src/components/RoomDetail.jsx
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { fetchRoom } from "../api";

export default function RoomDetail() {
  const { id } = useParams();
  const [room, setRoom] = useState(null);
  const [loading, setLoading] = useState(true);
  const [note, setNote] = useState("");

  useEffect(() => {
    let mounted = true;
    fetchRoom(id)
      .then(r => { if (mounted) setRoom(r || null); })
      .catch(() => { if (mounted) setRoom(null); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, [id]);

  if (loading) return <div className="content">Loading room {id}…</div>;
  if (!room) return <div className="content">Room not found.</div>;

  return (
    <div className="room-detail-page">
      <div style={{display:"flex",justifyContent:"space-between",alignItems:"center"}}>
        <h2>Room {room.id} · Floor {room.floor}</h2>
        <div style={{display:"flex",gap:8}}>
          <button className="btn">Assign Tech</button>
          <button className="btn" onClick={()=>{ /* placeholder */ }}>Mark Resolved</button>
        </div>
      </div>

      <div style={{display:"grid",gridTemplateColumns:"1fr 360px",gap:12,marginTop:12}}>
        <div>
          <section className="card">
            <h3>Breakers</h3>
            <div style={{display:"flex",flexWrap:"wrap",gap:8}}>
              {(room.breakers || []).map(b => (
                <div key={b.id} className={`breaker large ${b.status === "TRIPPED" ? "tripped" : "on"}`}>
                  <div style={{fontWeight:700}}>{b.id}</div>
                  <div style={{fontSize:12,opacity:0.9}}>{b.status}</div>
                </div>
              ))}
            </div>
          </section>

          <section className="card" style={{marginTop:12}}>
            <h3>Activity Log</h3>
            <ul>
              {(room.activity || []).length === 0 && <li className="muted">No activity recorded</li>}
              {(room.activity || []).map((a,i) => <li key={i}>{a}</li>)}
            </ul>
          </section>
        </div>

        <aside>
          <div className="card">
            <h4>Room Info</h4>
            <div><strong>Status:</strong> <span className={`status ${room.status?.toLowerCase()}`}>{room.status}</span></div>
            <div><strong>Last Updated:</strong> {room.lastUpdated ?? "-"}</div>
            <div style={{marginTop:8}}>
              <h4>Add Note</h4>
              <textarea rows="4" value={note} onChange={e=>setNote(e.target.value)} style={{width:"100%"}} />
              <div style={{marginTop:8,display:"flex",gap:8}}>
                <button className="btn" onClick={()=>{ setNote(""); /* placeholder save */ }}>Save Note</button>
                <button className="btn" style={{background:"#444"}} onClick={()=>setNote("")}>Clear</button>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
