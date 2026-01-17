"use client";
import RunWizard from "@/components/RunWizard";
import VoiceAsk from "@/components/VoiceAsk";

export default function AgentPage() {
  return (
    <div style={{ padding: 24 }}>
      <h1>Start a New Agent Run</h1>
      <p className="muted">
        Provide a disease and one or more candidate molecules. The agent will plan → call tools → refine → write artifacts.
      </p>
      <RunWizard />
    </div>
  );
}
<VoiceAsk onTranscript={(t) => {
  // map a natural question to pre-fill the wizard
  // e.g., if it contains “Parkinson”, set disease; “Ambroxol”, set molecule
  console.log("Heard:", t);
}}/>
