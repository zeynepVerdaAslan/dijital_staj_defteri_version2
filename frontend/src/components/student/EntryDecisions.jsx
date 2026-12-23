import DecisionHistory from "../DecisionHistory";

export default function EntryDecisions({ entryId, refreshKey }) {
  return <DecisionHistory path={`/logbook/${entryId}/decisions`} refreshKey={refreshKey} />;
}
