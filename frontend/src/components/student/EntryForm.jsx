import { useState } from "react";
import { todayIso } from "../../labels";

// Defter kaydı formu: yeni kayıt ve düzenleme aynı formu kullanır.
// Tarih staj tarihleri arasında ve bugünden ileri olmamalı (backend de kontrol eder).
export default function EntryForm({ internship, initial, submitLabel, onSave, onCancel }) {
  // Yeni kayıtta tarih bugünle (yerel saat) dolu gelir.
  const [entryDate, setEntryDate] = useState(initial?.entry_date ?? todayIso());
  const [content, setContent] = useState(initial?.content ?? "");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const today = todayIso();
  const maxDate = internship.end_date < today ? internship.end_date : today;

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    if (!content.trim()) {
      setError("Kayıt içeriği boş olamaz.");
      return;
    }
    setBusy(true);
    try {
      await onSave({ entry_date: entryDate, content });
      if (!initial) {
        setEntryDate(todayIso());
        setContent("");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="entry-form" onSubmit={handleSubmit}>
      <label className="field field-narrow">
        Tarih
        <input
          type="date"
          value={entryDate}
          min={internship.start_date}
          max={maxDate}
          onChange={(e) => setEntryDate(e.target.value)}
          required
        />
      </label>
      <label className="field">
        Yapılan çalışmalar
        <textarea
          rows={5}
          value={content}
          placeholder="Bugün staj yerinde yaptığınız çalışmaları yazınız…"
          onChange={(e) => setContent(e.target.value)}
          required
        />
      </label>

      {error && <div className="alert">{error}</div>}

      <div className="actions">
        {onCancel && (
          <button type="button" className="btn btn-inline btn-secondary" onClick={onCancel} disabled={busy}>
            Vazgeç
          </button>
        )}
        <button className="btn btn-inline" type="submit" disabled={busy}>
          {busy ? "Kaydediliyor…" : submitLabel}
        </button>
      </div>
    </form>
  );
}
