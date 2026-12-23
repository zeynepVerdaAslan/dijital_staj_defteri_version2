import { useAuth } from "../auth/AuthContext";

export default function PanelLayout({ title, description, children }) {
  const { user, logout } = useAuth();

  return (
    <>
      <header className="site-header">
        <div className="site-header-inner">
          <div className="site-logo" style={{ fontSize: "0.8rem" }}>ETÜ</div>
          <div>
            <div className="site-title">Erzurum Teknik Üniversitesi</div>
            <div className="site-subtitle">Staj Koordinatörlüğü</div>
          </div>
          <div className="site-user">
            <span>{user?.username}</span>
            <button className="btn btn-inline btn-small btn-header" onClick={logout}>Çıkış yap</button>
          </div>
        </div>
      </header>
      <main className="panel-page">
        <div className="panel-title">
          <h1>{title}</h1>
          <p className="muted">{description}</p>
        </div>
        {children}
      </main>
      <footer className="site-footer">
        © {new Date().getFullYear()} Erzurum Teknik Üniversitesi · Dijital Staj Defteri Sistemi
      </footer>
    </>
  );
}
