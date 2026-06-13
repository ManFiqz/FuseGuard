import { useEffect, useState, Fragment } from "react";
import { fetchStaff, createStaff, updateStaff, deleteStaff } from "../api";
import { useAuth } from "../auth/AuthContext";

const ROLE_META = {
  manager:    { label: "Manager",    color: "#3b82f6", dim: "rgba(59,130,246,0.12)"  },
  technician: { label: "Technician", color: "#f59e0b", dim: "rgba(245,158,11,0.12)" },
  frontdesk:  { label: "Front Desk", color: "#6b8cb5", dim: "rgba(107,140,181,0.12)" },
};

const FLOORS = [1, 2, 3, 4];

const EMPTY_FORM = { name: "", email: "", role: "technician", floors: [], password: "" };

function initials(name = "") {
  return name.split(" ").slice(0, 2).map(w => w[0]?.toUpperCase() ?? "").join("");
}

function RoleBadge({ role }) {
  const m = ROLE_META[role] ?? { label: role, color: "#6b8cb5", dim: "rgba(107,140,181,0.12)" };
  return (
    <span style={{
      background: m.dim, color: m.color, border: `1px solid ${m.color}33`,
      fontSize: 11, fontWeight: 700, padding: "2px 8px", borderRadius: 20,
      textTransform: "uppercase", letterSpacing: "0.5px",
    }}>
      {m.label}
    </span>
  );
}

function Avatar({ name, role }) {
  const color = ROLE_META[role]?.color ?? "#6b8cb5";
  return (
    <div style={{
      width: 34, height: 34, borderRadius: "50%", flexShrink: 0,
      background: `${color}22`, border: `1px solid ${color}44`,
      display: "flex", alignItems: "center", justifyContent: "center",
      fontSize: 12, fontWeight: 700, color,
    }}>
      {initials(name)}
    </div>
  );
}

function FloorToggle({ selected, onChange }) {
  function toggle(f) {
    onChange(selected.includes(f) ? selected.filter(x => x !== f) : [...selected, f]);
  }
  return (
    <div style={{ display: "flex", gap: 6 }}>
      {FLOORS.map(f => (
        <button
          key={f}
          type="button"
          onClick={() => toggle(f)}
          style={{
            width: 36, height: 30, borderRadius: 5, border: "1px solid",
            cursor: "pointer", fontSize: 12, fontWeight: 600,
            transition: "all 0.15s",
            background:   selected.includes(f) ? "rgba(59,130,246,0.18)" : "rgba(255,255,255,0.04)",
            borderColor:  selected.includes(f) ? "rgba(59,130,246,0.5)"  : "rgba(255,255,255,0.1)",
            color:        selected.includes(f) ? "#3b82f6" : "#6b8cb5",
          }}
        >
          {f}
        </button>
      ))}
    </div>
  );
}

