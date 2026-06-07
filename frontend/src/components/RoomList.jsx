// src/components/RoomList.jsx
import { useEffect, useMemo, useState } from "react";
import { fetchRooms } from "../api";
import { useNavigate } from "react-router-dom";

export default function RoomList() {
  const [rooms, setRooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const navigate = useNavigate();

  useEffect(() => {
    let mounted = true;
    fetchRooms()
      .then((r) => { if (mounted) setRooms(r || []); })
      .catch(() => { if (mounted) setRooms([]); })
      .finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);

  const pageSize = 12;
  const filtered = useMemo(() => {
    return rooms.filter((r) => {
      if (filter && r.status !== filter) return false;
      if (query && !(`${r.id}`.toLowerCase().includes(query.toLowerCase()) || (r.floor && `${r.floor}`.includes(query)))) return false;
      return true;
    });
  }, [rooms, filter, query]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const pageItems = filtered.slice((page - 1) * pageSize, page * pageSize);

  useEffect(() => { setPage(1); }, [filter, query]);

  if (loading) return <div className="content">Loading rooms…</div>;

  return (
    <div className="room-list-page">
      <div className="toolbar" style={{display:"flex",gap:12,alignItems:"center",marginBottom:12}}>
        <input placeholder="Search room or floor" value={query} onChange={e=>setQuery(e.target.value)} />
        <select value={filter} onChange={e=>setFilter(e.target.value)}>
          <option value="">All Status</option>
          <option value="Normal">Normal</option>
          <option value="Tripped">Tripped</option>
          <option value="Warning">Warning</option>
        </select>
        <div style={{marginLeft:"auto"}}>{filtered.length} rooms</div>
      </div>

      <table className="room-table">
        <thead>
          <tr>
            <th>Room</th>
            <th>Floor</th>
            <th>Status</th>
            <th>Breakers</th>
            <th>Last Updated</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {pageItems.map(r => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.floor ?? "-"}</td>
              <td><span className={`status ${r.status?.toLowerCase()}`}>{r.status}</span></td>
              <td>{(r.breakers || []).length}</td>
              <td>{r.lastUpdated ?? "-"}</td>
              <td>
                <button className="btn" onClick={()=>navigate(`/rooms/${r.id}`)}>Open</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="pagination" style={{marginTop:12,display:"flex",gap:8,alignItems:"center"}}>
        <button className="btn" onClick={()=>setPage(p=>Math.max(1,p-1))} disabled={page===1}>Previous</button>
        <div>Page {page} / {totalPages}</div>
        <button className="btn" onClick={()=>setPage(p=>Math.min(totalPages,p+1))} disabled={page===totalPages}>Next</button>
      </div>
    </div>
  );
}
