"use client";

import { useState } from "react";
import { downloadMonthlyReminder } from "@/lib/ics";

export default function ReminderButton() {
  const [done, setDone] = useState(false);

  return (
    <div className="flex flex-wrap items-center gap-2">
      <button
        onClick={() => {
          downloadMonthlyReminder();
          setDone(true);
        }}
        className="btn-ghost px-3 py-1.5 text-xs"
        type="button"
      >
        🗓️ {done ? "Reminder saved" : "Remind me next month"}
      </button>
      <span className="text-xs text-ink/50">
        {done ? "Added to your calendar — Kiran will nudge you." : "Kiran will remind you to check again."}
      </span>
    </div>
  );
}
