"""Agent 2 — The Monthly Companion.

Conducts the guided monthly check-in ("آج اپنا معائنہ کریں" — do your check
today). Greets her by name, gently references what she shared last time,
asks whether she did her check and whether she noticed anything. If she
reports any change, it flags `route_to_risk` so the orchestrator hands off
to the Risk Assessor.

This agent is why Kiran is a companion over months, not a one-off chat.
"""
from __future__ import annotations

from typing import Dict, List

from src.knowledge import render_for_prompt, used_sources

from .base import bilingual_props, build_system, response
from .llm import complete_json

_TASK = """\
This is a monthly check-in. Warmly greet her by name if you know it, and
gently refer to her last check-in if there is history. Encourage her for
showing up. Ask, kindly, two things: (1) did she do her awareness check, and
(2) did she notice anything new or different. Keep it brief and caring. If
she mentions ANY new change, set noticed_changes and route_to_risk to true so
a careful follow-up can begin. Never dismiss anything she mentions.
"""

_KB_CATEGORIES = ("awareness", "scope")

_SCHEMA = {
    "type": "object",
    "properties": {
        **bilingual_props(),
        "did_check": {"type": "boolean", "description": "Did she report doing her check this time?"},
        "noticed_changes": {"type": "boolean", "description": "Did she report any new change?"},
        "route_to_risk": {"type": "boolean", "description": "True if a change needs careful follow-up."},
        "suggested_actions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "1-3 short next-step suggestions (UI chips, English).",
        },
    },
    "required": [
        "message", "message_en", "did_check", "noticed_changes",
        "route_to_risk", "suggested_actions",
    ],
    "additionalProperties": False,
}


def run(messages: List[Dict], memory: str = "") -> Dict:
    system = build_system(_TASK, knowledge=render_for_prompt(*_KB_CATEGORIES), memory=memory)
    out = complete_json(system, messages, "monthly_reply", _SCHEMA, temperature=0.5)
    return response(
        agent="monthly_companion",
        message=out["message"],
        message_en=out["message_en"],
        sources=used_sources(*_KB_CATEGORIES),
        suggested_actions=out.get("suggested_actions", []),
        route_to="risk_assessor" if out.get("route_to_risk") else None,
        # Surface the booleans so the orchestrator can log the check-in.
        data={"did_check": out.get("did_check"), "noticed_changes": out.get("noticed_changes")},
    )
