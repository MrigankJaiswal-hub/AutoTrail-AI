// Output visualization
"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { apiGet } from "@/hooks/useApi";
import AgentTimeline from "@/components/AgentTimeline";

type Summary = {
  run_id: string;
  disease: string;
  molecules: string[];
  n_citations: number;
  reg_flags: string[];
  start_ts: number;
  status: string;
};

export default function ResultsPage() {
  const params = useSearchParams();
  const runId = params.get("runId");

  // ✅ sanitize userId coming from URL
  const rawUserId = params.get("userId");
  const userId = rawUserId && rawUserId !== "undefined" && rawUserId !== "null" && rawUserId !== ""
    ? rawUserId
    : "demo";

  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (!runId) return;
    setLoading(true);
    apiGet(`/agent/status/${runId}?user_id=${encodeURIComponent(userId)}`)
      .then((res) => setSummary(res))
      .catch((e) => setErr(String(e?.message || e)))
      .finally(() => setLoading(false));
  }, [runId, userId]);

  if (!runId) return <div className="alert">Missing <code>runId</code>. Start a run first.</div>;
  if (loading) return <div className="spinner">Loading results…</div>;
  if (err) return <div className="alert error">{err}</div>;

  return (
    <div>
      <h1>Run Results</h1>
      <p className="muted">Run ID: <code>{runId}</code> • User: <code>{userId}</code></p>
      <div className="grid">
        <div className="card">
          <h3>Overview</h3>
          <ul>
            <li><strong>Disease:</strong> {summary?.disease}</li>
            <li><strong>Molecules:</strong> {summary?.molecules?.join(", ")}</li>
            <li><strong>Status:</strong> {summary?.status}</li>
            <li><strong>Citations:</strong> {summary?.n_citations}</li>
          </ul>
        </div>
        <AgentTimeline runId={runId} userId={userId} />
      </div>
      <div className="cta-row">
        <a className="btn" href={`/dossier?runId=${encodeURIComponent(runId)}&userId=${encodeURIComponent(userId)}`}>Build Dossier</a>
        <a className="btn" href="/runs">Back to Runs</a>
      </div>
    </div>
  );
}
