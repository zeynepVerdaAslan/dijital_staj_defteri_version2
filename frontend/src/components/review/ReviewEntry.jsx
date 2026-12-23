import { useState } from "react";
import StatusBadge from "../StatusBadge";
import EntryAttachments from "../student/EntryAttachments";
import EntryDecisions from "../student/EntryDecisions";
import { LOGBOOK_STATUS, formatDate } from "../../labels";
import DecisionForm from "./DecisionForm";

export default function ReviewEntry({ entry, waitingStatus, onDecided }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <article className={`entry-card entry-${entry.status}`}>
      <header className="entry-head">
        <div>
          {entry.student_no && (
            <div className="review-student">
              {entry.student_first_name} {entry.student_last_name} · {entry.student_no}
            </div>
          )}
          <div className="entry-date">{formatDate(entry.entry_date)}</div>
        </div>
        <StatusBadge status={entry.status} labels={LOGBOOK_STATUS} />
      </header>
      <p className="entry-content">{entry.content}</p>
      <button
        type="button"
        className="btn btn-inline btn-small btn-link"
        aria-expanded={expanded}
        onClick={() => setExpanded((value) => !value)}
      >
        {expanded ? "Ayrıntıları gizle" : "Ekler ve karar geçmişi"}
      </button>
      {entry.status === waitingStatus && (
        <DecisionForm path={`/logbook/${entry.id}`} onDecided={onDecided} />
      )}
      {expanded && (
        <div className="entry-details">
          <EntryAttachments entryId={entry.id} editable={false} />
          <EntryDecisions entryId={entry.id} refreshKey={entry.status} />
        </div>
      )}
    </article>
  );
}
