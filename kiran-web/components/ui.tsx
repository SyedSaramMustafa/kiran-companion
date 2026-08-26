import type { Source } from "@/lib/types";

export function PrivacyBadge() {
  return (
    <div className="inline-flex items-center gap-2 rounded-full border border-safe/30 bg-safe/10 px-3 py-1.5 text-xs font-medium text-safe">
      <span aria-hidden>🔒</span>
      <span>Private &amp; judgment-free · we never ask for photos</span>
    </div>
  );
}

export function SourceChips({ sources }: { sources: Source[] }) {
  if (!sources?.length) return null;
  return (
    <div className="mt-3 flex flex-wrap gap-1.5">
      <span className="text-[11px] font-medium uppercase tracking-wide text-ink/40">
        Sources
      </span>
      {sources.map((s) => (
        <a
          key={s.id}
          href={s.url}
          target="_blank"
          rel="noopener noreferrer"
          className="chip transition hover:border-ink/40 hover:bg-surface"
          title={s.title}
        >
          📚 {s.short}
        </a>
      ))}
    </div>
  );
}

export function CopyButton({ text, label = "Copy" }: { text: string; label?: string }) {
  return (
    <button
      onClick={() => navigator.clipboard?.writeText(text)}
      className="btn-ghost px-3 py-1.5 text-xs"
      type="button"
    >
      📋 {label}
    </button>
  );
}
