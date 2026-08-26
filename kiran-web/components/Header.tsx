"use client";

import { useState } from "react";
import { PrivacyBadge } from "./ui";
import ThemeToggle from "./ThemeToggle";

interface HeaderProps {
  onOpenSources: () => void;
  onSeedDemo: () => void;
  onReset: () => void;
  autoSpeak: boolean;
  setAutoSpeak: (v: boolean) => void;
}

export default function Header({
  onOpenSources,
  onSeedDemo,
  onReset,
  autoSpeak,
  setAutoSpeak,
}: HeaderProps) {
  const [demoOpen, setDemoOpen] = useState(false);

  return (
    <header className="sticky top-0 z-20 border-b border-ink/10 bg-canvas/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-3xl flex-wrap items-center gap-3 px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-plum to-rose text-xl text-white shadow-soft">
            ☀️
          </div>
          <div className="leading-tight">
            <div className="flex items-baseline gap-2">
              <span className="text-lg font-bold text-ink">Kiran</span>
              <span className="urdu text-base text-ink/70">کرن</span>
            </div>
            <p className="text-xs text-ink/50">Your private breast-health companion</p>
          </div>
        </div>

        <div className="ml-auto flex items-center gap-2">
          <ThemeToggle />
          <button
            onClick={() => setAutoSpeak(!autoSpeak)}
            className="btn-ghost px-3 py-1.5 text-xs"
            title="Kiran speaks her replies in Urdu"
            type="button"
          >
            {autoSpeak ? "🔊 Voice on" : "🔇 Voice off"}
          </button>
          <button onClick={onOpenSources} className="btn-ghost px-3 py-1.5 text-xs" type="button">
            📚 Sources
          </button>
          <div className="relative">
            <button
              onClick={() => setDemoOpen((v) => !v)}
              className="btn-ghost px-3 py-1.5 text-xs"
              type="button"
            >
              ⋯ Demo
            </button>
            {demoOpen && (
              <div
                className="absolute right-0 mt-2 w-48 overflow-hidden rounded-xl border border-ink/15 bg-surface shadow-card"
                onMouseLeave={() => setDemoOpen(false)}
              >
                <button
                  onClick={() => {
                    onSeedDemo();
                    setDemoOpen(false);
                  }}
                  className="block w-full px-4 py-2.5 text-left text-sm text-ink hover:bg-surface2"
                  type="button"
                >
                  🌷 Seed “Ayesha” persona
                </button>
                <button
                  onClick={() => {
                    onReset();
                    setDemoOpen(false);
                  }}
                  className="block w-full px-4 py-2.5 text-left text-sm text-ink hover:bg-surface2"
                  type="button"
                >
                  ♻️ Start over (clear memory)
                </button>
              </div>
            )}
          </div>
        </div>

        <div className="w-full">
          <PrivacyBadge />
        </div>
      </div>
    </header>
  );
}
