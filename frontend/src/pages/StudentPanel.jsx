import { useEffect, useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../api";
import InternshipApplication from "../components/student/InternshipApplication";
import Logbook from "../components/student/Logbook";

// Defter, staj başladıktan sonra anlamlıdır; bitmiş/iptal stajın kayıtları da görüntülenir.
const LOGBOOK_VISIBLE_STATUSES = ["active", "completed", "cancelled"];

export default function StudentPanel() {
  const { user, logout } = useAuth();
  const [internship, setInternship] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    apiRequest("/internships/my")
      .then((list) => { if (!ignore) setInternship(list[0] ?? null); })
      .catch((err) => { if (!ignore) setError(err.message); })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, []);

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
          <h1>Öğrenci Paneli</h1>
          <p className="muted">Staj başvurunuzu ve günlük staj defterinizi buradan yönetebilirsiniz.</p>
        </div>

        {loading && <p className="muted">Yükleniyor…</p>}
        {error && <div className="alert">{error}</div>}

        {!loading && !error && (
          <>
            <InternshipApplication internship={internship} onChange={setInternship} />

            {internship && LOGBOOK_VISIBLE_STATUSES.includes(internship.status) ? (
              <Logbook internship={internship} />
            ) : internship && (
              <section className="panel-card">
                <div className="panel-card-head"><h2>Staj Defteri</h2></div>
                <div className="notice">
                  Staj defteri, başvurunuz onaylanıp staj başladıktan sonra açılır.
                </div>
              </section>
            )}
          </>
        )}
      </main>

      <footer className="site-footer">
        © {new Date().getFullYear()} Erzurum Teknik Üniversitesi · Dijital Staj Defteri Sistemi
      </footer>
    </>
  );
}
