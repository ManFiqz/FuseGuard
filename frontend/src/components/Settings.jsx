// Settings.jsx
import { useState } from "react";

export default function Settings() {
  const [form, setForm] = useState({
    breakerTempWarning: 35,
    breakerTempCritical: 50,
    lineVoltageWarning: 105,
    lineVoltageCritical: 125,
    circuitLoadWarning: 15,
    circuitLoadCritical: 20,
  });
  const [saved, setSaved] = useState(false);

  function update(key, value) {
    setForm(f => ({ ...f, [key]: Number(value) }));
    setSaved(false);
  }

  function save() {
    // UI-only for now; later POST to /api/settings
    setSaved(true);
    setTimeout(()=>setSaved(false), 2500);
  }

  return (
    <div className="settings-page">
      <h2>System Configuration</h2>
      <div className="card" style={{maxWidth:720}}>
        <label>Breaker Temperature Warning (℃)</label>
        <input type="number" value={form.breakerTempWarning} onChange={e=>update("breakerTempWarning", e.target.value)} />

        <label>Breaker Temperature Critical (℃)</label>
        <input type="number" value={form.breakerTempCritical} onChange={e=>update("breakerTempCritical", e.target.value)} />

        <label>Line Voltage Warning (V)</label>
        <input type="number" value={form.lineVoltageWarning} onChange={e=>update("lineVoltageWarning", e.target.value)} />

        <label>Line Voltage Critical (V)</label>
        <input type="number" value={form.lineVoltageCritical} onChange={e=>update("lineVoltageCritical", e.target.value)} />

        <label>Circuit Load Warning (A)</label>
        <input type="number" value={form.circuitLoadWarning} onChange={e=>update("circuitLoadWarning", e.target.value)} />

        <label>Circuit Load Critical (A)</label>
        <input type="number" value={form.circuitLoadCritical} onChange={e=>update("circuitLoadCritical", e.target.value)} />

        <div style={{marginTop:12}}>
          <button className="btn" onClick={save}>Save Changes</button>
          <button className="btn" style={{marginLeft:8,background:"#444"}} onClick={()=>{ setForm({ breakerTempWarning:35, breakerTempCritical:50, lineVoltageWarning:105, lineVoltageCritical:125, circuitLoadWarning:15, circuitLoadCritical:20 }); setSaved(false); }}>Reset</button>
          {saved && <span style={{marginLeft:12,color:"#7ed957"}}>Saved</span>}
        </div>

        <hr style={{margin:"16px 0"}} />
        <div>
          <h4>Danger Zone</h4>
          <p className="muted">Factory reset nodes and wipe history are destructive actions.</p>
          <button className="btn" style={{background:"#b33"}}>Wipe History</button>
          <button className="btn" style={{marginLeft:8,background:"#b33"}}>Reset All Nodes</button>
        </div>
      </div>
    </div>
  );
}
