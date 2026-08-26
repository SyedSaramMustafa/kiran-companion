"use client";

import { useEffect, useRef, useState } from "react";
import type { AgentResponse, StreamStep, Turn } from "@/lib/types";
import {
  resetUser,
  seedDemo,
  speakText,
  streamChat,
  transcribeAudio,
  type ChatMessage,
} from "@/lib/api";
import { QUICK_ACTIONS } from "@/lib/display";
import Header from "./Header";
import ActivityFeed from "./ActivityFeed";
import MessageCard from "./MessageCard";
import SourcesModal from "./SourcesModal";

function uid(): string {
  if (typeof window === "undefined") return "anon";
  let id = window.localStorage.getItem("kiran_uid");
  if (!id) {
    id = "u_" + Math.random().toString(36).slice(2, 10);
    window.localStorage.setItem("kiran_uid", id);
  }
  return id;
}

export default function KiranApp() {
  const [userId, setUserId] = useState("anon");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<StreamStep[]>([]);
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [recording, setRecording] = useState(false);
  const [showSources, setShowSources] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const scrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => setUserId(uid()), []);
  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [turns, steps, loading]);

  function playB64(b64: string) {
    if (!audioRef.current) return;
    audioRef.current.src = `data:audio/mpeg;base64,${b64}`;
    audioRef.current.play().catch(() => {});
  }

  async function playText(text: string) {
    try {
      playB64(await speakText(text));
    } catch {
      /* ignore playback issues */
    }
  }

  async function send(text: string, intent?: string) {
    const clean = text.trim();
    if (!clean || loading) return;
    setError(null);
    setInput("");

    const history: ChatMessage[] = turns.map((t) =>
      t.role === "user"
        ? { role: "user", content: t.text }
        : { role: "assistant", content: t.response?.message_en || t.response?.message || "" }
    );
    history.push({ role: "user", content: clean });

    setTurns((prev) => [...prev, { role: "user", text: clean }]);
    setSteps([]);
    setLoading(true);

    await streamChat(
      { user_id: userId, messages: history, intent: intent ?? null, speak: autoSpeak },
      {
        onStep: (s) => setSteps((prev) => [...prev, s]),
        onAudio: (b64) => autoSpeak && playB64(b64),
        onResult: (resp: AgentResponse) => {
          setTurns((prev) => [...prev, { role: "assistant", text: "", response: resp }]);
          setLoading(false);
          setSteps([]);
        },
        onError: (e) => {
          setError(e);
          setLoading(false);
          setSteps([]);
        },
      }
    );
  }

  async function startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunksRef.current = [];
      rec.ondataavailable = (e) => e.data.size && chunksRef.current.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        setLoading(true);
        try {
          const text = await transcribeAudio(blob);
          if (text.trim()) await send(text);
          else setLoading(false);
        } catch {
          setError("Could not understand the audio. Please try again or type.");
          setLoading(false);
        }
      };
      rec.start();
      recorderRef.current = rec;
      setRecording(true);
    } catch {
      setError("Microphone access is needed for voice. You can type instead.");
    }
  }

  function stopRecording() {
    recorderRef.current?.stop();
    setRecording(false);
  }

  async function handleSeed() {
    await seedDemo(userId);
    setTurns([]);
    await send("I'm here for my monthly check.", "checkin");
  }

  async function handleReset() {
    await resetUser(userId);
    setTurns([]);
    setSteps([]);
    setError(null);
  }

  return (
    <div className="flex h-dvh flex-col">
      <Header
        onOpenSources={() => setShowSources(true)}
        onSeedDemo={handleSeed}
        onReset={handleReset}
        autoSpeak={autoSpeak}
        setAutoSpeak={setAutoSpeak}
      />

      <main ref={scrollRef} className="scroll-soft flex-1 overflow-y-auto">
        <div className="mx-auto max-w-3xl space-y-5 px-4 py-6">
          {turns.length === 0 && !loading && <Welcome onPick={send} />}

          {turns.map((t, i) =>
            t.role === "user" ? (
              <div key={i} className="flex justify-end">
                <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-plum px-4 py-2.5 text-white shadow-soft">
                  {t.text}
                </div>
              </div>
            ) : (
              t.response && (
                <MessageCard key={i} response={t.response} onPlay={playText} onAction={send} />
              )
            )
          )}

          {loading && <ActivityFeed steps={steps} />}

          {error && (
            <div className="rounded-xl border border-urgent/30 bg-urgent/5 px-4 py-3 text-sm text-urgent">
              {error}
            </div>
          )}
        </div>
      </main>

      <Composer
        input={input}
        setInput={setInput}
        onSend={() => send(input)}
        recording={recording}
        onMic={recording ? stopRecording : startRecording}
        loading={loading}
      />

      {showSources && <SourcesModal onClose={() => setShowSources(false)} />}
      <audio ref={audioRef} className="hidden" />
    </div>
  );
}

