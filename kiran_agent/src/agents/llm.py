"""Thin wrapper around the OpenAI SDK for Kiran.

Centralises: a single client, structured-JSON completions (so we never
parse markdown), a tool-calling loop, and the voice helpers (Whisper STT +
TTS). Every agent goes through here.
"""
from __future__ import annotations

import json
from typing import Callable, Dict, List, Optional

from openai import OpenAI

from src.config import settings

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


def _supports_temperature(model: str) -> bool:
    """GPT-5.x and the o-series reasoning models only accept the default
    temperature (1). For those we must omit the parameter entirely."""
    m = model.lower()
    return not (m.startswith("gpt-5") or m.startswith("o1") or m.startswith("o3") or m.startswith("o4"))


def complete_json(
    system: str,
    messages: List[Dict],
    schema_name: str,
    schema: Dict,
    temperature: float = 0.4,
    model: Optional[str] = None,
) -> Dict:
    """Completion forced to a strict JSON schema. Returns the parsed dict."""
    client = get_client()
    mdl = model or settings.CHAT_MODEL
    full = [{"role": "system", "content": system}] + messages
    kwargs = {
        "model": mdl,
        "messages": full,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": schema_name, "schema": schema, "strict": True},
        },
    }
    if _supports_temperature(mdl):
        kwargs["temperature"] = temperature
    resp = client.chat.completions.create(**kwargs)
    return json.loads(resp.choices[0].message.content)


def complete_with_tools(
    system: str,
    messages: List[Dict],
    tools: List[Dict],
    execute: Callable[[str, Dict], str],
    on_event: Optional[Callable[[Dict], None]] = None,
    temperature: float = 0.3,
    model: Optional[str] = None,
    max_iters: int = 6,
):
    """Run a tool-calling loop. Returns (final_text, tool_events)."""
    client = get_client()
    mdl = model or settings.CHAT_MODEL
    full = [{"role": "system", "content": system}] + list(messages)
    tool_events: List[Dict] = []

    for _ in range(max_iters):
        kwargs = {"model": mdl, "messages": full, "tools": tools, "tool_choice": "auto"}
        if _supports_temperature(mdl):
            kwargs["temperature"] = temperature
        resp = client.chat.completions.create(**kwargs)
        msg = resp.choices[0].message

        if msg.tool_calls:
            full.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ],
            })
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                if on_event:
                    on_event({"type": "tool_call", "name": tc.function.name, "args": args})
                result = execute(tc.function.name, args)
                tool_events.append({"name": tc.function.name, "args": args})
                full.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            continue

        return msg.content or "", tool_events

    return "", tool_events


# ------------------------------- Voice ------------------------------------

def transcribe(audio_path: str, language: str = "ur") -> str:
    """Whisper speech-to-text (Urdu by default)."""
    client = get_client()
    with open(audio_path, "rb") as fh:
        result = client.audio.transcriptions.create(
            model=settings.STT_MODEL, file=fh, language=language
        )
    return result.text


def speak(text: str, voice: Optional[str] = None) -> bytes:
    """Text-to-speech. Returns MP3 bytes."""
    client = get_client()
    resp = client.audio.speech.create(
        model=settings.TTS_MODEL,
        voice=voice or settings.TTS_VOICE,
        input=text,
    )
    return resp.content
