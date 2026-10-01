import { useState } from "react";
import { submitIncidentReport, uploadIncidentPhoto, incidentPhotoUrl } from "../api";

const CAUSE_OPTIONS = [
  { value: "overload", label: "Overload" },
  { value: "short_circuit", label: "Short circuit" },
  { value: "ground_fault", label: "Ground fault" },
  { value: "equipment_failure", label: "Equipment failure" },
  { value: "water_moisture", label: "Water / moisture intrusion" },
  { value: "wear_and_tear", label: "Wear and tear / aging component" },
  { value: "external_power_event", label: "External power event (surge, utility outage)" },
  { value: "human_error", label: "Human error" },
  { value: "unknown", label: "Unknown / undetermined" },
  { value: "other", label: "Other" },
];

const FIELD_LABEL_STYLE = { fontSize: 12, fontWeight: 600, color: "var(--text-2)", marginBottom: 5, display: "block" };
const SECTION_TITLE_STYLE = { fontSize: 13, fontWeight: 700, color: "var(--text)", margin: "18px 0 10px", paddingTop: 14, borderTop: "1px solid var(--border)" };
const TEXTAREA_STYLE = { width: "100%", minHeight: 70, resize: "vertical", fontFamily: "inherit" };

function Field({ label, required, hint, children }) {
  return (
    <div style={{ marginBottom: 14 }}>
      <label style={FIELD_LABEL_STYLE}>
        {label}{required && <span style={{ color: "var(--red)" }}> *</span>}
      </label>
      {children}
      {hint && <div style={{ fontSize: 11, color: "var(--text-3)", marginTop: 4 }}>{hint}</div>}
    </div>
  );
}

