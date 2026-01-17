//History view
"use client";

import { useEffect, useState } from "react";
import { apiGet } from "@/hooks/useApi";
import Link from "next/link";

type Row = {
  run_id: string;
  disease: string;
  molecules: string[];
  phase?: string;
  start_ts?: number;
  status: string;
  has_dossier?: boolean;
  dossier_url?: string | null;
};

export default function RunsPage() {
  const [rows, setRows] = useState<Row[]>([]);
  const [loading, setLoading] = useState(true);
  const userId = "demo";

  useEffect(() => {
    let alive = true;
    const go = async () => {
      try {
        const data = await apiGet(`/runs/?user_id=${encodeURIComponent(userId)}&limit=20`);
        if (alive) setRows(data);
      } finally {
        if (alive) setLoading(false);
      }
    };
    go();
    return () => { alive = false; };
  }, []);

  return (
    <div>
      <h1>Previous Runs</h1>
      {loading ? <div>Loading…</div> : (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left">
                <th>Run ID</th>
                <th>Disease</th>
                <th>Molecules</th>
                <th>Status</th>
                <th>Dossier</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(r => (
                <tr key={r.run_id}>
                  <td className="font-mono">{r.run_id}</td>
                  <td>{r.disease}</td>
                  <td>{(r.molecules||[]).join(", ")}</td>
                  <td>{r.status}</td>
                  <td>{r.has_dossier ? "Yes" : "No"}</td>
                  <td className="space-x-2">
                    <Link className="btn" href={`/agent/results?runId=${encodeURIComponent(r.run_id)}&userId=${encodeURIComponent(userId)}`}>Results</Link>
                    {r.has_dossier && (
                      <>
                        <Link className="btn" href={`/dossier?runId=${encodeURIComponent(r.run_id)}&userId=${encodeURIComponent(userId)}`}>Build/View</Link>
                        {r.dossier_url ? (
                          <a className="btn" href={r.dossier_url} target="_blank" rel="noreferrer">Open in Cloud</a>
                        ) : null}
                      </>
                    )}
                  </td>
                </tr>
              ))}
              {rows.length === 0 && (
                <tr><td colSpan={6}>No runs yet.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