export default function Staff() {
  const { user: me } = useAuth();
  const [staff,       setStaff]       = useState([]);
  const [loading,     setLoading]     = useState(true);
  const [showForm,    setShowForm]    = useState(false);
  const [editing,     setEditing]     = useState(null);   // user object
  const [form,        setForm]        = useState(EMPTY_FORM);
  const [formError,   setFormError]   = useState("");
  const [saving,      setSaving]      = useState(false);
  const [deleteId,    setDeleteId]    = useState(null);   // id awaiting confirm
  const [deleteError, setDeleteError] = useState("");

  useEffect(() => {
    fetchStaff()
      .then(setStaff)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  // ── Form helpers ────────────────────────────────────────────────────────────
  function openAdd() {
    setEditing(null);
    setForm(EMPTY_FORM);
    setFormError("");
    setShowForm(true);
  }

  function openEdit(u) {
    setEditing(u);
    setForm({ name: u.name, email: u.email, role: u.role, floors: u.floors ?? [], password: "" });
    setFormError("");
    setShowForm(true);
  }

  function closeForm() { setShowForm(false); setEditing(null); setFormError(""); }

  function setField(key, value) { setForm(f => ({ ...f, [key]: value })); }

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    setFormError("");
    try {
      if (editing) {
        const payload = { name: form.name, email: form.email, role: form.role, floors: form.floors };
        if (form.password) payload.password = form.password;
        const updated = await updateStaff(editing.id, payload);
        setStaff(s => s.map(u => u.id === updated.id ? updated : u));
      } else {
        const created = await createStaff({ ...form });
        setStaff(s => [...s, created].sort((a, b) => a.name.localeCompare(b.name)));
      }
      closeForm();
    } catch (err) {
      setFormError(err.response?.data?.error ?? "Something went wrong. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  // ── Delete ──────────────────────────────────────────────────────────────────
  async function handleDelete(id) {
    setDeleteError("");
    try {
      await deleteStaff(id);
      setStaff(s => s.filter(u => u.id !== id));
      setDeleteId(null);
    } catch (err) {
      setDeleteError(err.response?.data?.error ?? "Could not delete. Try again.");
    }
  }

  // ── Render ──────────────────────────────────────────────────────────────────
  return (
    <div>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
        <div>
          <h2 style={{ marginBottom: 2 }}>Staff Management</h2>
          <p className="muted">{staff.length} team member{staff.length !== 1 ? "s" : ""}</p>
        </div>
        <button className="btn" onClick={openAdd}>+ Add Staff Member</button>
      </div>

      {/* Table */}
      <div className="card" style={{ padding: 0 }}>
        {loading ? (
          <div className="muted" style={{ padding: 20 }}>Loading staff…</div>
        ) : staff.length === 0 ? (
          <div className="muted" style={{ padding: 20 }}>No staff members yet. Add one to get started.</div>
        ) : (
          <table className="room-table">
            <thead>
              <tr>
                <th style={{ width: 40 }} />
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Floors</th>
                <th style={{ textAlign: "right" }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {staff.map(u => (
                <Fragment key={u.id}>
                  <tr style={{ opacity: deleteId === u.id ? 0.5 : 1 }}>
                    <td><Avatar name={u.name} role={u.role} /></td>
                    <td>
                      <div style={{ fontWeight: 600, fontSize: 13 }}>{u.name}</div>
                      {u.id === me?.id && (
                        <div style={{ fontSize: 10, color: "#3b82f6", marginTop: 1 }}>You</div>
                      )}
                    </td>
                    <td style={{ color: "var(--text-2)", fontSize: 13 }}>{u.email}</td>
                    <td><RoleBadge role={u.role} /></td>
                    <td>
                      {(u.floors ?? []).length === 0 ? (
                        <span style={{ color: "var(--text-3)", fontSize: 12 }}>All floors</span>
                      ) : (
                        <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                          {(u.floors ?? []).sort().map(f => (
                            <span key={f} style={{
                              fontSize: 11, fontWeight: 600, padding: "1px 7px",
                              borderRadius: 3, background: "rgba(255,255,255,0.06)",
                              border: "1px solid rgba(255,255,255,0.1)", color: "var(--text-2)",
                            }}>
                              F{f}
                            </span>
                          ))}
                        </div>
                      )}
                    </td>
                    <td>
                      <div style={{ display: "flex", gap: 6, justifyContent: "flex-end" }}>
                        <button
                          className="btn btn-secondary"
                          style={{ fontSize: 12, padding: "4px 10px" }}
                          onClick={() => openEdit(u)}
                        >
                          Edit
                        </button>
                        <button
                          className="btn"
                          style={{ fontSize: 12, padding: "4px 10px", background: u.id === me?.id ? "#2a3a4a" : "rgba(239,68,68,0.15)", color: u.id === me?.id ? "var(--text-3)" : "var(--red)", border: "1px solid", borderColor: u.id === me?.id ? "transparent" : "rgba(239,68,68,0.25)" }}
                          onClick={() => { if (u.id !== me?.id) { setDeleteId(u.id); setDeleteError(""); } }}
                          disabled={u.id === me?.id}
                          title={u.id === me?.id ? "Cannot delete your own account" : "Delete"}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>

                  {/* Inline delete confirmation row */}
                  {deleteId === u.id && (
                    <tr>
                      <td colSpan={6}>
                        <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "8px 10px", background: "rgba(239,68,68,0.07)", borderRadius: 6 }}>
                          <span style={{ fontSize: 13, color: "var(--text)" }}>
                            Remove <strong>{u.name}</strong> from the system?
                          </span>
                          {deleteError && <span style={{ color: "var(--red)", fontSize: 12 }}>{deleteError}</span>}
                          <div style={{ marginLeft: "auto", display: "flex", gap: 8 }}>
                            <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => { setDeleteId(null); setDeleteError(""); }}>
                              Cancel
                            </button>
                            <button className="btn" style={{ fontSize: 12, background: "var(--red)" }} onClick={() => handleDelete(u.id)}>
                              Yes, Remove
                            </button>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Add / Edit modal */}
      {showForm && (
        <div className="modal-overlay" onClick={closeForm}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 style={{ margin: 0, fontSize: 16 }}>
                {editing ? `Edit — ${editing.name}` : "Add Staff Member"}
              </h3>
              <button
                onClick={closeForm}
                style={{ background: "none", border: "none", color: "var(--text-2)", fontSize: 20, cursor: "pointer", lineHeight: 1, padding: "0 4px" }}
              >
                ×
              </button>
            </div>

            <form className="modal-body" onSubmit={handleSave}>
              {formError && (
                <div style={{ background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.3)", color: "#f87171", borderRadius: 5, padding: "8px 12px", marginBottom: 14, fontSize: 13 }}>
                  {formError}
                </div>
              )}

              <div className="form-field">
                <label className="form-label">Full Name</label>
                <input
                  placeholder="e.g. Ahmad Razif"
                  value={form.name}
                  onChange={e => setField("name", e.target.value)}
                  required
                />
              </div>

              <div className="form-field">
                <label className="form-label">Email Address</label>
                <input
                  type="email"
                  placeholder="e.g. ahmad@hotel.com"
                  value={form.email}
                  onChange={e => setField("email", e.target.value)}
                  required
                />
              </div>

              <div className="form-field">
                <label className="form-label">Role</label>
                <select value={form.role} onChange={e => setField("role", e.target.value)}>
                  <option value="technician">Technician</option>
                  <option value="manager">Manager</option>
                  <option value="frontdesk">Front Desk</option>
                </select>
              </div>

              <div className="form-field">
                <label className="form-label">Floor Assignments</label>
                <div style={{ marginTop: 4 }}>
                  <FloorToggle selected={form.floors} onChange={v => setField("floors", v)} />
                </div>
                <div style={{ fontSize: 11, color: "var(--text-3)", marginTop: 5 }}>
                  {form.floors.length === 0 ? "No floors selected — staff can see all floors" : `Assigned to floor${form.floors.length > 1 ? "s" : ""}: ${form.floors.sort().join(", ")}`}
                </div>
              </div>

              <div className="form-field">
                <label className="form-label">
                  {editing ? "New Password" : "Password"}
                  {editing && <span style={{ color: "var(--text-3)", fontWeight: 400, marginLeft: 6 }}>(leave blank to keep current)</span>}
                </label>
                <input
                  type="password"
                  placeholder={editing ? "Leave blank to keep current password" : "Minimum 6 characters"}
                  value={form.password}
                  onChange={e => setField("password", e.target.value)}
                  required={!editing}
                  autoComplete="new-password"
                />
              </div>

              <div style={{ display: "flex", gap: 8, marginTop: 20 }}>
                <button type="submit" className="btn" disabled={saving}>
                  {saving ? "Saving…" : editing ? "Save Changes" : "Create Account"}
                </button>
                <button type="button" className="btn btn-secondary" onClick={closeForm}>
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