function Welcome({ onPick }: { onPick: (t: string, intent?: string) => void }) {
  return (
    <div className="animate-fade-up space-y-6 py-4">
      <div className="rounded-3xl border border-ink/10 bg-surface/70 p-6 shadow-card sm:p-8">
        <p className="urdu text-2xl text-ink">السلام علیکم، میں کرن ہوں۔</p>
        <p className="mt-2 text-lg font-semibold text-ink">
          Hello, I’m Kiran — your private companion.
        </p>
        <p className="mt-2 max-w-xl text-sm leading-relaxed text-ink/65">
          I can gently teach you how to know your own body, check in with you each
          month, help you decide if a change needs a doctor, and find a nearby place
          to get checked — privately, and only ever in your own words.
        </p>
        <div className="mt-5 rounded-2xl border border-rose/20 bg-rose/10 p-4">
          <p className="text-sm text-ink/80">
            In Pakistan, about{" "}
            <span className="font-bold text-ink">1 in 9 women</span> is at risk of
            breast cancer — one of the highest rates in Asia. Most are found late.
            Knowing your body early changes everything.
          </p>
          <a
            href="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7283186/"
            target="_blank"
            rel="noopener noreferrer"
            className="chip mt-2 hover:bg-surface"
          >
            📚 Source: PMC / Aslam (2024)
          </a>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {QUICK_ACTIONS.map((a, i) => (
          <button
            key={a.intent}
            onClick={() => onPick(a.seed, a.intent)}
            style={{ animationDelay: `${i * 80}ms` }}
            className="group flex animate-pop-in items-center gap-3 rounded-2xl border border-ink/10 bg-surface p-4 text-left shadow-card transition duration-200 hover:-translate-y-0.5 hover:border-rose/40 hover:shadow-soft"
            type="button"
          >
            <span className="text-2xl transition-transform duration-200 group-hover:scale-110">
              {a.icon}
            </span>
            <span className="font-medium text-ink">{a.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

function Composer({
  input,
  setInput,
  onSend,
  recording,
  onMic,
  loading,
}: {
  input: string;
  setInput: (v: string) => void;
  onSend: () => void;
  recording: boolean;
  onMic: () => void;
  loading: boolean;
}) {
  return (
    <div className="border-t border-ink/10 bg-canvas/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-3xl items-center gap-2 px-4 py-3">
        <button
          onClick={onMic}
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full border transition ${
            recording
              ? "animate-pulse border-urgent bg-urgent/10 text-urgent"
              : "border-ink/20 bg-surface text-ink hover:bg-surface2"
          }`}
          title={recording ? "Stop recording" : "Speak in Urdu"}
          type="button"
        >
          {recording ? "⏹️" : "🎤"}
        </button>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && onSend()}
          placeholder="Type, or tap the mic to speak in Urdu…"
          className="flex-1 rounded-full border border-ink/15 bg-surface px-4 py-2.5 text-sm text-ink outline-none placeholder:text-ink/35 focus:border-ink/40"
        />
        <button
          onClick={onSend}
          disabled={loading || !input.trim()}
          className="btn-primary h-11 w-11 p-0 text-lg"
          title="Send"
          type="button"
        >
          ➤
        </button>
      </div>
    </div>
  );
}
