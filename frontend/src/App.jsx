import "./styles.css";
import { Routes, Route, useNavigate } from "react-router-dom";
import { AuthProvider } from "./auth/AuthContext";
import PrivateRoute from "./auth/PrivateRoute";
import LoginPage from "./auth/LoginPage";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Dashboard from "./components/Dashboard";
import RoomList from "./components/RoomList";
import RoomDetail from "./components/RoomDetail";
import AlertCenter from "./components/AlertCenter";
import Reports from "./components/Reports";
import Settings from "./components/Settings";
import Staff from "./components/Staff";
import RoomManagement from "./components/RoomManagement";
import IncidentReports from "./components/IncidentReports";

function NotFound() {
  const navigate = useNavigate();
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "60vh", gap: 16, textAlign: "center" }}>
      <div style={{ fontSize: 48, fontWeight: 800, color: "var(--text-3)" }}>404</div>
      <div style={{ fontSize: 18, fontWeight: 600, color: "var(--text)" }}>Page not found</div>
      <p className="muted" style={{ maxWidth: 320 }}>The page you're looking for doesn't exist or you don't have permission to view it.</p>
      <button className="btn" onClick={() => navigate("/")}>Back to Dashboard</button>
    </div>
  );
}

function AppShell() {
  return (
    <div className="app">
      <Sidebar />
      <div className="main">
        <Header />
        <div className="content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/rooms" element={<RoomList />} />
            <Route path="/rooms/:id" element={<RoomDetail />} />
            <Route path="/room-management" element={
              <PrivateRoute roles={["manager"]}>
                <RoomManagement />
              </PrivateRoute>
            } />
            <Route path="/alerts" element={<AlertCenter />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/incident-reports" element={
              <PrivateRoute roles={["manager"]}>
                <IncidentReports />
              </PrivateRoute>
            } />
            <Route path="/settings" element={
              <PrivateRoute roles={["manager"]}>
                <Settings />
              </PrivateRoute>
            } />
            <Route path="/staff" element={
              <PrivateRoute roles={["manager"]}>
                <Staff />
              </PrivateRoute>
            } />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/*" element={
          <PrivateRoute>
            <AppShell />
          </PrivateRoute>
        } />
      </Routes>
    </AuthProvider>
  );
}
