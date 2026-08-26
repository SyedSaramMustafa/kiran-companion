"""Agent 4 — The Finder.

Locates the nearest place to get a breast check, so "I don't know where to
go" is never a reason to delay. It calls the real find_facilities tool
(a visible, agentic tool call) and then presents the options warmly and
bilingually, always including the nationwide free/low-cost options.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from src.tools import find_facilities, format_facilities

from .base import bilingual_props, build_system, response
from .llm import complete_json

_TASK = """\
She is ready to get checked, or has asked where to go. Using ONLY the
facility list provided below (do not invent hospitals, numbers, or
addresses), warmly present a couple of good options for her city plus the
nationwide free/low-cost options. Encourage her that going is a normal,
brave, sensible step. Keep it short and clear.
"""

_SCHEMA = {
    "type": "object",
    "properties": {
        **bilingual_props(),
        "suggested_actions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "1-3 short next-step suggestions (UI chips, English).",
        },
    },
    "required": ["message", "message_en", "suggested_actions"],
    "additionalProperties": False,
}


def run(messages: List[Dict], memory: str = "", city: Optional[str] = None) -> Dict:
    # The agentic tool call (visible to the UI via tool_calls).
    facilities = find_facilities(city=city)
    facilities_text = format_facilities(facilities)

    system = build_system(
        _TASK + "\n\nFACILITY LIST:\n" + facilities_text, knowledge="", memory=memory
    )
    out = complete_json(system, messages, "finder_reply", _SCHEMA, temperature=0.4)

    return response(
        agent="finder",
        message=out["message"],
        message_en=out["message_en"],
        facilities=facilities,
        suggested_actions=out.get("suggested_actions", []),
        tool_calls=[{"name": "find_facilities", "args": {"city": city or facilities["city"]}}],
    )
