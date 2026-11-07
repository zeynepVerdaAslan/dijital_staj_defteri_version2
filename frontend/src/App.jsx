import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import ProtectedRoute from "./auth/ProtectedRoute";
import { homePathForRole } from "./roles";
import Login from "./pages/Login";
import StudentPanel from "./pages/StudentPanel";
import CompanyPanel from "./pages/CompanyPanel";
import InstructorPanel from "./pages/InstructorPanel";

// Ana sayfa: giriş yapılmışsa paneline, yapılmamışsa login'e gönderir.
function Home() {
  const { user, loading } = useAuth();
  if (loading) return <p className="muted">Yükleniyor…</p>;
  return <Navigate to={user ? homePathForRole(user.role) : "/giris"} replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/giris" element={<Login />} />
      <Route path="/ogrenci" element={<ProtectedRoute role="student"><StudentPanel /></ProtectedRoute>} />
      <Route path="/sirket" element={<ProtectedRoute role="company"><CompanyPanel /></ProtectedRoute>} />
      <Route path="/akademisyen" element={<ProtectedRoute role="instructor"><InstructorPanel /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}