// Staff.jsx
import { useState } from "react";

const initial = [
  { id: 1, name: "Marcus Thorne", email: "m.thorne@fuseguard.com", role: "Technician", floors: [1,2] },
  { id: 2, name: "Sarah Jenkins", email: "s.jenkins@fuseguard.com", role: "Manager", floors: [3] },
];

export default function Staff() {
  const [staff, setStaff] = useState(initial);
  const [form, setForm] = useState({ name:"", email:"", role:"Technician", floors:"" });

  function add() {
    if (!form.name || !form.email) return;
    setStaff(s => [...s, { id: Date.now(), name: form.name, email: form.email, role: form.role, floors: form.floors.split(",").map(f=>f.trim()).filter(Boolean).map(Number) }]);
    setForm({ name:"", email:"", role:"Technician", floors:"" });
  }

  return (
    <div className="staff-page">
      <h2>Staff Directory</h2>

      <div className="card" style={{marginBottom:12}}>
        <h4>Create Account</h4>
        <input placeholder="Full name" value={form.name} onChange={e=>setForm(f=>({...f,name:e.target.value}))} />
        <input placeholder="Work email" value={form.email} onChange={e=>setForm(f=>({...f,email:e.target.value}))} />
        <select value={form.role} onChange={e=>setForm(f=>({...f,role:e.target.value}))}>
          <option>Technician</option>
          <option>Manager</option>
          <option>Admin</option>
        </select>
        <input placeholder="Floor assignments (comma separated)" value={form.floors} onChange={e=>setForm(f=>({...f,floors:e.target.value}))} />
        <div style={{marginTop:8}}>
          <button className="btn" onClick={add}>Create Account</button>
        </div>
      </div>

      <section>
        <h3>Active Staff</h3>
        <table className="room-table">
          <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Floors</th></tr></thead>
          <tbody>
            {staff.map(s => (
              <tr key={s.id}>
                <td>{s.name}</td>
                <td>{s.email}</td>
                <td>{s.role}</td>
                <td>{(s.floors || []).join(", ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
