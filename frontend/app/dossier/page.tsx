// app/dossier/page.tsx
"use client";

import { useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { apiPost } from "@/hooks/useApi";

type BuildResponse = {
  ok?: boolean;
  style?: "html" | "pdf";
  html_s3?: string;              // s3://… key (display only)
  pdf_s3?: string;               // s3://… key (display only)
  presigned_url_html?: string;   // clickable when ENABLE_S3=true
  presigned_url_pdf?: string;    // clickable when ENABLE_S3=true
};

export default function DossierPage() {
  const params = useSearchParams();
  const initRun = params.get("runId") || "";
  const initUser = params.get("userId") || "demo";

  const [runId, setRunId] = useState(initRun);
  const [userId, setUserId] = useState(initUser);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const [htmlRes, setHtmlRes] = useState<BuildResponse | null>(null);
  const [pdfRes, setPdfRes] = useState<BuildResponse | null>(null);

  const buildHtml = async () => {
    setErr(null);
    setLoading(true);
    setHtmlRes(null);
    try {
      const res = await apiPost("/dossier/build", { runId, user_id: userId, style: "html" });
      setHtmlRes(res);
    } catch (e: any) {
      setErr(String(e?.message || e));
    } finally {
      setLoading(false);
    }
  };

  const buildPdf = async () => {
    setErr(null);
    setLoading(true);
    setPdfRes(null);
    try {
      const res = await apiPost("/dossier/build-pdf", { runId, user_id: userId, style: "pdf" });
      setPdfRes(res);
    } catch (e: any) {
      setErr(String(e?.message || e));
    } finally {
      setLoading(false);
    }
  };

  // Prefer a clickable URL for PDF:
  // 1) presigned (cloud)
  // 2) local backend route (works in LOCAL_MODE)
  // (we intentionally avoid returning s3:// for buttons/clipboard)
  const pdfUrl = useMemo(() => {
    if (!runId) return null;
    if (pdfRes?.presigned_url_pdf) return pdfRes.presigned_url_pdf;
    return `http://127.0.0.1:8000/dossier/pdf/${encodeURIComponent(runId)}`;
  }, [pdfRes?.presigned_url_pdf, runId]);

  // Prefer a clickable URL for HTML preview (inline viewer page),
  // and keep the presigned link as a separate “View in Cloud” button.
  const htmlInlineUrl = useMemo(() => {
    if (!runId) return null;
    return `/dossier/view?runId=${encodeURIComponent(runId)}&userId=${encodeURIComponent(userId)}`;
  }, [runId, userId]);

  // Copy helpers
  const copyToClipboard = async (text?: string | null) => {
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      alert("Copied to clipboard!");
    } catch {
      // Fallback
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      alert("Copied to clipboard!");
    }
  };

  return (
    <div>
      <h1>Build Dossier</h1>

      <div className="form">
        <label>Run ID</label>
        <input
          value={runId}
          onChange={(e) => setRunId(e.target.value)}
          placeholder="paste runId"
        />

        <label>User</label>
        <input
          value={userId}
          onChange={(e) => setUserId(e.target.value)}
        />

        <div className="row">
          <button className="btn primary" onClick={buildHtml} disabled={!runId || loading}>
            {loading ? "Building…" : "Build HTML"}
          </button>
          <button className="btn" onClick={buildPdf} disabled={!runId || loading}>
            {loading ? "Building…" : "Build PDF"}
          </button>
        </div>
      </div>

      {err && <div className="alert error" style={{ marginTop: 12 }}>{err}</div>}

      {(htmlRes?.ok || pdfRes?.ok) && (
        <div className="panel">
          <div className="panel-head">
            <h3>Artifacts Ready</h3>
            <span className="badge success">success</span>
          </div>

          {/* Display raw S3 keys (readable provenance), but don’t use them for buttons */}
          {(htmlRes?.html_s3 || pdfRes?.pdf_s3) && (
            <div className="kv">
              {htmlRes?.html_s3 && (
                <p>HTML (S3 key): <code>{htmlRes.html_s3}</code></p>
              )}
              {pdfRes?.pdf_s3 && (
                <p>PDF (S3 key): <code>{pdfRes.pdf_s3}</code></p>
              )}
            </div>
          )}

          <div className="row wrap">
            {/* Inline HTML viewer (LOCAL_MODE friendly) */}
            {htmlInlineUrl && (
              <a className="btn light" href={htmlInlineUrl} target="_blank" rel="noreferrer">
                Preview HTML (Inline)
              </a>
            )}

            {/* Cloud links (only if presigned provided) */}
            {htmlRes?.presigned_url_html && (
              <a className="btn primary" href={htmlRes.presigned_url_html} target="_blank" rel="noreferrer">
                View HTML in Cloud
              </a>
            )}
            {pdfRes?.presigned_url_pdf && (
              <a className="btn primary" href={pdfRes.presigned_url_pdf} target="_blank" rel="noreferrer">
                View PDF in Cloud
              </a>
            )}

            {/* Always provide a usable View/Copy for PDF (presigned or local route) */}
            {pdfUrl && (
              <>
                <a className="btn" href={pdfUrl} target="_blank" rel="noreferrer">
                  View PDF
                </a>
                <button className="btn" onClick={() => copyToClipboard(pdfUrl)}>
                  Copy PDF Link
                </button>
              </>
            )}
          </div>

          {!htmlRes?.presigned_url_html && !pdfRes?.presigned_url_pdf && (
            <p className="muted tip">
              Tip: Set <code>ENABLE_S3=true</code> with valid AWS credentials to receive presigned URLs for cloud viewing.
            </p>
          )}
        </div>
      )}

      {/* Contrast / UI polish */}
      <style jsx>{`
        .row { display: flex; gap: 12px; margin-top: 12px; }
        .wrap { flex-wrap: wrap; }
        .panel {
          margin-top: 1.25rem;
          padding: 1.25rem;
          background: #ffffff;
          border: 1px solid #d1d5db; /* darker border for contrast */
          border-radius: 12px;
          box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        }
        .panel-head {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 8px;
        }
        .panel-head h3 {
          margin: 0;
          color: #0f172a; /* slate-900 */
        }
        .badge {
          display: inline-block;
          font-size: 0.78rem;
          padding: 4px 10px;
          border-radius: 999px;
          background: #dbeafe;  /* blue-100 */
          color: #1e3a8a;       /* blue-900 */
          font-weight: 700;
        }
        .badge.success {
          background: #bbf7d0;  /* green-200 */
          color: #065f46;       /* green-800 */
        }
        .btn {
          padding: 8px 12px;
          border-radius: 8px;
          border: 1px solid #d1d5db;
          background: #ffffff;
          color: #111827;
          text-decoration: none;
          font-size: 0.95rem;
          cursor: pointer;
        }
        .btn:hover { background: #f9fafb; }
        .btn.primary {
          background: #111827;
          color: #ffffff;
          border-color: #111827;
        }
        .btn.primary:hover { background: #0b1220; }
        .btn.light {
          background: #e5e7eb;  /* gray-200 */
          color: #111827;
          border-color: #d1d5db;
        }
        .kv p { margin: 4px 0; }
        code {
          background: #f3f4f6;
          color: #111827;       /* darker for readability */
          padding: 2px 6px;
          border-radius: 6px;
        }
        .muted { color: #374151; font-size: 0.95rem; }
        .tip { margin-top: 8px; }
      `}</style>
    </div>
  );
}
