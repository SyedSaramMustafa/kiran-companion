"use client";

import type { StreamStep } from "@/lib/types";
import { AGENT_META, INTENT_TO_AGENT } from "@/lib/display";

// Turn a raw stream step into a friendly, human label.
function describe(step: StreamStep): string {
  switch (step.type) {
    case "routed":
      return "Understanding what you need…";
    case "agent_selected": {
      const agent = INTENT_TO_AGENT[step.intent || ""] || "awareness_guide";
      const meta = AGENT_META[agent];
      return `Bringing in the ${meta.label} ${meta.icon}`;
    }
    case "tool_call": {
      const city = (step.args?.city as string) || "your area";
      if (step.name === "find_facilities") return `Looking up clinics near ${city}…`;
      return `Using ${step.name}…`;
    }
    default:
      return "Thinking…";
  }
}

export default function ActivityFeed({ steps }: { steps: StreamStep[] }) {
  return (
    <div className="animate-fade-up rounded-2xl border border-ink/10 bg-surface/70 p-4 shadow-card">
      <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-ink/50">
        <span className="flex gap-1">
          <span className="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-rose" />
          <span className="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-rose [animation-delay:0.2s]" />
          <span className="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-rose [animation-delay:0.4s]" />
        </span>
        Kiran is working
      </div>
      <ul className="space-y-1.5">
        {steps.map((s, i) => (
          <li key={i} className="flex items-center gap-2 text-sm text-ink/80">
            <span className="text-safe">✓</span>
            {describe(s)}
          </li>
        ))}
        {steps.length === 0 && (
          <li className="text-sm text-ink/60">Understanding what you need…</li>
        )}
      </ul>
    </div>
  );
}
