"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { apiPost } from "@/hooks/useApi";
import LoadingSpinner from "./LoadingSpinner";

export default function RunWizard() {
  const router = useRouter();

  const [disease, setDisease] = useState("Parkinson's");
  const [moleculesTxt, setMoleculesTxt] = useState("Ambroxol");
  const [phase, setPhase] = useState("II");
  const [userIdInput, setUserIdInput] = useState("demo");

  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  // Normalize user ID
  const userId = useMemo(() => {
    const v = (userIdInput ?? "").trim();
    if (!v || v === "undefined" || v === "null") return "demo";
    return v;
  }, [userIdInput]);

  // Parse molecules
  const molecules = useMemo(
    () =>
      (moleculesTxt || "")
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    [moleculesTxt]
  );

  const canSubmit =
    disease.trim().length > 0 && molecules.length > 0 && !loading;

  const submit = async () => {
    if (!canSubmit) return;

    setErr(null);
    setLoading(true);

    try {
      const payload = {
        disease: disease.trim(),
        molecules,
        phase: (phase || "II").trim(),
        user_id: userId,
      };

      const res = await apiPost("/agent/run", payload, {}, 120000);

      if (!res) {
        throw new Error("Empty response from agent.");
      }
      if (res.detail) {
        const d =
          typeof res.detail === "string"
            ? res.detail
            : JSON.stringify(res.detail);
        throw new Error(d);
      }

      const runId: string | undefined = res.runId || res.run_id;
      if (!runId) throw new Error("No runId returned.");

      router.push(
        `/agent/results?runId=${encodeURIComponent(
          runId
        )}&userId=${encodeURIComponent(userId)}`
      );
    } catch (e: any) {
      console.error(e);
      setErr(String(e?.message || e));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card" style={{ position: "relative" }}>
      {loading && (
        <LoadingSpinner text="Agent is analyzing & building dossier..." />
      )}

      <div className="form">
        <label>Disease</label>
        <input
          value={disease}
          onChange={(e) => setDisease(e.target.value)}
        />

        <label>Molecules (comma-separated)</label>
        <input
          value={moleculesTxt}
          onChange={(e) => setMoleculesTxt(e.target.value)}
        />

        <label>Phase</label>
        <select value={phase} onChange={(e) => setPhase(e.target.value)}>
          <option value="I">I</option>
          <option value="II">II</option>
          <option value="III">III</option>
        </select>

        <label>User</label>
        <input
          value={userIdInput}
          onChange={(e) => setUserIdInput(e.target.value)}
        />

        <button
          className="btn primary"
          onClick={submit}
          disabled={!canSubmit}
        >
          {loading ? "Running…" : "Run Agent"}
        </button>

        {!canSubmit && (
          <div className="muted" style={{ marginTop: 8 }}>
            Enter a disease and at least one molecule to continue.
          </div>
        )}
      </div>

      {err && <div className="alert error">{err}</div>}
    </div>
  );
}
