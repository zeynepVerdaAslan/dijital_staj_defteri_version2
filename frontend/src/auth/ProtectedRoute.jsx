import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthContext";
import { homePathForRole } from "../roles";

// Sayfayı sadece belirtilen rol görebilir.
// Giriş yoksa login'e, rol uymuyorsa kendi paneline gönderir.
export default function ProtectedRoute({ role, children }) {
  const { user, loading } = useAuth();

  if (loading) return <p className="muted">Yükleniyor…</p>;
  if (!user) return <Navigate to="/giris" replace />;
  if (user.role !== role) return <Navigate to={homePathForRole(user.role)} replace />;

  return children;
}