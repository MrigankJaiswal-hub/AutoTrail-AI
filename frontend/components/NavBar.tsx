"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";

export default function NavBar() {
  const [showBedrockInfo, setShowBedrockInfo] = useState(false);

  return (
    <>
      <header className="navbar">
        <div className="nav-left">
          <Link href="/" className="brand">
            <Image src="/logo.png" alt="logo" width={28} height={28} />
            <span>AutoTrial.AI</span>
          </Link>
        </div>

        <nav className="nav-right">
          <Link href="/agent">Agent</Link>
          <Link href="/runs">Runs</Link>
          <Link href="/dossier">Dossier</Link>

          <button
            onClick={() => setShowBedrockInfo(true)}
            style={{ background: "none", border: "none", cursor: "pointer" }}
          >
            Bedrock
          </button>
        </nav>
      </header>

      {showBedrockInfo && (
        <div style={modal.overlay}>
          <div style={modal.box}>
            <h2>🚧 Amazon Bedrock Integration</h2>
            <p>This feature is under active development.</p>

            <ul>
              <li>✔ Claude / Titan models</li>
              <li>✔ Secure IAM-based execution</li>
              <li>✔ Scalable agent reasoning</li>
            </ul>

            <p style={{ opacity: 0.7 }}>
              Currently running in local inference mode.
            </p>

            <button onClick={() => setShowBedrockInfo(false)}>Close</button>
          </div>
        </div>
      )}
    </>
  );
}

const modal = {
  overlay: {
    position: "fixed" as const,
    inset: 0,
    background: "rgba(0,0,0,0.6)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    zIndex: 9999,
  },
  box: {
    background: "#0f172a",
    padding: 30,
    borderRadius: 12,
    maxWidth: 420,
    color: "#e5e7eb",
  },
};