export default function IncidentReportForm({ alert, onClose, onSubmitted }) {
  const [form, setForm] = useState({
    causeCategory: "",
    causeDetail: "",
    narrative: "",
    actionsTaken: "",
    partsUsed: "",
    safetyObservations: "",
    recommendations: "",
    guestImpact: false,
    guestImpactNotes: "",
    downtimeMinutes: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [report, setReport] = useState(null); // set once the report has been filed
  const [photoUploading, setPhotoUploading] = useState(false);

  function update(field, value) {
    setForm(prev => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    if (!form.causeCategory) return setError("Select a cause category.");
    if (!form.narrative.trim()) return setError("Describe what happened.");
    if (!form.actionsTaken.trim()) return setError("Describe the actions taken.");
    if (form.guestImpact && !form.guestImpactNotes.trim()) {
      return setError("Guest impact is checked — add a short note on what was affected.");
    }

    setSubmitting(true);
    try {
      const numId = parseInt(alert.id.replace("AL-", ""), 10);
      const payload = {
        ...form,
        downtimeMinutes: form.downtimeMinutes ? parseInt(form.downtimeMinutes, 10) : null,
      };
      const result = await submitIncidentReport(numId, payload);
      setReport(result.report);
      onSubmitted?.(result.alert);
    } catch (err) {
      setError(err.response?.data?.error || "Could not submit report. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handlePhotoChange(e) {
    const file = e.target.files?.[0];
    if (!file || !report) return;
    setPhotoUploading(true);
    setError("");
    try {
      const updated = await uploadIncidentPhoto(report.id, file);
      setReport(updated);
    } catch {
      setError("Photo upload failed. Try a different file.");
    } finally {
      setPhotoUploading(false);
      e.target.value = "";
    }
  }

  const modalBackdropStyle = {
    position: "fixed", inset: 0, background: "rgba(0,0,0,0.6)",
    display: "flex", alignItems: "center", justifyContent: "center",
    zIndex: 1000, padding: 20,
  };
  const modalStyle = {
    background: "var(--bg-card)", border: "1px solid var(--border)",
    borderRadius: 10, width: 640, maxWidth: "100%", maxHeight: "90vh",
    overflowY: "auto", padding: 24,
  };

  return (
    <div style={modalBackdropStyle} onClick={e => e.target === e.currentTarget && !submitting && onClose()}>
      <div style={modalStyle}>
        {!report ? (
          <>
            <h3 style={{ marginBottom: 2 }}>Incident Report</h3>
            <p className="muted" style={{ marginBottom: 4, fontSize: 13 }}>
              {alert.id} · Room {alert.room}{alert.breaker && ` · ${alert.breaker}`} · {alert.title}
            </p>
            <p style={{ fontSize: 12, color: "var(--text-3)", marginBottom: 16 }}>
              A completed report is required before this alert can be marked resolved. Be specific —
              this record may be referenced for maintenance history, insurance, or compliance purposes.
            </p>

            <form onSubmit={handleSubmit}>
              <div style={SECTION_TITLE_STYLE}>Cause</div>

              <Field label="Cause category" required>
                <select value={form.causeCategory} onChange={e => update("causeCategory", e.target.value)} style={{ width: "100%" }}>
                  <option value="">Select a category…</option>
                  {CAUSE_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
              </Field>

              <Field label="Cause detail" hint="Specific component, condition, or contributing factor, if known.">
                <textarea style={TEXTAREA_STYLE} value={form.causeDetail} onChange={e => update("causeDetail", e.target.value)} />
              </Field>

              <div style={SECTION_TITLE_STYLE}>What happened</div>

              <Field label="Narrative" required hint="Describe the sequence of events: when it was noticed, what was observed on arrival, and what the situation looked like.">
                <textarea style={TEXTAREA_STYLE} value={form.narrative} onChange={e => update("narrative", e.target.value)} />
              </Field>

              <div style={SECTION_TITLE_STYLE}>Response</div>

              <Field label="Actions taken" required hint="Steps performed to diagnose and correct the issue, in order.">
                <textarea style={TEXTAREA_STYLE} value={form.actionsTaken} onChange={e => update("actionsTaken", e.target.value)} />
              </Field>

              <Field label="Parts replaced / used" hint="e.g. breaker, wiring, reed switch — include part identifiers if available.">
                <textarea style={{ ...TEXTAREA_STYLE, minHeight: 50 }} value={form.partsUsed} onChange={e => update("partsUsed", e.target.value)} />
              </Field>

              <Field label="Safety observations" hint="Any hazards found (exposed wiring, water near panel, signs of arcing, etc.) and how they were mitigated.">
                <textarea style={{ ...TEXTAREA_STYLE, minHeight: 50 }} value={form.safetyObservations} onChange={e => update("safetyObservations", e.target.value)} />
              </Field>

              <Field label="Recommendations / follow-up" hint="Preventive maintenance, parts to monitor, or further inspection needed.">
                <textarea style={{ ...TEXTAREA_STYLE, minHeight: 50 }} value={form.recommendations} onChange={e => update("recommendations", e.target.value)} />
              </Field>

              <div style={SECTION_TITLE_STYLE}>Impact</div>

              <Field label="Estimated downtime (minutes)">
                <input type="number" min="0" value={form.downtimeMinutes} onChange={e => update("downtimeMinutes", e.target.value)} style={{ width: 140 }} />
              </Field>

              <Field label="">
                <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 13, cursor: "pointer" }}>
                  <input type="checkbox" checked={form.guestImpact} onChange={e => update("guestImpact", e.target.checked)} />
                  This incident affected a guest or guest room
                </label>
              </Field>

              {form.guestImpact && (
                <Field label="Guest impact details" required>
                  <textarea style={{ ...TEXTAREA_STYLE, minHeight: 50 }} value={form.guestImpactNotes} onChange={e => update("guestImpactNotes", e.target.value)} />
                </Field>
              )}

              {error && <p style={{ color: "var(--red)", fontSize: 13, marginBottom: 10 }}>{error}</p>}

              <div style={{ display: "flex", gap: 8, justifyContent: "flex-end", marginTop: 18 }}>
                <button type="button" className="btn btn-secondary" onClick={onClose} disabled={submitting}>
                  Cancel
                </button>
                <button type="submit" className="btn" disabled={submitting}>
                  {submitting ? "Submitting…" : "Submit & Resolve"}
                </button>
              </div>
            </form>
          </>
        ) : (
          <>
            <h3 style={{ marginBottom: 4 }}>Report Submitted</h3>
            <p style={{ fontSize: 13, color: "var(--text-2)", marginBottom: 16 }}>
              {alert.id} has been resolved and the report is now <strong>pending manager review</strong>.
              You can attach photos to support the report below.
            </p>

            <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 14 }}>
              {report.photos.map(p => (
                <img key={p} src={incidentPhotoUrl(p)} alt="Incident photo" style={{ width: 90, height: 90, objectFit: "cover", borderRadius: 6, border: "1px solid var(--border)" }} />
              ))}
            </div>

            <label className="btn btn-secondary" style={{ display: "inline-block", fontSize: 12, cursor: "pointer" }}>
              {photoUploading ? "Uploading…" : "Add Photo"}
              <input type="file" accept="image/*" onChange={handlePhotoChange} disabled={photoUploading} style={{ display: "none" }} />
            </label>

            {error && <p style={{ color: "var(--red)", fontSize: 13, marginTop: 10 }}>{error}</p>}

            <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 20 }}>
              <button className="btn" onClick={onClose}>Done</button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
