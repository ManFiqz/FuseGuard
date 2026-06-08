import { useEffect, useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { useSocket } from "../hooks/useSocket";
import { fetchSummary } from "../api";

const ROLE_LABEL = {
  manager:    "Manager",
  technician: "Technician",
  frontdesk:  "Front Desk",
};

export default function Header() {
  const navigate  = useNavigate();
  const location  = useLocation();
  const { user, logout } = useAuth();
  const [count, setCount] = useState(0);

  // Initial count from summary
  useEffect(() => {
    fetchSummary()
      .then(s => setCount(s.activeAlerts ?? 0))
      .catch(() => {});
  }, []);

  // Clear badge when the user is on the alerts page
  useEffect(() => {
    if (location.pathname === "/alerts") setCount(0);
  }, [location.pathname]);

  // Live updates via Socket.IO
  useSocket({
    new_alert:      ()  => setCount(c => c + 1),
    alert_resolved: ()  => setCount(c => Math.max(0, c - 1)),
  });

  function handleAlertsClick() {
    setCount(0);
    navigate("/alerts");
  }

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="header">
      <div className="header-left">
        <span className="brand-small">FuseGuard</span>
      </div>

      <div className="header-right">
        {/* Alerts button with live badge */}
        <div style={{ position: "relative" }}>
          <button
            className="btn btn-alerts"
            style={{ fontSize: 12, padding: "5px 14px" }}
            onClick={handleAlertsClick}
          >
            Alerts
          </button>
          {count > 0 && (
            <span className="alert-badge" key={count}>
              {count > 99 ? "99+" : count}
            </span>
          )}
        </div>

        <div className="header-divider" />

        <div className="header-user">
          <span className="user-name">{user?.name ?? "—"}</span>
          <span className="user-role">{ROLE_LABEL[user?.role] ?? user?.role}</span>
        </div>

        <button className="btn btn-logout" onClick={handleLogout}>Sign Out</button>
      </div>
    </header>
  );
}
