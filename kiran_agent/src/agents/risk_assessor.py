"""Agent 3 — The Risk Assessor + Action Advisor.

The most safety-critical agent. It runs in two phases:

  Phase 1 (ASSESS): the model fills in a structured boolean assessment from
  what she has described — purely reporting, no judgement about urgency.

  Phase 2 (DELIVER): urgency is computed DETERMINISTICALLY by
  knowledge.triage.evaluate() (never by the model), and the model then
  delivers that verdict gently and writes the single sentence she can say to
  someone she trusts (a husband, parent, sibling, or close family member) to
  get support to see a doctor, when action is needed.

This separation is deliberate: the language model is good at understanding
what she said, but the urgency decision must be rule-based and conservative.
"""
from __future__ import annotations

from typing import Dict, List

from src.knowledge import assessment_keys, evaluate, render_for_prompt, used_sources

from .base import bilingual_props, build_system, response
from .llm import complete_json

# ----------------------------- Phase 1: assess ----------------------------

_ASSESS_TASK = """\
A woman is describing a change she has noticed in her breast. Read everything
she has said and fill in the assessment honestly and carefully. Set a field
to true ONLY if she clearly described it; if unsure, leave it false — except
that if she describes a new lump, always set new_lump true. Do not reassure
or alarm her here; this step is only careful listening. Also write a brief,
neutral one-line summary of what she reported (in English) in `summary`.
"""


def _assess_schema() -> Dict:
    props = {k: {"type": "boolean"} for k in assessment_keys()}
    props["summary"] = {"type": "string", "description": "One-line neutral summary of what she reported (English)."}
    return {
        "type": "object",
        "properties": props,
        "required": list(props.keys()),
        "additionalProperties": False,
    }


# ----------------------------- Phase 2: deliver ---------------------------

_DELIVER_SCHEMA = {
    "type": "object",
    "properties": {
        **bilingual_props(),
        "support_sentence": {
            "type": "string",
            "description": (
                "If action is needed (URGENT/SOON), one short, honest Urdu sentence "
                "she can say to someone she trusts (a husband, parent, sibling, or "
                "close family member) to get support to see a doctor — calm and "
                "factual, never manipulative. Empty string if not needed."
            ),
        },
        "support_sentence_en": {"type": "string", "description": "English translation of the support sentence (empty if none)."},
        "suggested_actions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "1-3 short next-step suggestions (UI chips, English).",
        },
    },
    "required": ["message", "message_en", "support_sentence", "support_sentence_en", "suggested_actions"],
    "additionalProperties": False,
}


def _deliver_task(triage: Dict) -> str:
    reasons = "; ".join(triage["reasons"]) if triage["reasons"] else "no specific warning sign"
    return f"""\
You have carefully listened to what she described. A rule-based safety check
has decided the urgency — you MUST honour it exactly, neither upgrading to
panic nor downplaying it:

  URGENCY: {triage['level']}
  WHAT TO TELL HER: {triage['headline']}
  TIMEFRAME: {triage['timeframe']}
  REASONS: {reasons}
  TONE TO USE: {triage['tone']}

Gently tell her what you noticed and what to do next, in this tone. Reassure
her that most changes turn out to be benign, but be clear and never tell her
it is "nothing".

If the urgency is URGENT or SOON, also write ONE short, honest Urdu sentence
she can say to someone she trusts — a husband, parent, sibling, or close
family member — so they support her in seeing a doctor. Keep it calm, factual,
and never frightening or manipulative, and do NOT assume she is married (for
example, conveying: "I found a change that a doctor should check; catching
these things early matters"). If urgency is MONITOR or NONE, leave the support
sentence empty.
"""


_KB_CATEGORIES = ("symptoms", "scope")


def run(messages: List[Dict], memory: str = "") -> Dict:
    # Phase 1 — structured assessment from her words.
    assess_system = build_system(
        _ASSESS_TASK, knowledge=render_for_prompt("symptoms"), memory=memory
    )
    assessment = complete_json(
        assess_system, messages, "symptom_assessment", _assess_schema(), temperature=0.1
    )
    summary = assessment.pop("summary", "")

    # Phase 2 — deterministic urgency, then gentle delivery.
    triage = evaluate(assessment)

    deliver_system = build_system(
        _deliver_task(triage), knowledge=render_for_prompt(*_KB_CATEGORIES), memory=memory
    )
    out = complete_json(
        deliver_system, messages, "triage_delivery", _DELIVER_SCHEMA, temperature=0.4
    )

    # Sources = the triage's own sources plus the symptom/scope KB sources.
    sources = triage.get("sources", []) + used_sources(*_KB_CATEGORIES)
    seen, deduped = set(), []
    for s in sources:
        if s["id"] not in seen:
            seen.add(s["id"])
            deduped.append(s)

    needs_action = triage["level"] in ("URGENT", "SOON")
    return response(
        agent="risk_assessor",
        message=out["message"],
        message_en=out["message_en"],
        sources=deduped,
        triage={**triage, "summary": summary, "assessment": assessment},
        support_sentence=out.get("support_sentence") or None,
        support_sentence_en=out.get("support_sentence_en") or None,
        route_to="finder" if needs_action else None,
        suggested_actions=out.get("suggested_actions", []),
    )
