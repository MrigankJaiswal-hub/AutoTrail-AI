//Home dashboard
"use client";

import { useEffect, useState } from "react";
import MetricCard from "@/components/MetricCard";
import Link from "next/link";
import { apiGet } from "@/hooks/useApi";

export default function HomePage() {
  const [health, setHealth] = useState<{ ok: boolean; service: string; region: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiGet("/health")
      .then((h) => setHealth(h))
      .catch((e) => setError(String(e?.message || e)));
  }, []);

  return (
    <div>
      <h1>AutoTrial.AI</h1>
      <p className="subtitle">Agentic co-pilot for drug repurposing & trial design.</p>

      <div className="grid">
        <MetricCard title="Status" value={health?.ok ? "Online" : "Checking…"} hint={health ? `Region: ${health.region}` : ""} />
        <MetricCard title="LLM" value="Bedrock (Claude Sonnet)" hint="AgentCore orchestrated" />
        <MetricCard title="Artifacts" value="S3" hint="plan.json • dossier.html" />
        <MetricCard title="Analytics" value="Athena" hint="learning curves" />
      </div>

      {error && <div className="alert error">Backend error: {error}</div>}

      <div className="cta-row">
        <Link href="/agent" className="btn primary">Start New Run</Link>
        <Link href="/runs" className="btn">View Recent Runs</Link>
        <Link href="/dossier" className="btn">Build Dossier</Link>
      </div>

      <section className="panel">
        <h2>How the demo works</h2>
        <ol>
          <li>Go to <strong>Start New Run</strong> → choose disease & molecules → Run.</li>
          <li>You’ll be redirected to <strong>Results</strong> with your <code>runId</code>.</li>
          <li>Open <strong>Build Dossier</strong> to generate an HTML dossier stored in S3.</li>
        </ol>
      </section>
    </div>
  );
}
