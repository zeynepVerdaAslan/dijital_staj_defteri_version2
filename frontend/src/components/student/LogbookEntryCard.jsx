import { useState } from "react";
import { apiRequest } from "../../api";
import StatusBadge from "../StatusBadge";
import EntryForm from "./EntryForm";
import EntryAttachments from "./EntryAttachments";
import EntryDecisions from "./EntryDecisions";
import { EDITABLE_STATUSES, LOGBOOK_STATUS, formatDate } from "../../labels";

// Tek bir defter kaydı: içerik, durum, düzenle / sil / gönder işlemleri,
// açılınca dosya ekleri ve karar geçmişi.
export default function LogbookEntryCard({ entry, internship, onChange }) {
  const [editing, setEditing] = useState(false);
  // Düzeltme istenen kayıtta öğrenci gerekçeyi hemen görsün diye ayrıntılar açık başlar.
  const [expanded, setExpanded] = useState(entry.status === "returned_to_student");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const editable = EDITABLE_STATUSES.includes(entry.status);
  const internshipActive = internship.status === "active";

  async function run(action) {
    setError("");
    setBusy(true);
    try {
      await action();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleSave(body) {
    const saved = await apiRequest(`/logbook/${entry.id}`, { method: "PUT", body });
    setEditing(false);
    onChange(saved);
  }

  function handleSubmit() {
    if (!window.confirm("Bu kayıt şirket onayına gönderilsin mi? Gönderdikten sonra düzenleyemezsiniz.")) return;
    run(async () => {
      const saved = await apiRequest(`/logbook/${entry.id}/submit`, { method: "POST" });
      onChange(saved);
    });
  }

  function handleDelete() {
    const message = entry.status === "returned_to_student"
      ? "Bu kayıt, ekleri ve karar geçmişiyle birlikte kalıcı olarak silinecek. Emin misiniz?"
      : "Bu kayıt ve ekleri kalıcı olarak silinecek. Emin misiniz?";
    if (!window.confirm(message)) return;
    run(async () => {
      await apiRequest(`/logbook/${entry.id}`, { method: "DELETE" });
      onChange(null, entry.id);
    });
  }

  return (
    <article className={`entry-card entry-${entry.status}`}>
      <header className="entry-head">
        <div className="entry-date">{formatDate(entry.entry_date)}</div>
        <StatusBadge status={entry.status} labels={LOGBOOK_STATUS} />
      </header>

      {editing ? (
        <EntryForm
          internship={internship}
          initial={entry}
          submitLabel="Değişiklikleri kaydet"
          onSave={handleSave}
          onCancel={() => setEditing(false)}
        />
      ) : (
        <p className="entry-content">{entry.content}</p>
      )}

      {error && <div className="alert">{error}</div>}

      {!editing && (
        <div className="actions">
          <button
            className="btn btn-inline btn-small btn-link"
            onClick={() => setExpanded((v) => !v)}
          >
            {expanded ? "Ayrıntıları gizle" : "Ekler ve karar geçmişi"}
          </button>
          {editable && (
            <>
              <button
                className="btn btn-inline btn-small btn-secondary"
                onClick={() => setEditing(true)}
                disabled={busy || !internshipActive}
                title={internshipActive ? undefined : "Staj aktif değilken kayıt düzenlenemez."}
              >
                Düzenle
              </button>
              <button className="btn btn-inline btn-small btn-danger" onClick={handleDelete} disabled={busy}>
                Sil
              </button>
              <button
                className="btn btn-inline btn-small"
                onClick={handleSubmit}
                disabled={busy || !internshipActive}
                title={internshipActive ? undefined : "Staj aktif değilken kayıt gönderilemez."}
              >
                Şirket onayına gönder
              </button>
            </>
          )}
        </div>
      )}

      {expanded && (
        <div className="entry-details">
          <EntryAttachments entryId={entry.id} editable={editable} />
          <EntryDecisions entryId={entry.id} refreshKey={entry.status} />
        </div>
      )}
    </article>
  );
}
