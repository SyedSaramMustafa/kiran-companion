"use client";

import type { Triage } from "@/lib/types";
import { CopyButton } from "./ui";

const QUESTIONS = [
  "Could this be serious, and how urgently should it be checked?",
  "What tests do I need — a clinical exam, ultrasound, or mammogram?",
  "When should I come back if it changes or does not settle?",
];

function buildSummary(triage: Triage): string {
  const date = new Date().toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
  const lines = [
    "Kiran — Summary for your doctor",
    `Date: ${date}`,
    `What I noticed: ${triage.summary || "a change in my breast"}`,
    `Kiran's guidance: ${triage.headline} (${triage.timeframe})`,
    triage.reasons?.length ? `Why it matters: ${triage.reasons.join("; ")}` : "",
    "",
    "Questions I want to ask:",
    ...QUESTIONS.map((q, i) => `${i + 1}. ${q}`),
    "",
    "Note: Kiran is an educational companion, not a diagnosis.",
  ];
  return lines.filter(Boolean).join("\n");
}

function escapeHtml(s: string): string {
  return s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c] || c));
}

export default function DoctorSummary({ triage }: { triage: Triage }) {
  const summary = buildSummary(triage);

  function printSummary() {
    const w = window.open("", "_blank", "width=620,height=720");
    if (!w) return; // popup blocked — Copy still works
    w.document.write(
      `<title>Kiran — Summary for your doctor</title>` +
        `<pre style="font-family:system-ui,sans-serif;white-space:pre-wrap;padding:28px;font-size:14px;line-height:1.7;color:#3a2230">${escapeHtml(summary)}</pre>`
    );
    w.document.close();
    w.focus();
    w.print();
  }

  return (
    <div className="animate-pop-in rounded-2xl border border-monitor/30 bg-monitor/5 p-4">
      <p className="text-xs font-semibold uppercase tracking-wide text-monitor">
        📋 Summary for your doctor
      </p>
      <p className="mt-1 text-sm text-ink/70">
        Take this with you — it notes what you found and the right questions to ask.
      </p>
      <ul className="mt-2 list-inside list-decimal space-y-0.5 text-sm text-ink/65">
        {QUESTIONS.map((q, i) => (
          <li key={i}>{q}</li>
        ))}
      </ul>
      <div className="mt-3 flex flex-wrap gap-2">
        <CopyButton text={summary} label="Copy summary" />
        <button onClick={printSummary} className="btn-ghost px-3 py-1.5 text-xs" type="button">
          🖨️ Print
        </button>
      </div>
    </div>
  );
}
