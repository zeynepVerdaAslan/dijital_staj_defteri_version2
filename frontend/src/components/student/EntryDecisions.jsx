import { useEffect, useState } from "react";
import { apiRequest } from "../../api";
import { APPROVER_ROLE, DECISION, formatDateTime } from "../../labels";

// Bir defter kaydına verilmiş onay/ret kararlarının geçmişi.
// refreshKey değişince (ör. kayıt durumu değişti) liste yeniden yüklenir.
export default function EntryDecisions({ entryId, refreshKey }) {
  const [decisions, setDecisions] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    apiRequest(`/logbook/${entryId}/decisions`)
      .then((data) => { if (!ignore) { setDecisions(data); setError(""); } })
      .catch((err) => { if (!ignore) setError(err.message); });
    return () => { ignore = true; };
  }, [entryId, refreshKey]);

  return (
    <div className="sub-section">
      <h4>Karar geçmişi</h4>
      {error && <div className="alert">{error}</div>}
      {!error && decisions === null && <p className="muted small">Yükleniyor…</p>}
      {decisions && decisions.length === 0 && (
        <p className="muted small">Bu kayıt için henüz bir karar verilmedi.</p>
      )}
      {decisions && decisions.length > 0 && (
        <ul className="decision-list">
          {decisions.map((d) => (
            <li key={d.id} className={`decision decision-${d.decision}`}>
              <div className="decision-head">
                <strong>{d.approver_username}</strong>
                <span className="muted"> ({APPROVER_ROLE[d.approver_role] ?? d.approver_role})</span>
                {" "}
                <span className="decision-verb">{DECISION[d.decision] ?? d.decision}</span>
                <span className="muted small decision-date">{formatDateTime(d.decided_at)}</span>
              </div>
              {d.comment
                ? <p className="decision-comment">{d.comment}</p>
                : <p className="decision-comment muted">Açıklama yazılmadı.</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
