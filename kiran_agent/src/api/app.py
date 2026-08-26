"""FastAPI app for Kiran.

Exposes the orchestrator over HTTP for the Next.js frontend:
  - POST /chat          → full JSON response (reliable fallback)
  - POST /chat/stream   → SSE stream of the agent working live (the demo star)
  - POST /transcribe    → Whisper STT (Urdu voice in)
  - POST /speak         → TTS (gentle Urdu voice out)
  - POST /reset         → clear a user's memory ("Start Over")
  - POST /demo/seed     → set up the Ayesha persona for the live demo
  - GET  /sources       → all citations (for the evidence page)
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import queue
import tempfile
import threading
from typing import List, Optional

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from src import memory as mem
from src.agents import handle, speak, transcribe
from src.config import settings
from src.knowledge import SOURCES

app = FastAPI(title="Kiran API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # hackathon: open; tighten to the deployed origin for prod
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------ Schemas -----------------------------------

class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    user_id: str
    messages: List[ChatMessage]
    intent: Optional[str] = None
    city: Optional[str] = None
    speak: bool = False


class ResetRequest(BaseModel):
    user_id: str


class SeedRequest(BaseModel):
    user_id: str
    name: str = "Ayesha"
    city: str = "Peshawar"
    days_ago: int = 31


class SpeakRequest(BaseModel):
    text: str
    voice: Optional[str] = None


# ------------------------------ Routes ------------------------------------

@app.get("/")
def root():
    return {"app": settings.APP_NAME, "tagline": settings.APP_TAGLINE, "ok": True}


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/sources")
def sources():
    """All citations — powers the 'every claim is sourced' evidence page."""
    return {"sources": [s.as_dict() for s in SOURCES.values()]}


@app.post("/chat")
def chat(req: ChatRequest):
    """Non-streaming: returns the full response plus the steps taken."""
    steps: List[dict] = []
    messages = [m.model_dump() for m in req.messages]
    resp = handle(
        req.user_id, messages,
        intent=req.intent, city=req.city,
        on_event=steps.append,
    )
    resp["steps"] = steps
    if req.speak and resp.get("message"):
        try:
            resp["audio_b64"] = base64.b64encode(speak(resp["message"])).decode()
        except Exception as exc:  # noqa: BLE001 — surface TTS issues without failing the turn
            resp["audio_error"] = str(exc)
    return resp


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """Streams each step (routing → agent → tool call → answer → audio) as SSE."""
    q: "queue.Queue" = queue.Queue()
    messages = [m.model_dump() for m in req.messages]

    def worker():
        try:
            resp = handle(
                req.user_id, messages,
                intent=req.intent, city=req.city,
                on_event=q.put,
            )
            if req.speak and resp.get("message"):
                try:
                    audio = speak(resp["message"])
                    q.put({"type": "audio", "b64": base64.b64encode(audio).decode()})
                except Exception as exc:  # noqa: BLE001
                    q.put({"type": "audio_error", "error": str(exc)})
            q.put({"type": "result", "response": resp})
        except Exception as exc:  # noqa: BLE001
            q.put({"type": "error", "error": str(exc)})
        finally:
            q.put(None)  # sentinel

    threading.Thread(target=worker, daemon=True).start()

    async def event_gen():
        while True:
            ev = await asyncio.to_thread(q.get)
            if ev is None:
                break
            yield {"event": ev.get("type", "message"), "data": json.dumps(ev)}

    return EventSourceResponse(event_gen())


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...), language: str = "ur"):
    """Whisper speech-to-text. Accepts an audio file, returns the text."""
    suffix = os.path.splitext(file.filename or "audio.webm")[1] or ".webm"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        tmp.write(await file.read())
        tmp.close()
        text = transcribe(tmp.name, language=language)
        return {"text": text}
    finally:
        os.unlink(tmp.name)


@app.post("/speak")
def speak_text(req: SpeakRequest):
    """Text-to-speech. Returns MP3 audio."""
    audio = speak(req.text, voice=req.voice)
    return Response(content=audio, media_type="audio/mpeg")


@app.post("/reset")
def reset(req: ResetRequest):
    mem.clear(req.user_id)
    return {"ok": True}


@app.post("/demo/seed")
def demo_seed(req: SeedRequest):
    """Set up the demo persona with a check-in backdated ~1 month, so the
    Monthly Companion can be shown without waiting a real month."""
    mem.clear(req.user_id)
    mem.update_profile(req.user_id, name=req.name, city=req.city)
    mem.add_checkin(req.user_id, did_check=True, noticed_changes=False, notes="all felt normal")
    mem.backdate_last_checkin(req.user_id, req.days_ago)
    return {"ok": True, "summary": mem.summary_for_prompt(req.user_id)}
