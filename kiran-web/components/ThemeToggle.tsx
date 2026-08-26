"use client";

import { useEffect, useState } from "react";

export default function ThemeToggle() {
  const [dark, setDark] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    setMounted(true);
  }, []);

  function toggle() {
    const el = document.documentElement;
    const next = !el.classList.contains("dark");
    el.classList.toggle("dark", next);
    try {
      localStorage.setItem("kiran_theme", next ? "dark" : "light");
    } catch {}
    setDark(next);
  }

  // Avoid hydration mismatch: render a neutral icon until mounted.
  return (
    <button
      onClick={toggle}
      className="btn-ghost px-3 py-1.5 text-xs"
      title="Toggle light / dark"
      type="button"
      aria-label="Toggle dark mode"
    >
      {!mounted ? "🌗" : dark ? "☀️ Light" : "🌙 Dark"}
    </button>
  );
}
