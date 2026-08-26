import type { AgentResponse, Source, StreamStep } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export interface ChatMessage {
  role: string;
  content: string;
}

export interface ChatPayload {
  user_id: string;
  messages: ChatMessage[];
  intent?: string | null;
  city?: string | null;
  speak?: boolean;
}

interface StreamHandlers {
  onStep?: (step: StreamStep) => void;
  onAudio?: (b64: string) => void;
  onResult?: (resp: AgentResponse) => void;
  onError?: (err: string) => void;
}

/**
 * POST to /chat/stream and parse the Server-Sent-Events stream, calling the
 * appropriate handler as each step arrives. This is what powers the live
 * "watch the agent work" feed.
 */
export async function streamChat(
  payload: ChatPayload,
  handlers: StreamHandlers
): Promise<void> {
  const res = await fetch(`${API_BASE}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok || !res.body) {
    handlers.onError?.(`Server error (${res.status})`);
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const dispatch = (eventType: string, data: string) => {
    let parsed: Record<string, unknown> = {};
    try {
      parsed = JSON.parse(data);
    } catch {
      return;
    }
    if (eventType === "result") {
      handlers.onResult?.(parsed.response as AgentResponse);
    } else if (eventType === "audio") {
      handlers.onAudio?.(parsed.b64 as string);
    } else if (eventType === "error") {
      handlers.onError?.((parsed.error as string) || "Unknown error");
    } else {
      handlers.onStep?.({ type: eventType, ...(parsed as object) } as StreamStep);
    }
  };

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    // SSE frames are separated by a blank line. Handle BOTH \r\n\r\n (what
    // sse-starlette emits) and \n\n, so the stream parses either way.
    const frames = buffer.split(/\r\n\r\n|\n\n/);
    buffer = frames.pop() || "";
    for (const frame of frames) {
      let eventType = "message";
      let data = "";
      for (const line of frame.split(/\r\n|\n/)) {
        if (line.startsWith("event:")) eventType = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (data) dispatch(eventType, data);
    }
  }
}

export async function transcribeAudio(blob: Blob): Promise<string> {
  const form = new FormData();
  form.append("file", blob, "voice.webm");
  const res = await fetch(`${API_BASE}/transcribe`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(`Transcribe failed (${res.status})`);
  const data = await res.json();
  return data.text as string;
}

export async function speakText(text: string): Promise<string> {
  const res = await fetch(`${API_BASE}/speak`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error(`Speak failed (${res.status})`);
  const buf = await res.arrayBuffer();
  const bytes = new Uint8Array(buf);
  let binary = "";
  for (let i = 0; i < bytes.length; i++) binary += String.fromCharCode(bytes[i]);
  return btoa(binary);
}

export async function getSources(): Promise<Source[]> {
  const res = await fetch(`${API_BASE}/sources`);
  const data = await res.json();
  return data.sources as Source[];
}

export async function seedDemo(
  user_id: string,
  name = "Ayesha",
  city = "Peshawar",
  days_ago = 31
): Promise<void> {
  await fetch(`${API_BASE}/demo/seed`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, name, city, days_ago }),
  });
}

export async function resetUser(user_id: string): Promise<void> {
  await fetch(`${API_BASE}/reset`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id }),
  });
}
