import { useEffect, useState } from "react";
import { apiRequest } from "../../api";
import StatusBadge from "../StatusBadge";
import DecisionHistory from "../DecisionHistory";
import { EDITABLE_STATUSES, INTERNSHIP_STATUS, formatDate } from "../../labels";

// Öğrencinin staj başvurusu.
// Başvuru yoksa oluşturma formu; varsa bilgileri gösterir.
// Taslak veya düzeltme istenmiş başvuru düzenlenip şirkete gönderilebilir.
export default function InternshipApplication({ internship, onChange }) {
  const [companies, setCompanies] = useState([]);
  const [companyError, setCompanyError] = useState("");
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({ company_id: "", start_date: "", end_date: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const editable = internship && EDITABLE_STATUSES.includes(internship.status);
  const showForm = !internship || editing;

  // Şirket listesi sadece form açıkken gerekir.
  useEffect(() => {
    if (!showForm || companies.length > 0) return;
    let ignore = false;
    apiRequest("/companies")
      .then((data) => { if (!ignore) setCompanies(data); })
      .catch((err) => { if (!ignore) setCompanyError(err.message); });
    return () => { ignore = true; };
  }, [showForm, companies.length]);

  function startEditing() {
    setForm({
      company_id: String(internship.company.id),
      start_date: internship.start_date,
      end_date: internship.end_date,
    });
    setError("");
    setEditing(true);
  }

  function updateField(name, value) {
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSave(event) {
    event.preventDefault();
    setError("");

    if (form.end_date < form.start_date) {
      setError("Bitiş tarihi başlangıç tarihinden önce olamaz.");
      return;
    }

    const body = {
      company_id: Number(form.company_id),
      start_date: form.start_date,
      end_date: form.end_date,
    };

    setBusy(true);
    try {
      const saved = internship
        ? await apiRequest(`/internships/${internship.id}`, { method: "PUT", body })
        : await apiRequest("/internships", { method: "POST", body });
      setEditing(false);
      onChange(saved);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmitToCompany() {
    if (!window.confirm("Başvuru şirket onayına gönderilsin mi? Gönderdikten sonra düzenleyemezsiniz.")) return;
    setError("");
    setBusy(true);
    try {
      const saved = await apiRequest(`/internships/${internship.id}/submit`, { method: "POST" });
      onChange(saved);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel-card">
      <div className="panel-card-head">
        <h2>Staj Başvurusu</h2>
        {internship && <StatusBadge status={internship.status} labels={INTERNSHIP_STATUS} />}
      </div>

      {internship && internship.status === "returned_to_student" && !editing && (
        <div className="notice notice-warning">
          Başvurunuz düzeltme için size geri gönderildi. Bilgileri düzenleyip yeniden gönderebilirsiniz.
        </div>
      )}

      {internship && !editing && (
        <>
          <dl className="info-grid">
            <dt>Şirket</dt>
            <dd>{internship.company.name}</dd>
            <dt>Başlangıç</dt>
            <dd>{formatDate(internship.start_date)}</dd>
            <dt>Bitiş</dt>
            <dd>{formatDate(internship.end_date)}</dd>
            <dt>Danışman</dt>
            <dd>
              {internship.advisor
                ? `${internship.advisor.first_name} ${internship.advisor.last_name}`
                : <span className="muted">Henüz atanmadı</span>}
            </dd>
          </dl>

          {internship.status !== "draft" && (
            <div className="application-history">
              <DecisionHistory
                key={internship.id}
                path={`/internships/${internship.id}/decisions`}
                refreshKey={internship.status}
              />
            </div>
          )}

          {error && <div className="alert">{error}</div>}

          {editable && (
            <div className="actions">
              <button className="btn btn-inline btn-secondary" onClick={startEditing} disabled={busy}>
                Düzenle
              </button>
              <button className="btn btn-inline" onClick={handleSubmitToCompany} disabled={busy}>
                Şirkete gönder
              </button>
            </div>
          )}
        </>
      )}

      {showForm && (
        <form onSubmit={handleSave}>
          {!internship && (
            <p className="muted section-intro">
              Henüz bir staj başvurunuz yok. Şirketi ve tarihleri seçerek taslak oluşturun;
              ardından şirket onayına gönderebilirsiniz.
            </p>
          )}

          {companyError && <div className="alert">Şirket listesi alınamadı: {companyError}</div>}

          <label className="field">
            Şirket
            <select
              value={form.company_id}
              onChange={(e) => updateField("company_id", e.target.value)}
              required
            >
              <option value="">Şirket seçiniz…</option>
              {companies.map((company) => (
                <option key={company.id} value={company.id}>{company.name}</option>
              ))}
            </select>
          </label>

          <div className="field-row">
            <label className="field">
              Başlangıç tarihi
              <input
                type="date"
                value={form.start_date}
                onChange={(e) => updateField("start_date", e.target.value)}
                required
              />
            </label>
            <label className="field">
              Bitiş tarihi
              <input
                type="date"
                value={form.end_date}
                min={form.start_date || undefined}
                onChange={(e) => updateField("end_date", e.target.value)}
                required
              />
            </label>
          </div>

          {error && <div className="alert">{error}</div>}

          <div className="actions">
            {editing && (
              <button
                type="button"
                className="btn btn-inline btn-secondary"
                onClick={() => { setEditing(false); setError(""); }}
                disabled={busy}
              >
                Vazgeç
              </button>
            )}
            <button className="btn btn-inline" type="submit" disabled={busy}>
              {busy ? "Kaydediliyor…" : internship ? "Değişiklikleri kaydet" : "Taslak olarak kaydet"}
            </button>
          </div>
        </form>
      )}
    </section>
  );
}
