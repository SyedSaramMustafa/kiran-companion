"use client";

import { useEffect, useState } from "react";
import type { Source } from "@/lib/types";
import { getSources } from "@/lib/api";

export default function SourcesModal({ onClose }: { onClose: () => void }) {
  const [sources, setSources] = useState<Source[]>([]);

  useEffect(() => {
    getSources().then(setSources).catch(() => setSources([]));
  }, []);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-plum/30 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="max-h-[80vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-surface p-6 shadow-soft scroll-soft"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-1 flex items-center justify-between">
          <h2 className="text-lg font-bold text-ink">Every claim is sourced</h2>
          <button onClick={onClose} className="text-ink/50 hover:text-ink" type="button">
            ✕
          </button>
        </div>
        <p className="mb-4 text-sm text-ink/60">
          Kiran never invents medical facts. Everything it tells you comes from
          one of these authorities.
        </p>
        <ul className="space-y-3">
          {sources.map((s) => (
            <li key={s.id} className="rounded-xl border border-ink/10 bg-canvas/60 p-3">
              <p className="text-sm font-semibold text-ink">
                {s.org} <span className="font-normal text-ink/50">· {s.year}</span>
              </p>
              <p className="text-sm text-ink/70">{s.title}</p>
              <a
                href={s.url}
                target="_blank"
                rel="noopener noreferrer"
                className="mt-1 inline-block break-all text-xs text-rose hover:underline"
              >
                {s.url}
              </a>
            </li>
          ))}
          {sources.length === 0 && (
            <li className="text-sm text-ink/50">Loading sources…</li>
          )}
        </ul>
      </div>
    </div>
  );
}
