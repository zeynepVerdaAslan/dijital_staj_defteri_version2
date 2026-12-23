import { useState } from "react";
import PanelLayout from "../PanelLayout";
import StatusBadge from "../StatusBadge";
import DecisionHistory from "../DecisionHistory";
import { INTERNSHIP_STATUS, formatDate } from "../../labels";
import DecisionForm from "./DecisionForm";
import ReviewEntry from "./ReviewEntry";
import useResource from "./useResource";

function ResourceState({ resource, emptyText, children }) {
  if (resource.loading) return <p className="muted" role="status">Yükleniyor…</p>;
  if (resource.error) return <div className="alert" role="alert">{resource.error.message}</div>;
  if (!resource.data?.length) return <p className="muted">{emptyText}</p>;
  return children(resource.data);
}

function ReviewInternship({ internship, waitingStatus, isCompany, revision, onDecided }) {
  const entries = useResource(`/logbook/internship/${internship.id}`, revision);
  return (
    <>
      <section className="panel-card">
        <div className="panel-card-head">
          <h2>Staj başvurusu</h2>
          <StatusBadge status={internship.status} labels={INTERNSHIP_STATUS} />
        </div>
        <dl className="info-grid">
          <dt>Öğrenci</dt>
          <dd>{internship.student.first_name} {internship.student.last_name} · {internship.student.student_no}</dd>
          <dt>Şirket</dt><dd>{internship.company.name}</dd>
          <dt>Başlangıç</dt><dd>{formatDate(internship.start_date)}</dd>
          <dt>Bitiş</dt><dd>{formatDate(internship.end_date)}</dd>
          <dt>Danışman</dt>
          <dd>{internship.advisor ? `${internship.advisor.first_name} ${internship.advisor.last_name}` : "Henüz atanmadı"}</dd>
        </dl>
        <div className="application-history">
          <DecisionHistory path={`/internships/${internship.id}/decisions`} refreshKey={revision} />
        </div>
        {internship.status === waitingStatus && (
          <>
            {isCompany && !internship.advisor && (
              <div className="notice notice-warning">Danışman atanmadan başvuru onaylanamaz.</div>
            )}
            <DecisionForm
              path={`/internships/${internship.id}`}
              approveDisabled={isCompany && !internship.advisor}
              onDecided={onDecided}
            />
          </>
        )}
      </section>
      <section className="panel-card">
        <div className="panel-card-head"><h2>Staj defteri kayıtları</h2></div>
        <ResourceState resource={entries} emptyText="Henüz gönderilmiş defter kaydı yok.">
          {(list) => (
            <div className="entry-list">
              {list.map((entry) => (
                <ReviewEntry
                  key={entry.id}
                  entry={entry}
                  waitingStatus={waitingStatus}
                  onDecided={onDecided}
                />
              ))}
            </div>
          )}
        </ResourceState>
      </section>
    </>
  );
}

export default function ReviewPanel({ role }) {
  const isCompany = role === "company";
  const waitingStatus = isCompany ? "pending_company_approval" : "pending_instructor_approval";
  const [revision, setRevision] = useState(0);
  const [selectedId, setSelectedId] = useState(null);
  const [statusFilter, setStatusFilter] = useState("");
  const internships = useResource(isCompany ? "/internships/company" : "/internships/advised", revision);
  const pending = useResource("/logbook/pending", revision);

  // #2 henüz backend'de yok. Defter onay kuyruğu bundan bağımsız çalışır.
  const missingAdvised = !isCompany && [404, 405, 422].includes(internships.error?.status);
  const selected = internships.data?.find((item) => item.id === selectedId);
  const filtered = internships.data?.filter((item) => !statusFilter || item.status === statusFilter);

  function refresh() {
    setRevision((value) => value + 1);
  }

  return (
    <PanelLayout
      title={isCompany ? "Şirket Paneli" : "Öğretim Görevlisi Paneli"}
      description="Staj başvurularını ve günlük defter kayıtlarını inceleyip değerlendirebilirsiniz."
    >
      <section className="panel-card">
        <div className="panel-card-head">
          <h2>{isCompany ? "Başvurular ve stajyerler" : "Danışmanı olduğunuz stajlar"}</h2>
          <button type="button" className="btn btn-inline btn-small btn-secondary" onClick={refresh}>Yenile</button>
        </div>
        {missingAdvised ? (
          <p className="notice">Danışmanlık listesi henüz kullanıma hazır değil. Onay bekleyen defter kayıtlarını aşağıdan değerlendirebilirsiniz.</p>
        ) : (
          <ResourceState resource={internships} emptyText="Görüntülenecek staj bulunamadı.">
            {() => (
              <>
                <label className="field review-filter">
                  Duruma göre filtrele
                  <select value={statusFilter} onChange={(event) => { setStatusFilter(event.target.value); setSelectedId(null); }}>
                    <option value="">Tümü</option>
                    {Object.entries(INTERNSHIP_STATUS).filter(([value]) => value !== "draft").map(([value, label]) => (
                      <option key={value} value={value}>{label}</option>
                    ))}
                  </select>
                </label>
                {!filtered.length && <p className="muted">Bu durumda staj bulunamadı.</p>}
                <ul className="review-list">
                  {filtered.map((item) => (
                    <li key={item.id} className={selectedId === item.id ? "review-selected" : undefined}>
                      <div>
                        <strong>{item.student.first_name} {item.student.last_name}</strong>
                        <div className="muted small">{item.student.student_no} · {item.company.name}</div>
                        <div className="muted small">{formatDate(item.start_date)} – {formatDate(item.end_date)}</div>
                      </div>
                      <StatusBadge status={item.status} labels={INTERNSHIP_STATUS} />
                      <button type="button" className="btn btn-inline btn-small btn-secondary" aria-pressed={selectedId === item.id} onClick={() => setSelectedId(selectedId === item.id ? null : item.id)}>
                        {selectedId === item.id ? "Kapat" : "İncele"}
                      </button>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </ResourceState>
        )}
      </section>
      {selected ? (
        <>
          <div className="actions review-back">
            <button className="btn btn-inline btn-secondary" type="button" onClick={() => setSelectedId(null)}>Onay kuyruğuna dön</button>
          </div>
          <ReviewInternship key={selected.id} internship={selected} waitingStatus={waitingStatus} isCompany={isCompany} revision={revision} onDecided={refresh} />
        </>
      ) : (
        <section className="panel-card">
          <div className="panel-card-head"><h2>Onay bekleyen defter kayıtları</h2></div>
          <ResourceState resource={pending} emptyText="Onayınızı bekleyen defter kaydı yok.">
            {(list) => (
              <div className="entry-list">
                {list.map((entry) => (
                  <ReviewEntry key={entry.id} entry={entry} waitingStatus={waitingStatus} onDecided={refresh} />
                ))}
              </div>
            )}
          </ResourceState>
        </section>
      )}
    </PanelLayout>
  );
}
