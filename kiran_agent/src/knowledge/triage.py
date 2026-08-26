"""Conservative triage rules for Kiran's Risk Assessor (Agent 3).

Design principle: SAFETY OVER REASSURANCE.
- Kiran never tells a woman a real change is "nothing".
- Urgency is computed deterministically from a structured assessment, NOT
  left to the language model's judgement. The model's only job is to fill
  in the boolean assessment honestly from what she reports; this module
  decides the urgency tier.
- When uncertain, always escalate to the more cautious tier.

This mirrors authoritative guidance that ANY new breast change should be
evaluated by a clinician (American Cancer Society; WHO).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


# --------------------------- Urgency tiers --------------------------------

@dataclass
class Urgency:
    level: str
    headline: str
    timeframe: str
    tone: str


URGENT = Urgency(
    level="URGENT",
    headline="Please arrange to see a doctor as soon as you can.",
    timeframe="within the next few days",
    tone=(
        "Be calm and reassuring — most breast changes turn out to be benign — "
        "but be clear that this should be checked promptly and not put off."
    ),
)

SOON = Urgency(
    level="SOON",
    headline="Please have this checked by a doctor.",
    timeframe="within the next week or two — sooner if it changes or grows",
    tone="Calm and supportive; getting it checked is the safe, normal thing to do.",
)

MONITOR = Urgency(
    level="MONITOR",
    headline=(
        "This is often part of normal monthly changes — but let's keep an eye "
        "on it together."
    ),
    timeframe=(
        "if it has not settled after your next period, please have it checked"
    ),
    tone="Reassuring, but still pointing toward a clinician if it persists.",
)

# Used when nothing of concern is reported.
NO_FLAGS = Urgency(
    level="NONE",
    headline="Nothing you've described today is a warning sign — well done for checking.",
    timeframe="keep doing your monthly awareness check",
    tone="Warm and encouraging; reinforce the habit.",
)


# --------------------------- Red-flag map ---------------------------------
# Each assessment key maps to the urgency it triggers, a plain-language reason,
# and the source backing it. The model sets these booleans from what she says.

@dataclass
class Flag:
    key: str
    triggers: str          # urgency level this raises
    reason: str
    source_ids: List[str]


FLAGS: List[Flag] = [
    Flag("lump_hard_or_fixed", "URGENT",
         "A new lump that feels hard or does not move needs prompt evaluation.",
         ["ACS_SYMPTOMS"]),
    Flag("armpit_lump_or_swelling", "URGENT",
         "A lump or swelling in the armpit or near the collarbone needs prompt evaluation.",
         ["ACS_SYMPTOMS"]),
    Flag("skin_dimpling_or_orange_peel", "URGENT",
         "Skin dimpling or an orange-peel texture is a recognised warning sign.",
         ["ACS_SYMPTOMS"]),
    Flag("nipple_retraction_new", "URGENT",
         "A nipple newly turning inward is a recognised warning sign.",
         ["ACS_SYMPTOMS"]),
    Flag("discharge_bloody_or_single_breast", "URGENT",
         "Bloody discharge, or discharge from only one breast, needs prompt evaluation.",
         ["ACS_SYMPTOMS"]),
    Flag("breast_red_warm_swollen_spreading", "URGENT",
         "A breast that is rapidly red, warm, and swollen can signal inflammatory "
         "breast cancer and needs prompt medical attention.",
         ["ACS_SYMPTOMS"]),
    Flag("nipple_rash_nonhealing", "URGENT",
         "A persistent, non-healing rash or scaling on the nipple needs prompt evaluation.",
         ["ACS_SYMPTOMS"]),
    Flag("new_lump_persistent", "URGENT",
         "A new lump that has lasted beyond one menstrual cycle should be checked promptly.",
         ["ACS_SYMPTOMS", "BCO_BSE"]),

    Flag("new_lump", "SOON",
         "Any new lump or mass should be checked, even though most are benign.",
         ["ACS_SYMPTOMS"]),
    Flag("nipple_discharge", "SOON",
         "Nipple discharge other than breast milk should be checked.",
         ["ACS_SYMPTOMS"]),
    Flag("breast_swelling", "SOON",
         "Swelling of part or all of a breast should be checked.",
         ["ACS_SYMPTOMS"]),
    Flag("skin_red_or_flaking", "SOON",
         "Breast or nipple skin that is red, dry, flaking, or thickened should be checked.",
         ["ACS_SYMPTOMS"]),
    Flag("persistent_pain_one_spot", "SOON",
         "Persistent pain in one specific spot should be checked.",
         ["ACS_SYMPTOMS"]),
    Flag("change_persistent_beyond_cycle", "SOON",
         "Any change that lasts beyond one menstrual cycle should be checked.",
         ["BCO_BSE"]),

    Flag("cyclical_changes_only", "MONITOR",
         "Lumpiness or tenderness that comes and goes with the monthly cycle is "
         "commonly normal, but should still be watched.",
         ["BCO_BSE", "ACS_SYMPTOMS"]),
]

_FLAG_BY_KEY: Dict[str, Flag] = {f.key: f for f in FLAGS}

_RANK = {"URGENT": 3, "SOON": 2, "MONITOR": 1, "NONE": 0}
_URGENCY_BY_LEVEL = {"URGENT": URGENT, "SOON": SOON, "MONITOR": MONITOR, "NONE": NO_FLAGS}


def evaluate(assessment: Dict[str, bool]) -> Dict:
    """Map a structured boolean assessment to a triage decision.

    `assessment` keys are Flag.key values set True/False by the Risk Assessor
    agent. Returns the highest-urgency tier triggered, plus the matched
    reasons and their sources. Conservative: ignores unknown keys, and if any
    flag at all is set it never returns NONE.
    """
    from .sources import get_source

    matched: List[Flag] = [
        _FLAG_BY_KEY[k] for k, v in assessment.items()
        if v and k in _FLAG_BY_KEY
    ]

    if not matched:
        chosen = NO_FLAGS
        reasons = []
        sources = []
    else:
        top_level = max(matched, key=lambda f: _RANK[f.triggers]).triggers
        chosen = _URGENCY_BY_LEVEL[top_level]
        # Reasons from every flag at the top tier (most relevant to show).
        top_flags = [f for f in matched if f.triggers == top_level]
        reasons = [f.reason for f in top_flags]
        seen, sources = set(), []
        for f in top_flags:
            for sid in f.source_ids:
                if sid not in seen:
                    seen.add(sid)
                    sources.append(get_source(sid).as_dict())

    return {
        "level": chosen.level,
        "headline": chosen.headline,
        "timeframe": chosen.timeframe,
        "tone": chosen.tone,
        "reasons": reasons,
        "sources": sources,
    }


def assessment_keys() -> List[str]:
    """All boolean keys the Risk Assessor agent may set (for its output schema)."""
    return [f.key for f in FLAGS]
