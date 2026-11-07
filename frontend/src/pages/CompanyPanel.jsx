import { useAuth } from "../auth/AuthContext";

export default function CompanyPanel() {
  const { logout } = useAuth();

  return (
    <div className="login-page">
      <div className="login-card">
        <h1>Şirket Paneli</h1>
        <br />
        <button className="btn" onClick={logout}>Çıkış yap</button>
      </div>
    </div>
  );
}