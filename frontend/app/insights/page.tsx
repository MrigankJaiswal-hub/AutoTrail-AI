"use client";

import { useEffect, useMemo, useState } from "react";
import { apiGet } from "@/hooks/useApi";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend,
  ScatterChart, Scatter
} from "recharts";

type PhaseRow = { phase: string; success: number; total: number; rate: number };
type PairRow = { molecule: string; disease: string; count: number };

export default function InsightsPage() {
  const [phase, setPhase] = useState<PhaseRow[]>([]);
  const [pairs, setPairs] = useState<PairRow[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiGet("/insights/trials")
      .then((d) => {
        setPhase(d.success_by_phase || []);
        setPairs(d.top_pairs || []);
      })
      .catch((e) => setErr(String(e?.message || e)));
  }, []);

  // Optional: precompute a nicer label for the tooltip
  const phaseData = useMemo(
    () => phase.map(r => ({ ...r, ratePct: Math.round((r.rate ?? 0) * 100) })),
    [phase]
  );

  return (
    <div className="container">
      <h1>Intelligent Trial Insights</h1>
      {err && <div className="alert error">{err}</div>}

      <div className="card" style={{ height: 320 }}>
        <h3>Success Rate by Phase</h3>
        <ResponsiveContainer width="100%" height="85%">
          <BarChart data={phaseData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="phase" />
            {/* Format Y ticks as percentages without LabelList */}
            <YAxis tickFormatter={(v: number) => `${Math.round(v * 100)}%`} />
            <Tooltip
              formatter={(value: any, name: any) => {
                if (typeof value === "number") return [`${Math.round(value * 100)}%`, "Success Rate"];
                return [value, name];
              }}
            />
            <Legend />
            <Bar dataKey="rate" name="Success Rate" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card" style={{ height: 360 }}>
        <h3>Molecule–Disease Pair Frequency</h3>
        <ResponsiveContainer width="100%" height="85%">
          <ScatterChart>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="molecule" type="category" name="Molecule" />
            <YAxis dataKey="count" type="number" name="Count" />
            <Tooltip />
            <Scatter data={pairs} name="Pairs" />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
