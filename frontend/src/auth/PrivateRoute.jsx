import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthContext";

// roles (optional): array of allowed roles, e.g. ["manager"]
export default function PrivateRoute({ children, roles }) {
  const { user } = useAuth();

  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />;

  return children;
}
