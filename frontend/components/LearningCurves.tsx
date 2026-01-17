"use client";

import { useEffect, useState } from "react";
import { apiGet } from "@/hooks/useApi";

type Row = { ts?: number; endpoint?: string; c?: string };

export default function LearningCurves() {
  const [rows, setRows] = useState<Row[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    // This component is a placeholder for Athena-driven charts.
    // If you expose a backend proxy for Athena queries, call it here.
    // For now, render an informative placeholder.
    (async () => {
      try {
        setRows([]);
      } catch (e: any) {
        setErr(String(e?.message || e));
      }
    })();
  }, []);

  return (
    <div className="card">
      <h3>Learning Curves (Athena)</h3>
      <p className="muted">Once your Athena proxy endpoint is available, this will render top endpoints and trends from past runs.</p>
      {err && <div className="alert error">{err}</div>}
      {!rows.length && <div className="muted">No data yet.</div>}
    </div>
  );
}
