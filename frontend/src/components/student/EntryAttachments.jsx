import { useEffect, useRef, useState } from "react";
import { apiRequest } from "../../api";

// Backend'deki ALLOWED_ATTACHMENT_EXTENSIONS ve MAX_ATTACHMENT_SIZE ile aynı tutulmalı
// (app/api_related_files/routers/logbook.py). Son kontrolü yine backend yapar.
const ALLOWED_EXTENSIONS = [
  ".jpg", ".jpeg", ".png", ".webp", ".gif",
  ".py", ".java", ".c", ".cpp", ".cs", ".js", ".ts", ".sql", ".txt", ".md", ".json",
  ".dwg", ".dxf", ".step", ".stp", ".stl",
];
const MAX_SIZE = 5 * 1024 * 1024;

function extensionOf(name) {
  const dot = name.lastIndexOf(".");
  return dot === -1 ? "" : name.slice(dot).toLowerCase();
}

// Defter kaydının dosya ekleri: listeleme, yükleme ve silme.
// editable false ise sadece liste gösterilir.
export default function EntryAttachments({ entryId, editable }) {
  const [attachments, setAttachments] = useState(null);
  const [file, setFile] = useState(null);
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const fileInput = useRef(null);

  useEffect(() => {
    let ignore = false;
    apiRequest(`/logbook/${entryId}/attachments`)
      .then((data) => { if (!ignore) setAttachments(data); })
      .catch((err) => { if (!ignore) setError(err.message); });
    return () => { ignore = true; };
  }, [entryId]);

  async function reload() {
    setAttachments(await apiRequest(`/logbook/${entryId}/attachments`));
  }

  async function handleUpload(event) {
    event.preventDefault();
    setError("");
    if (!file) return;

    if (!ALLOWED_EXTENSIONS.includes(extensionOf(file.name))) {
      setError("Bu dosya türü desteklenmiyor.");
      return;
    }
    if (file.size > MAX_SIZE) {
      setError("Dosya en fazla 5 MB olabilir.");
      return;
    }

    const form = new FormData();
    form.append("file", file);
    form.append("description", description.trim());

    setBusy(true);
    try {
      await apiRequest(`/logbook/${entryId}/attachments`, { method: "POST", body: form });
      setFile(null);
      setDescription("");
      if (fileInput.current) fileInput.current.value = "";
      await reload();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete(attachment) {
    if (!window.confirm(`"${attachment.file_name}" dosyası silinsin mi?`)) return;
    setError("");
    setBusy(true);
    try {
      await apiRequest(`/logbook/attachments/${attachment.id}`, { method: "DELETE" });
      await reload();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="sub-section">
      <h4>Dosya ekleri</h4>

      {attachments === null && !error && <p className="muted small">Yükleniyor…</p>}
      {attachments && attachments.length === 0 && (
        <p className="muted small">Bu kayda eklenmiş dosya yok.</p>
      )}
      {attachments && attachments.length > 0 && (
        <ul className="attachment-list">
          {attachments.map((a) => (
            <li key={a.id}>
              <div>
                <a href={a.file_url} target="_blank" rel="noreferrer">{a.file_name}</a>
                {a.description && <div className="muted small">{a.description}</div>}
              </div>
              {editable && (
                <button
                  className="btn btn-inline btn-small btn-danger"
                  onClick={() => handleDelete(a)}
                  disabled={busy}
                >
                  Sil
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      {error && <div className="alert">{error}</div>}

      {editable && (
        <form className="upload-form" onSubmit={handleUpload}>
          <input
            ref={fileInput}
            type="file"
            accept={ALLOWED_EXTENSIONS.join(",")}
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
          <input
            type="text"
            className="input"
            placeholder="Açıklama (isteğe bağlı)"
            maxLength={200}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
          <button className="btn btn-inline btn-small" type="submit" disabled={busy || !file}>
            {busy ? "Yükleniyor…" : "Dosya yükle"}
          </button>
          <p className="muted small upload-hint">
            Görsel, kod ve CAD dosyaları yüklenebilir; en fazla 5 MB.
          </p>
        </form>
      )}
    </div>
  );
}
