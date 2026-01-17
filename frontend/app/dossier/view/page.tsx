"use client";

import { useSearchParams } from "next/navigation";
import { useState } from "react";
import LoadingSpinner from "@/components/LoadingSpinner";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "";

export default function DossierViewPage() {
  const params = useSearchParams();
  const runId = params.get("runId");
  const userId = params.get("userId") || "demo";

  const [loading, setLoading] = useState(true);

  if (!API_BASE) {
    return (
      <div className="alert error">
        ❌ NEXT_PUBLIC_API_BASE not set in .env.local
      </div>
    );
  }

  if (!runId) {
    return (
      <div className="alert">
        ⚠️ Missing <code>runId</code>. Please build a dossier first.
      </div>
    );
  }

  const src = `${API_BASE}/dossier/preview/${encodeURIComponent(
    runId
  )}?user_id=${encodeURIComponent(userId)}`;

  return (
    <div className="container">
      <h1>Dossier Viewer</h1>
      <p className="muted">
        Run ID: <code>{runId}</code> • User: <code>{userId}</code>
      </p>

      <div
        style={{
          position: "relative",
          border: "1px solid #e5e7eb",
          borderRadius: 8,
          height: "80vh",
          marginTop: "1rem",
          overflow: "hidden",
        }}
      >
        {loading && <LoadingSpinner text="Rendering dossier..." />}

        <iframe
          src={src}
          onLoad={() => setLoading(false)}
          style={{ width: "100%", height: "100%", border: "none" }}
          sandbox="allow-same-origin allow-scripts"
        />
      </div>
    </div>
  );
}
