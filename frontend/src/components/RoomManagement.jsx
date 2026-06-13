import { useEffect, useState } from "react";
import { fetchRooms, updateRoom } from "../api";

export default function RoomManagement() {
  const [rooms,   setRooms]   = useState([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);  // room object
  const [form,    setForm]    = useState(null);
  const [saving,  setSaving]  = useState(false);
  const [error,   setError]   = useState("");

  useEffect(() => {
    fetchRooms()
      .then(r => setRooms(r || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  function openEdit(room) {
    const circuits = {};
    (room.breakers ?? []).forEach(b => {
      circuits[b.id] = b.name === b.id ? "" : b.name;
    });
    setForm({ name: room.name || `Room ${room.id}`, floor: String(room.floor ?? ""), circuits });
    setEditing(room);
    setError("");
  }

  function closeEdit() { setEditing(null); setForm(null); setError(""); }

  function setCircuit(label, val) {
    setForm(f => ({ ...f, circuits: { ...f.circuits, [label]: val } }));
  }

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      const updated = await updateRoom(editing.id, {
        name: form.name,
        floor: form.floor,
        circuits: form.circuits,
      });
      setRooms(prev => prev.map(r => r.id === updated.id ? updated : r));
      closeEdit();
    } catch (err) {
      setError(err.response?.data?.error ?? "Failed to save. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <div className="muted" style={{ padding: 24 }}>Loading rooms…</div>;

  return (
    <div>
      <div style={{ marginBottom: 20 }}>
        <h2 style={{ marginBottom: 2 }}>Room Management</h2>
        <p className="muted">Edit room names and circuit labels for all rooms.</p>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <table className="room-table">
          <thead>
            <tr>
              <th>Room</th>
              <th>Floor</th>
              <th>Circuits</th>
              <th style={{ width: 80 }} />
            </tr>
          </thead>
          <tbody>
            {rooms.map(r => (
              <tr key={r.id}>
                <td style={{ fontWeight: 600 }}>{r.name}</td>
                <td style={{ color: "var(--text-2)" }}>Floor {r.floor}</td>
                <td>
                  <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
                    {(r.breakers ?? []).map(b => (
                      <span key={b.id} style={{
                        fontSize: 10, fontWeight: 600, padding: "2px 7px", borderRadius: 3,
                        background: "rgba(255,255,255,0.05)", border: "1px solid var(--border)",
                        color: "var(--text-2)",
                      }}>
                        {b.id}: {b.name}
                      </span>
                    ))}
                  </div>
                </td>
                <td>
                  <button
                    className="btn btn-secondary"
                    style={{ fontSize: 12, padding: "4px 10px" }}
                    onClick={() => openEdit(r)}
                  >
                    Edit
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Edit modal */}
      {editing && form && (
        <div className="modal-overlay" onClick={closeEdit}>
          <div className="modal" style={{ maxWidth: 480 }} onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 style={{ margin: 0, fontSize: 16 }}>Edit Room {editing.id}</h3>
              <button
                onClick={closeEdit}
                style={{ background: "none", border: "none", color: "var(--text-2)", fontSize: 20, cursor: "pointer", lineHeight: 1, padding: "0 4px" }}
              >×</button>
            </div>

            <form className="modal-body" onSubmit={handleSave}>
              {error && (
                <div style={{ background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.3)", color: "#f87171", borderRadius: 5, padding: "8px 12px", marginBottom: 14, fontSize: 13 }}>
                  {error}
                </div>
              )}

              {/* Room details */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 90px", gap: 10 }}>
                <div className="form-field" style={{ minWidth: 0 }}>
                  <label className="form-label">Room Display Name</label>
                  <input
                    value={form.name}
                    onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
                    placeholder={`Room ${editing.id}`}
                    required
                  />
                </div>
                <div className="form-field" style={{ minWidth: 0 }}>
                  <label className="form-label">Floor</label>
                  <input
                    type="number"
                    min="1"
                    value={form.floor}
                    onChange={e => setForm(f => ({ ...f, floor: e.target.value }))}
                    required
                    style={{ width: "100%", maxWidth: "90px" }}
                  />
                </div>
              </div>

              {/* Circuit names */}
              <div className="form-field" style={{ marginTop: 6 }}>
                <label className="form-label">Circuit Names</label>
                <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 6 }}>
                  {(editing.breakers ?? []).map(b => (
                    <div key={b.id} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <span style={{
                        width: 32, fontSize: 11, fontWeight: 700, color: "var(--text-3)",
                        flexShrink: 0, textAlign: "center", padding: "4px 0",
                      }}>
                        {b.id}
                      </span>
                      <input
                        value={form.circuits[b.id] ?? ""}
                        onChange={e => setCircuit(b.id, e.target.value)}
                        placeholder={b.id}
                        style={{ flex: 1 }}
                      />
                    </div>
                  ))}
                </div>
                <div style={{ fontSize: 11, color: "var(--text-3)", marginTop: 6 }}>
                  Leave blank to show the circuit label (B1, B2…) instead.
                </div>
              </div>

              <div style={{ display: "flex", gap: 8, marginTop: 20 }}>
                <button type="submit" className="btn" disabled={saving}>
                  {saving ? "Saving…" : "Save Changes"}
                </button>
                <button type="button" className="btn btn-secondary" onClick={closeEdit}>
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
