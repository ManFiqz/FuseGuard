import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

const ROLE_LABEL = {
  manager:    "Manager",
  technician: "Technician",
  frontdesk:  "Front Desk",
};

export default function Header() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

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
        <button className="btn" style={{ fontSize: 12, padding: "5px 12px" }} onClick={() => navigate("/alerts")}>
          Alerts
        </button>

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
