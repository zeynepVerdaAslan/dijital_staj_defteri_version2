import { useEffect, useState } from "react";
import PanelLayout from "../components/PanelLayout";
import { apiRequest } from "../api";
import InternshipApplication from "../components/student/InternshipApplication";
import Logbook from "../components/student/Logbook";

// Defter, staj başladıktan sonra anlamlıdır; bitmiş/iptal stajın kayıtları da görüntülenir.
const LOGBOOK_VISIBLE_STATUSES = ["active", "completed", "cancelled"];

export default function StudentPanel() {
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
    <PanelLayout
      title="Öğrenci Paneli"
      description="Staj başvurunuzu ve günlük staj defterinizi buradan yönetebilirsiniz."
    >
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
    </PanelLayout>
  );
}
