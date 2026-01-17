"use client";
import { useEffect, useState } from "react";

export default function VoiceAsk({ onTranscript }: { onTranscript: (t: string)=>void }) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(false);

  useEffect(() => {
    setSupported(!!(window as any).webkitSpeechRecognition || "SpeechRecognition" in window);
  }, []);

  const start = () => {
    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SR) return;
    const rec = new SR();
    rec.lang = "en-US";
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    setListening(true);
    rec.onresult = (e: any) => {
      const t = e.results?.[0]?.[0]?.transcript || "";
      setListening(false);
      onTranscript(t);
    };
    rec.onerror = () => setListening(false);
    rec.onend = () => setListening(false);
    rec.start();
  };

  const speak = (text: string) => {
    if (!("speechSynthesis" in window)) return;
    const u = new SpeechSynthesisUtterance(text);
    window.speechSynthesis.speak(u);
  };

  return (
    <div className="card" style={{ display: "flex", gap: 8, alignItems: "center" }}>
      <button className="btn" onClick={start} disabled={!supported || listening}>
        {listening ? "Listening…" : "🎙️ Ask by Voice"}
      </button>
      <button className="btn" onClick={() => speak("Hello, ask me about your best candidate.")}>
        🔊 Test TTS
      </button>
      {!supported && <span className="muted">Speech API not supported in this browser.</span>}
    </div>
  );
}
