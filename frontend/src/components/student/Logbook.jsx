import { useEffect, useState } from "react";
import { apiRequest } from "../../api";
import EntryForm from "./EntryForm";
import LogbookEntryCard from "./LogbookEntryCard";

// Stajın günlük defteri: kayıt listesi ve (staj aktifken) yeni kayıt formu.
export default function Logbook({ internship }) {
  const [entries, setEntries] = useState(null);
  const [error, setError] = useState("");

  const isActive = internship.status === "active";

  useEffect(() => {
    let ignore = false;
    apiRequest(`/logbook/internship/${internship.id}`)
      .then((data) => { if (!ignore) setEntries(data); })
      .catch((err) => { if (!ignore) setError(err.message); });
    return () => { ignore = true; };
  }, [internship.id]);

  // Backend sıralaması: en yeni tarih en üstte.
  function sortEntries(list) {
    return [...list].sort((a, b) =>
      b.entry_date.localeCompare(a.entry_date) || b.created_at.localeCompare(a.created_at));
  }

  async function handleCreate(body) {
    const created = await apiRequest(`/logbook/internship/${internship.id}`, { method: "POST", body });
    setEntries((prev) => sortEntries([created, ...(prev ?? [])]));
  }

  // Kart bir kaydı değiştirdiğinde (saved) veya sildiğinde (saved=null, deletedId) çağrılır.
  function handleEntryChange(saved, deletedId) {
    setEntries((prev) => {
      if (saved === null) return prev.filter((e) => e.id !== deletedId);
      return sortEntries(prev.map((e) => (e.id === saved.id ? saved : e)));
    });
  }

  const counts = (entries ?? []).reduce((acc, e) => {
    acc[e.status] = (acc[e.status] ?? 0) + 1;
    return acc;
  }, {});

  return (
    <section className="panel-card">
      <div className="panel-card-head">
        <h2>Staj Defteri</h2>
        {entries && (
          <span className="muted small">
            {entries.length} kayıt · {counts.approved ?? 0} onaylı
            {counts.returned_to_student ? ` · ${counts.returned_to_student} düzeltme bekliyor` : ""}
          </span>
        )}
      </div>

      {isActive ? (
        <div className="new-entry">
          <h3>Yeni kayıt</h3>
          <EntryForm internship={internship} submitLabel="Taslak olarak kaydet" onSave={handleCreate} />
        </div>
      ) : (
        <div className="notice">
          Yeni defter kaydı yalnızca staj <strong>devam ederken</strong> yazılabilir.
        </div>
      )}

      {error && <div className="alert">{error}</div>}
      {!error && entries === null && <p className="muted">Kayıtlar yükleniyor…</p>}
      {entries && entries.length === 0 && (
        <p className="muted">Henüz defter kaydı yok.</p>
      )}

      <div className="entry-list">
        {entries?.map((entry) => (
          <LogbookEntryCard
            key={entry.id}
            entry={entry}
            internship={internship}
            onChange={handleEntryChange}
          />
        ))}
      </div>
    </section>
  );
}
