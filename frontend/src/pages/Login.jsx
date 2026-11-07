import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { homePathForRole } from "../roles";

// Tek giriş ekranı: öğrenci, şirket ve öğretim görevlisi buradan girer.
// Rol backend'den gelir, kullanıcı kendi paneline yönlendirilir.
export default function Login() {
  const { user, login, logout } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Admin, Django admin panelini kullanır.
  if (user?.role === "admin") {
    return (
      <div className="login-page">
        <div className="login-card">
          <h1>Yönetici hesabı</h1>
          <p className="muted">Yönetici işlemleri Django admin panelinden yapılır.</p>
          <a href="/admin/">Admin paneline git</a>
          <br /><br />
          <button className="btn" onClick={logout}>Çıkış yap</button>
        </div>
      </div>
    );
  }

  // Zaten giriş yapılmışsa kendi paneline git.
  if (user) return <Navigate to={homePathForRole(user.role)} replace />;

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const loggedInUser = await login(email.trim(), password);
      if (loggedInUser.role !== "admin") {
        navigate(homePathForRole(loggedInUser.role), { replace: true });
      }
    } catch (err) {
      setError(err.message || "Giriş yapılamadı.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header className="site-header">
        <div className="site-header-inner">
          <div className="site-logo" style={{ fontSize: "0.8rem" }}>ETÜ</div>
          <div>
            <div className="site-title">Erzurum Teknik Üniversitesi</div>
            <div className="site-subtitle">Staj Koordinatörlüğü</div>
          </div>
        </div>
      </header>

      <div className="login-page">
        <div className="login-card">
          <h1>Dijital Staj Defteri</h1>
          <p className="muted">Lütfen kurumsal e-posta adresiniz ve şifrenizle giriş yapınız.</p>

          <form onSubmit={handleSubmit}>
            <label className="field">
              E-posta
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </label>

            <label className="field">
              Şifre
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            </label>

            {error && <div className="alert">{error}</div>}

            <button className="btn" type="submit" disabled={loading || !email || !password}>
              {loading ? "Giriş yapılıyor…" : "Giriş Yap"}
            </button>
          </form>

          <div className="login-note">
            Öğrenci, şirket yetkilisi ve öğretim görevlisi girişi
          </div>
        </div>
      </div>

      <footer className="site-footer">
        © {new Date().getFullYear()} Erzurum Teknik Üniversitesi · Dijital Staj Defteri Sistemi
      </footer>
    </>
  );
}