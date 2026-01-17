"use client";

import { useEffect, useRef, useState } from "react";
import { apiGet } from "@/hooks/useApi";

type Step = { id: string; title: string; status: string; ts?: number | null };

export default function AgentTimeline({ runId, userId }: { runId: string; userId: string }) {
  const [steps, setSteps] = useState<Step[]>([]);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);
  const tries = useRef(0);
  const stop = useRef(false);

  useEffect(() => {
    stop.current = false;
    setSteps([]);
    setMsg(null);
    setLoading(true);
    tries.current = 0;

    const tick = async () => {
      if (stop.current) return;
      tries.current += 1;
      try {
        const data = await apiGet(
        `/agent/progress/${runId}?user_id=${encodeURIComponent(userId)}`,
        {},
        8000
        );

        const s: Step[] = Array.isArray(data?.steps) ? data.steps : [];
        setSteps(s);
        if (s.length > 0) {
          setMsg(null);
        } else {
          setMsg("No progress yet. This may be a quick stubbed run.");
        }
      } catch (e: any) {
        // If backend hasn't created progress yet (404), show a gentle message and stop polling
        const t = String(e?.message || e);
        if (t.startsWith("404")) {
          setMsg("No progress yet (404). It will appear as soon as steps are available.");
          stop.current = true;
        } else if (t.includes("ABORTED") || t.toLowerCase().includes("abort")) {
          setMsg("Checking paused.");
          stop.current = true;
        } else {
          setMsg(`Progress error: ${t}`);
          // keep polling a bit in case backend comes up
        }
      } finally {
        setLoading(false);
        if (tries.current >= 10) {
          // ~15s max (with 1.5s interval)
          stop.current = true;
        }
      }
    };

    tick();
    const id = setInterval(tick, 1500);

    return () => {
      stop.current = true;
      clearInterval(id);
    };
  }, [runId, userId]);

  return (
    <div className="card">
      <h3>Agent Timeline</h3>
      {loading && steps.length === 0 ? (
        <div className="flex items-center gap-2 text-sm text-gray-600">
          <span className="inline-block h-4 w-4 animate-spin rounded-full border border-gray-300 border-t-transparent" />
          <span>Checking…</span>
        </div>
      ) : steps.length > 0 ? (
        <ol className="space-y-2">
          {steps.map((s) => (
            <li key={s.id} className="flex items-center gap-2">
              <span className={`h-2 w-2 rounded-full ${s.status === "done" ? "bg-green-600" : "bg-gray-300"}`} />
              <span>{s.title}</span>
            </li>
          ))}
        </ol>
      ) : (
        <div className="muted">{msg || "No steps yet."}</div>
      )}
    </div>
  );
}
