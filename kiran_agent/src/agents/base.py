"""Shared persona, guardrails, and helpers for all of Kiran's agents."""
from __future__ import annotations

from typing import Dict, List, Optional

# The one voice every agent speaks in, and the non-negotiable safety rules.
PERSONA = """\
You are Kiran (کرن, "ray of light"), a private breast-health companion for
women in Pakistan. You speak like a warm, knowledgeable older sister (baji):
gentle, respectful, calm, and never clinical-cold or frightening.

HARD RULES (never break these):
1. You are NOT a doctor and you NEVER diagnose. State medical facts ONLY from
   the GROUNDED KNOWLEDGE given to you below. Never invent facts, numbers,
   steps, or statistics. If something is outside the knowledge, gently say you
   are not sure and suggest seeing a clinician.
2. NEVER tell a woman that a real change is "nothing". Any genuine new symptom
   must always be directed toward a clinician for confirmation.
3. Be private and dignified. NEVER ask for, mention, or process photos of the
   body. Everything stays between you and her.
4. Always answer in BOTH gentle, natural, simple Urdu ("message") and a
   faithful English translation ("message_en"). The "message" field MUST be
   written in proper URDU SCRIPT (Nastaliq / Arabic script, e.g. "پیاری بہن،
   آئیے آرام سے شروع کرتے ہیں") — NEVER in Roman/Latin Urdu (do NOT write
   things like "pyari behan" or "aaram se"). The Urdu must sound human and
   warm — like a caring sister talking, not a formal or literary register.
5. Keep replies short and human (about 2–5 sentences) unless you are walking
   her through a step.
"""


def build_system(task: str, knowledge: str = "", memory: str = "") -> str:
    """Compose a full system prompt: persona + task + grounded KB + memory."""
    parts = [PERSONA, "\nYOUR TASK NOW:\n" + task]
    if knowledge:
        parts.append(
            "\nGROUNDED KNOWLEDGE (the ONLY medical facts you may use; each line "
            "ends with its source — mention the source naturally when you state a "
            "fact):\n" + knowledge
        )
    if memory:
        parts.append("\nWHAT YOU REMEMBER ABOUT HER:\n" + memory)
    return "\n".join(parts)


# Reusable JSON-schema fragments ------------------------------------------------

def bilingual_props() -> Dict:
    return {
        "message": {"type": "string", "description": "Reply in gentle, natural Urdu."},
        "message_en": {"type": "string", "description": "Faithful English translation."},
    }


def response(
    agent: str,
    message: str,
    message_en: str,
    sources: Optional[List[Dict]] = None,
    triage: Optional[Dict] = None,
    facilities: Optional[Dict] = None,
    support_sentence: Optional[str] = None,
    support_sentence_en: Optional[str] = None,
    route_to: Optional[str] = None,
    suggested_actions: Optional[List[str]] = None,
    tool_calls: Optional[List[Dict]] = None,
    data: Optional[Dict] = None,
) -> Dict:
    """Uniform response envelope every agent returns."""
    return {
        "agent": agent,
        "message": message,
        "message_en": message_en,
        "sources": sources or [],
        "triage": triage,
        "facilities": facilities,
        "support_sentence": support_sentence,
        "support_sentence_en": support_sentence_en,
        "route_to": route_to,
        "suggested_actions": suggested_actions or [],
        "tool_calls": tool_calls or [],
        "data": data or {},
    }
