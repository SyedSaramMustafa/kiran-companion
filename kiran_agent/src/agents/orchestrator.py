"""The orchestrator — Kiran's router.

Decides which specialist agent should handle the current turn (either from an
explicit intent set by the UI, or by classifying the woman's message), runs
it, writes anything worth remembering to the monthly log, and returns one
uniform response. This is the "agent loop" that ties the four agents
together into a single companion.
"""
from __future__ import annotations

from typing import Callable, Dict, List, Optional

from src import memory as mem

from . import awareness_guide, finder, monthly_companion, risk_assessor
from .base import build_system
from .llm import complete_json

VALID_INTENTS = ("learn", "checkin", "concern", "find", "chat")

_ROUTER_TASK = """\
Read the woman's latest message and decide which kind of help she needs.
Choose exactly one intent:
- learn: she wants to learn how to check herself, or asks about symptoms,
  risk factors, or breast awareness in general.
- checkin: she is doing, or is ready for, her monthly self-check.
- concern: she has noticed a specific change or symptom and is worried.
- find: she wants to find a clinic, hospital, or where to get checked.
- chat: greetings or anything that does not fit the above.
Also extract her city if she mentions one (else empty string).
"""

_ROUTER_SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string", "enum": list(VALID_INTENTS)},
        "city": {"type": "string", "description": "Her city if mentioned, else empty string."},
        "reason": {"type": "string", "description": "Brief reason for the choice."},
    },
    "required": ["intent", "city", "reason"],
    "additionalProperties": False,
}


def _last_user_text(messages: List[Dict]) -> str:
    for m in reversed(messages):
        if m.get("role") == "user":
            return m.get("content", "")
    return ""


def classify(messages: List[Dict]) -> Dict:
    """Pick an intent (+ city) for the latest user message."""
    system = build_system(_ROUTER_TASK)
    # Route on the last user turn only, for a crisp decision.
    last = [{"role": "user", "content": _last_user_text(messages)}]
    return complete_json(system, last, "route", _ROUTER_SCHEMA, temperature=0.0)


def handle(
    user_id: str,
    messages: List[Dict],
    intent: Optional[str] = None,
    city: Optional[str] = None,
    on_event: Optional[Callable[[Dict], None]] = None,
) -> Dict:
    """Route the turn to a specialist agent and return its response."""
    mem.get_or_create(user_id)

    # Resolve intent + city.
    if intent not in VALID_INTENTS:
        route = classify(messages)
        intent = route["intent"]
        city = city or (route.get("city") or None)
        if on_event:
            on_event({"type": "routed", "intent": intent, "reason": route.get("reason", "")})

    if city:
        mem.update_profile(user_id, city=city)
    city = city or mem.get_or_create(user_id)["profile"].get("city")

    if on_event:
        on_event({"type": "agent_selected", "intent": intent})

    memory = mem.summary_for_prompt(user_id)

    # Dispatch.
    if intent == "checkin":
        resp = monthly_companion.run(messages, memory)
        data = resp.get("data") or {}
        mem.add_checkin(
            user_id,
            did_check=bool(data.get("did_check")),
            noticed_changes=bool(data.get("noticed_changes")),
            notes=_last_user_text(messages)[:200],
        )
    elif intent == "concern":
        resp = risk_assessor.run(messages, memory)
        triage = resp.get("triage") or {}
        mem.add_checkin(
            user_id,
            did_check=True,
            noticed_changes=True,
            notes=triage.get("summary", "")[:200],
            triage_level=triage.get("level"),
        )
    elif intent == "find":
        resp = finder.run(messages, memory, city=city)
    else:  # learn or chat
        resp = awareness_guide.run(messages, memory)

    resp["intent"] = intent
    return resp
