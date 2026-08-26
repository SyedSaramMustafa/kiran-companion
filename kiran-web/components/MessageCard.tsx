"use client";

import type { AgentResponse, Facility } from "@/lib/types";
import { AGENT_META, TRIAGE_META } from "@/lib/display";
import { CopyButton, SourceChips } from "./ui";
import Typewriter from "./Typewriter";
import DoctorSummary from "./DoctorSummary";
import ReminderButton from "./ReminderButton";

function FacilityRow({ f }: { f: Facility }) {
  return (
    <div className="rounded-xl border border-ink/10 bg-surface p-3">
      <div className="flex items-start justify-between gap-2">
        <p className="font-medium text-ink">{f.name}</p>
        {f.cost && (
          <span className="shrink-0 rounded-full bg-safe/10 px-2 py-0.5 text-[11px] font-medium text-safe">
            {f.cost}
          </span>
        )}
      </div>
      {f.services && (
        <p className="mt-1 text-xs text-ink/60">{f.services.join(" · ")}</p>
      )}
      {f.contact && <p className="mt-1 text-xs text-ink/70">📞 {f.contact}</p>}
      {f.website && (
        <a
          href={f.website}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-2 inline-block text-xs font-medium text-rose hover:underline"
        >
          Visit website →
        </a>
      )}
    </div>
  );
}

interface Props {
  response: AgentResponse;
  onPlay: (text: string) => void;
  onAction: (text: string) => void;
}

export default function MessageCard({ response, onPlay, onAction }: Props) {
  const meta = AGENT_META[response.agent] || AGENT_META.awareness_guide;
  const triage = response.triage && response.triage.level ? response.triage : null;
  const t = triage ? TRIAGE_META[triage.level] : null;

  return (
    <div className="animate-fade-up space-y-3">
      {/* Agent label */}
      <div className="flex items-center gap-2 text-xs font-medium text-ink/50">
        <span>{meta.icon}</span>
        <span>{meta.label}</span>
      </div>

      {/* Main reply card */}
      <div className="rounded-2xl rounded-tl-sm border border-ink/10 bg-surface p-4 shadow-card sm:p-5">
        <div className="flex items-start justify-between gap-3">
          <p className="urdu flex-1 text-xl text-ink">
            <Typewriter text={response.message} />
          </p>
          <button
            onClick={() => onPlay(response.message)}
            className="mt-1 shrink-0 rounded-full border border-ink/15 p-2 text-ink/70 transition hover:bg-surface2"
            title="Hear it in Urdu"
            type="button"
          >
            🔊
          </button>
        </div>
        <p className="mt-2 border-t border-ink/5 pt-2 text-sm leading-relaxed text-ink/60">
          <Typewriter text={response.message_en} speed={10} />
        </p>
        <SourceChips sources={response.sources} />
      </div>

      {/* Make the Monthly Companion tangible: a real calendar reminder */}
      {response.agent === "monthly_companion" && <ReminderButton />}

      {/* Triage verdict */}
      {triage && t && (
        <div className={`rounded-2xl border ${t.border} ${t.bg} p-4`}>
          <div className={`flex items-center gap-2 font-semibold ${t.color}`}>
            <span>{t.icon}</span>
            <span>{t.label}</span>
          </div>
          <p className="mt-1 text-sm text-ink/80">
            {triage.headline} <span className="text-ink/55">({triage.timeframe})</span>
          </p>
          {triage.reasons?.length > 0 && (
            <ul className="mt-2 list-inside list-disc space-y-0.5 text-sm text-ink/65">
              {triage.reasons.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ul>
          )}
          <SourceChips sources={triage.sources} />
        </div>
      )}

      {/* Take-to-the-clinic summary when action is needed */}
      {triage && (triage.level === "URGENT" || triage.level === "SOON") && (
        <DoctorSummary triage={triage} />
      )}

      {/* The sentence for someone she trusts (the "guardian" card) */}
      {response.support_sentence && (
        <div className="animate-pop-in rounded-2xl border border-rose/40 bg-rose/10 p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink/55">
            💬 If it helps, here is what you could say to someone you trust
          </p>
          <p className="urdu mt-2 text-lg text-ink">{response.support_sentence}</p>
          {response.support_sentence_en && (
            <p className="mt-1 text-sm italic text-ink/60">
              “{response.support_sentence_en}”
            </p>
          )}
          <div className="mt-3">
            <CopyButton text={response.support_sentence} label="Copy this" />
          </div>
        </div>
      )}

      {/* Facilities */}
      {response.facilities && (
        <div className="rounded-2xl border border-ink/10 bg-surface2/40 p-4">
          <p className="mb-2 text-sm font-semibold text-ink">
            📍 Places to get checked near {response.facilities.city}
          </p>
          <div className="space-y-2">
            {response.facilities.local.map((f) => (
              <FacilityRow key={f.id} f={f} />
            ))}
            {response.facilities.national.map((f) => (
              <FacilityRow key={f.id} f={f} />
            ))}
          </div>
          <p className="mt-2 text-xs text-ink/50">{response.facilities.note}</p>
        </div>
      )}

      {/* Suggested next steps */}
      {response.suggested_actions?.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {response.suggested_actions.map((a, i) => (
            <button
              key={i}
              onClick={() => onAction(a)}
              className="chip transition hover:border-ink/40 hover:bg-surface"
              type="button"
            >
              {a}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
