import { NavLink } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Sidebar() {
  const { user } = useAuth();
  const isManager = user?.role === "manager";

  return (
    <aside className="sidebar" role="navigation" aria-label="Main navigation">
      <div className="brand">FuseGuard</div>
      <nav>
        <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
          Dashboard
        </NavLink>
        <NavLink to="/rooms" className={({ isActive }) => (isActive ? "active" : "")}>
          Room List
        </NavLink>
        <NavLink to="/alerts" className={({ isActive }) => (isActive ? "active" : "")}>
          Alert Center
        </NavLink>
        <NavLink to="/reports" className={({ isActive }) => (isActive ? "active" : "")}>
          Reports
        </NavLink>
        {isManager && (
          <NavLink to="/room-management" className={({ isActive }) => (isActive ? "active" : "")}>
            Room Management
          </NavLink>
        )}
        {isManager && (
          <NavLink to="/incident-reports" className={({ isActive }) => (isActive ? "active" : "")}>
            Incident Reports
          </NavLink>
        )}
        {isManager && (
          <NavLink to="/settings" className={({ isActive }) => (isActive ? "active" : "")}>
            Settings
          </NavLink>
        )}
        {isManager && (
          <NavLink to="/staff" className={({ isActive }) => (isActive ? "active" : "")}>
            Staff
          </NavLink>
        )}
      </nav>
    </aside>
  );
}
