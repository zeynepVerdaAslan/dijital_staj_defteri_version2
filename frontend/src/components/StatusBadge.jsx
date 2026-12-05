// Durum kodunu Türkçe, renkli bir etiket olarak gösterir.
// labels: INTERNSHIP_STATUS veya LOGBOOK_STATUS (src/labels.js)
export default function StatusBadge({ status, labels }) {
  return (
    <span className={`badge badge-${status}`}>
      {labels[status] ?? status}
    </span>
  );
}
