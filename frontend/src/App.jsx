import "./styles.css";
import { Routes, Route } from "react-router-dom";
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
            <Route path="/alerts" element={<AlertCenter />} />
            <Route path="/reports" element={<Reports />} />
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
