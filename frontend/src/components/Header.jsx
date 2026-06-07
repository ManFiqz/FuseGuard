import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

const ROLE_LABEL = {
  manager: "Manager",
  technician: "Technician",
  frontdesk: "Front Desk",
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
      <div className="left">
        <div className="brand-small">FuseGuard</div>
      </div>
      <div className="right">
        <button className="btn" onClick={() => navigate("/alerts")}>Alerts</button>
        <div className="user-info">
          <span className="user-name">{user?.name ?? "—"}</span>
          <span className="user-role">{ROLE_LABEL[user?.role] ?? user?.role}</span>
        </div>
        <button className="btn btn-logout" onClick={handleLogout}>Sign Out</button>
      </div>
    </header>
  );
}
