// Friendly, calm display metadata for agents, intents, and triage tiers.

export const AGENT_META: Record<
  string,
  { label: string; icon: string; blurb: string }
> = {
  awareness_guide: {
    label: "Awareness Guide",
    icon: "🌸",
    blurb: "Teaches you how to know your body",
  },
  monthly_companion: {
    label: "Monthly Companion",
    icon: "🗓️",
    blurb: "Checks in with you each month",
  },
  risk_assessor: {
    label: "Careful Check",
    icon: "🩺",
    blurb: "Helps you decide what to do next",
  },
  finder: {
    label: "Care Finder",
    icon: "📍",
    blurb: "Finds where you can get checked",
  },
};

export const INTENT_TO_AGENT: Record<string, string> = {
  learn: "awareness_guide",
  chat: "awareness_guide",
  checkin: "monthly_companion",
  concern: "risk_assessor",
  find: "finder",
};

export const TRIAGE_META: Record<
  string,
  { label: string; color: string; bg: string; border: string; icon: string }
> = {
  URGENT: {
    label: "Please see a doctor soon",
    color: "text-urgent",
    bg: "bg-urgent/8",
    border: "border-urgent/30",
    icon: "❤️‍🩹",
  },
  SOON: {
    label: "Worth getting checked",
    color: "text-soon",
    bg: "bg-soon/8",
    border: "border-soon/30",
    icon: "🌼",
  },
  MONITOR: {
    label: "Likely normal — let's keep watch",
    color: "text-monitor",
    bg: "bg-monitor/8",
    border: "border-monitor/30",
    icon: "👀",
  },
  NONE: {
    label: "No warning signs today",
    color: "text-safe",
    bg: "bg-safe/8",
    border: "border-safe/30",
    icon: "🌿",
  },
};

export const QUICK_ACTIONS: {
  intent: string;
  label: string;
  icon: string;
  seed: string;
}[] = [
  { intent: "learn", label: "Teach me to check", icon: "🌸", seed: "Please teach me how to check myself." },
  { intent: "checkin", label: "My monthly check", icon: "🗓️", seed: "I'm here for my monthly check." },
  { intent: "concern", label: "I noticed something", icon: "🩺", seed: "I noticed a change and I'm a little worried." },
  { intent: "find", label: "Find a clinic", icon: "📍", seed: "Where can I go to get checked?" },
];
