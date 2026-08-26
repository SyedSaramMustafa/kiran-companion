export type Role = "user" | "assistant";

export interface Source {
  id: string;
  org: string;
  title: string;
  url: string;
  year: string;
  short: string;
}

export interface Triage {
  level: "URGENT" | "SOON" | "MONITOR" | "NONE";
  headline: string;
  timeframe: string;
  reasons: string[];
  sources: Source[];
  summary?: string;
}

export interface Facility {
  id: string;
  name: string;
  type?: string;
  services?: string[];
  cost?: string;
  website?: string;
  contact?: string | null;
}

export interface Facilities {
  city: string;
  local: Facility[];
  national: Facility[];
  note: string;
}

export interface AgentResponse {
  agent: string;
  message: string;
  message_en: string;
  sources: Source[];
  triage: Triage | null;
  facilities: Facilities | null;
  support_sentence: string | null;
  support_sentence_en: string | null;
  route_to: string | null;
  suggested_actions: string[];
  tool_calls: { name: string; args: Record<string, unknown> }[];
  intent?: string;
}

export interface StreamStep {
  type: string;
  intent?: string;
  reason?: string;
  name?: string; // tool name
  args?: Record<string, unknown>;
}

// A turn shown in the transcript.
export interface Turn {
  role: Role;
  text: string; // for user turns
  response?: AgentResponse; // for assistant turns
}
