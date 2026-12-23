import { useState } from "react";
import { apiRequest } from "../../api";

// Şirket ve öğretim üyesi için aynı onay/ret formu.
export default function DecisionForm({ path, onDecided, approveDisabled = false }) {
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function decide(action) {
    if (busy) return;
    setError("");
    const cleanComment = comment.trim();
    if (action === "reject" && !cleanComment) {
      setError("Reddederken açıklama yazmak zorunludur.");
      return;
    }
    setBusy(true);
    try {
      await apiRequest(`${path}/${action}`, {
        method: "POST",
        body: { comment: cleanComment },
      });
      setComment("");
      onDecided();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="review-form">
      <label className="field">
        Karar açıklaması (ret için zorunlu)
        <textarea
          rows={3}
          value={comment}
          onChange={(event) => setComment(event.target.value)}
          disabled={busy}
        />
      </label>
      {error && <div className="alert" role="alert">{error}</div>}
      <div className="actions">
        <button type="button" className="btn btn-inline btn-danger" disabled={busy} onClick={() => decide("reject")}>
          Reddet
        </button>
        <button type="button" className="btn btn-inline" disabled={busy || approveDisabled} onClick={() => decide("approve")}>
          {busy ? "İşleniyor…" : "Onayla"}
        </button>
      </div>
    </div>
  );
}
