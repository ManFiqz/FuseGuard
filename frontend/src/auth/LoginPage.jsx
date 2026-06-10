import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "./AuthContext";
import axios from "axios";

export default function LoginPage() {
  const [email,   setEmail]   = useState("");
  const [password,setPassword]= useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [error,   setError]   = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate  = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await axios.post("/api/auth/login", { email, password });
      login(res.data.user, res.data.access_token, res.data.refresh_token);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error ?? "Login failed. Please check your credentials.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <div className="login-card card">

        {/* Brand */}
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 4 }}>
          <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#22c55e", boxShadow: "0 0 7px #22c55e" }} />
          <div className="login-brand">FuseGuard</div>
        </div>
        <p className="login-subtitle">Hotel Fuse Box Monitoring System</p>

        <form onSubmit={handleSubmit} className="login-form">
          <label>Email Address</label>
          <input
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            placeholder="your@email.com"
            required
            autoFocus
            autoComplete="email"
            style={{ width: "100%", boxSizing: "border-box" }}
          />

          <label>Password</label>
          {/* Password field with show/hide toggle */}
          <div style={{ position: "relative", width: "100%" }}>
            <input
              type={showPwd ? "text" : "password"}
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              autoComplete="current-password"
              style={{ paddingRight: 52, width: "100%", boxSizing: "border-box" }}
            />
            <button
              type="button"
              onClick={() => setShowPwd(v => !v)}
              tabIndex={-1}
              style={{
                position: "absolute", right: 10, top: "50%", transform: "translateY(-50%)",
                background: "none", border: "none", cursor: "pointer",
                color: "var(--text-2)", fontSize: 12, fontWeight: 600, padding: "2px 4px",
                letterSpacing: "0.2px",
              }}
            >
              {showPwd ? "Hide" : "Show"}
            </button>
          </div>

          {error && <div className="login-error">{error}</div>}

          <button className="btn btn-full" type="submit" disabled={loading}>
            {loading ? (
              <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                <span className="login-spinner" />
                Signing in…
              </span>
            ) : "Sign In"}
          </button>
        </form>

        <p style={{ marginTop: 20, fontSize: 11, color: "var(--text-3)", textAlign: "center" }}>
          FuseGuard · Hotel Electrical Monitoring
        </p>
      </div>
    </div>
  );
}
