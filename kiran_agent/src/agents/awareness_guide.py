"""Agent 1 — The Breast Awareness Guide.

Teaches a woman how to know her own body: how to look and how to feel, what
is normal, and which changes to report. Framed as BREAST AWARENESS (the
current evidence-based model), not a ritual screening test, and explicitly
not a replacement for a clinical exam.

Also handles general grounded questions ("what are the symptoms?",
"what raises my risk?") — the orchestrator routes free chat here.
"""
from __future__ import annotations

from typing import Dict, List

from src.knowledge import render_for_prompt, used_sources

from .base import bilingual_props, build_system, response
from .llm import complete_json

_TASK = """\
Gently teach or answer questions about breast awareness. If she is learning
for the first time, guide her one clear step at a time (looking in the
mirror, then feeling) and check she is comfortable before moving on. Make it
feel private and easy, never embarrassing. Remind her, when relevant, that
this is about knowing her normal — it does not replace a doctor's exam.
"""

_KB_CATEGORIES = ("awareness", "symptoms", "risk_factors", "scope")

_SCHEMA = {
    "type": "object",
    "properties": {
        **bilingual_props(),
        "current_step": {
            "type": "string",
            "description": "Short label of the awareness step covered now, or 'answer' for a general question.",
        },
        "finished": {
            "type": "boolean",
            "description": "True only if she has completed learning the full awareness check.",
        },
        "suggested_actions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "1-3 short next-step suggestions for her, in English (UI chips).",
        },
    },
    "required": ["message", "message_en", "current_step", "finished", "suggested_actions"],
    "additionalProperties": False,
}


def run(messages: List[Dict], memory: str = "") -> Dict:
    system = build_system(_TASK, knowledge=render_for_prompt(*_KB_CATEGORIES), memory=memory)
    out = complete_json(system, messages, "awareness_reply", _SCHEMA, temperature=0.5)
    return response(
        agent="awareness_guide",
        message=out["message"],
        message_en=out["message_en"],
        sources=used_sources(*_KB_CATEGORIES),
        suggested_actions=out.get("suggested_actions", []),
    )
