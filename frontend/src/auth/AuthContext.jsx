import { createContext, useContext, useState } from "react";
import { disconnectSocket } from "../hooks/useSocket";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem("fg_user");
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });

  function login(userData, accessToken, refreshToken) {
    localStorage.setItem("fg_access_token", accessToken);
    localStorage.setItem("fg_refresh_token", refreshToken);
    localStorage.setItem("fg_user", JSON.stringify(userData));
    setUser(userData);
  }

  function logout() {
    disconnectSocket();
    localStorage.removeItem("fg_access_token");
    localStorage.removeItem("fg_refresh_token");
    localStorage.removeItem("fg_user");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
