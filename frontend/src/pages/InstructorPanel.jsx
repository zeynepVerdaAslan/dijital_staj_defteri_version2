import { useAuth } from "../auth/AuthContext";

export default function InstructorPanel() {
  const { logout } = useAuth();

  return (
    <div className="login-page">
      <div className="login-card">
        <h1>Öğretim Görevlisi Paneli</h1>
        <br />
        <button className="btn" onClick={logout}>Çıkış yap</button>
      </div>
    </div>
  );
}