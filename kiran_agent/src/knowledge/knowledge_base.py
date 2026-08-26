"""Kiran's grounded medical knowledge base.

This is the ONLY place Kiran's agents may get medical facts. Every entry
is tagged with one or more source ids from sources.py. The agents' system
prompts instruct them to use *only* these statements and to surface the
source. If a fact is not here, Kiran is not allowed to assert it.

Framing note (important and evidence-based):
The American Cancer Society no longer recommends ritualised monthly breast
self-exams (BSE) as a screening test for average-risk women where
mammography is available. The current, defensible model is BREAST
AWARENESS — knowing your normal and reporting changes promptly — which WHO
endorses as valid early detection "even in the absence of mammographic
screening." That is the model Kiran teaches, adapted for Pakistan's
low-screening context.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .sources import SOURCES, get_source


@dataclass
class Fact:
    id: str
    category: str
    text: str
    source_ids: List[str] = field(default_factory=list)

    def sources_short(self) -> List[str]:
        return [get_source(sid).short() for sid in self.source_ids]

    def as_dict(self) -> Dict:
        return {
            "id": self.id,
            "category": self.category,
            "text": self.text,
            "sources": [get_source(sid).as_dict() for sid in self.source_ids],
        }


# Categories: statistics | awareness | symptoms | risk_factors | scope
KNOWLEDGE: List[Fact] = [
    # ----------------------------- Statistics ------------------------------
    Fact(
        "STAT_PK_INCIDENCE", "statistics",
        "Pakistan has one of the highest breast cancer incidence rates in Asia, "
        "and roughly 1 in 9 Pakistani women is at risk of developing breast "
        "cancer in her lifetime.",
        ["PJMS_ALARMING", "ASLAM_2024"],
    ),
    Fact(
        "STAT_PK_DEATHS", "statistics",
        "Breast cancer is the most common cancer among women in Pakistan, and "
        "the country has reported one of the highest breast-cancer death rates "
        "in the region — largely because most cases are found late.",
        ["PJMS_ALARMING", "ASLAM_2024"],
    ),
    Fact(
        "STAT_PK_PRACTICE", "statistics",
        "A systematic review and meta-analysis of 9,766 Pakistani women (18 "
        "studies) found only 28.7% practise breast self-examination and just "
        "15.3% have ever had a clinical breast exam.",
        ["PLOS_META_2024"],
    ),
    Fact(
        "STAT_PK_KNOWLEDGE", "statistics",
        "In the same meta-analysis, awareness was low: about 42.7% of women "
        "could name a risk factor and about 41.8% could name a symptom of "
        "breast cancer.",
        ["PLOS_META_2024"],
    ),
    Fact(
        "STAT_PESHAWAR", "statistics",
        "A study of 400 women in Peshawar found only 2.5% examined their "
        "breasts even once a month, 55.8% rarely or never did, and fewer than "
        "1 in 4 were aware of the warning signs of breast cancer.",
        ["PESHAWAR_2021"],
    ),
    Fact(
        "STAT_GLOBAL", "statistics",
        "Globally, breast cancer caused about 670,000 deaths in 2022 and around "
        "2.3 million women were diagnosed, making it the most common cancer in "
        "women in most countries.",
        ["WHO_BC"],
    ),
    Fact(
        "STAT_EARLY", "statistics",
        "When breast cancer is found early and treated promptly, outcomes are "
        "far better; WHO identifies awareness of signs and symptoms plus timely "
        "medical evaluation as effective early detection — valid even where "
        "mammographic screening is not yet available.",
        ["WHO_BC"],
    ),

    # ----------------------------- Awareness -------------------------------
    Fact(
        "AWARE_CONCEPT", "awareness",
        "Breast awareness means knowing how your breasts normally look and feel "
        "so you can notice any change early and report it promptly. It is a way "
        "of knowing your own body — not a medical test — and it does not replace "
        "a clinical breast exam or mammogram where those are available.",
        ["ACS_SCREENING", "WHO_BC"],
    ),
    Fact(
        "AWARE_LOOK", "awareness",
        "Looking: stand before a mirror, first with hands on your hips and then "
        "with both arms raised. Check that your breasts are their usual size, "
        "shape, and colour, evenly shaped, with no visible distortion or "
        "swelling. Gently check whether any fluid (watery, milky, yellow, or "
        "blood) comes from either nipple.",
        ["BCO_BSE"],
    ),
    Fact(
        "AWARE_FEEL", "awareness",
        "Feeling: lying down, and again in the shower, use the flat pads of your "
        "first few fingers (not the tips), held flat and together, and move in "
        "small circular motions. Cover the whole breast — from your collarbone "
        "down to the top of the abdomen, and from the armpit across to the "
        "centre of the chest — using light, then medium, then firm pressure.",
        ["BCO_BSE"],
    ),
    Fact(
        "AWARE_NORMAL", "awareness",
        "It is normal for healthy breasts to feel a little lumpy or tender, for "
        "the two breasts to differ, and for changes to come and go with your "
        "monthly cycle. The goal is simply to notice anything that is new or "
        "different for you.",
        ["BCO_BSE", "ACS_SYMPTOMS"],
    ),
    Fact(
        "AWARE_TIMING", "awareness",
        "A good time to check is a few days after your period ends, when breasts "
        "are least tender. If you no longer have periods, pick the same easy-to-"
        "remember day each month.",
        ["BCO_BSE"],
    ),

    # ----------------------------- Symptoms --------------------------------
    Fact(
        "SX_LUMP", "symptoms",
        "A new lump or mass in the breast or underarm — most lumps are not "
        "cancer, but a new one should always be checked.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_SWELLING", "symptoms",
        "Swelling of all or part of a breast, even if no distinct lump is felt.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_SKIN_DIMPLE", "symptoms",
        "Skin dimpling or puckering, sometimes looking like the skin of an "
        "orange.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_NIPPLE_RETRACT", "symptoms",
        "A nipple newly turning inward (retraction).",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_SKIN_RED", "symptoms",
        "Nipple or breast skin that is red, dry, flaking, or thickened.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_DISCHARGE", "symptoms",
        "Nipple discharge other than breast milk — especially if it is bloody or "
        "comes from only one breast.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_PAIN", "symptoms",
        "Breast or nipple pain.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_NODES", "symptoms",
        "Swollen lymph nodes under the arm or near the collarbone.",
        ["ACS_SYMPTOMS"],
    ),
    Fact(
        "SX_RULE", "symptoms",
        "Any new breast change should be checked by a health professional. Many "
        "changes are caused by benign conditions, but only a clinician can "
        "examine you and tell you what it is.",
        ["ACS_SYMPTOMS", "WHO_BC"],
    ),

    # --------------------------- Risk factors ------------------------------
    Fact(
        "RF_LIST", "risk_factors",
        "Factors that raise breast cancer risk include: increasing age (most "
        "cases are in women over 40), being female, a family history of breast "
        "cancer, inherited gene changes (BRCA1, BRCA2, PALB2), obesity, harmful "
        "use of alcohol, tobacco use, past radiation exposure, reproductive and "
        "menstrual history, and postmenopausal hormone therapy.",
        ["WHO_BC"],
    ),
    Fact(
        "RF_80PCT", "risk_factors",
        "About 80% of breast cancers occur in women whose only risk factors are "
        "being female and over 40 — which is why every woman should be breast-"
        "aware, not only those who feel they are 'at risk'.",
        ["WHO_BC"],
    ),

    # ------------------------------- Scope ---------------------------------
    Fact(
        "SCOPE_NOT_DIAGNOSIS", "scope",
        "Kiran is an educational companion. It cannot diagnose, cannot examine "
        "you, and never replaces a doctor. Only a qualified clinician can tell "
        "you what a change is.",
        ["ACS_SYMPTOMS", "WHO_BC"],
    ),
    Fact(
        "SCOPE_CONSERVATIVE", "scope",
        "Kiran never tells a woman that a real change is 'nothing'. Any genuine "
        "new symptom is always directed toward a clinician for confirmation.",
        ["ACS_SYMPTOMS"],
    ),
]


# ----------------------------- Retrieval ----------------------------------

_BY_ID: Dict[str, Fact] = {f.id: f for f in KNOWLEDGE}


def by_category(*categories: str) -> List[Fact]:
    cats = set(categories)
    return [f for f in KNOWLEDGE if f.category in cats]


def get(fact_id: str) -> Fact:
    return _BY_ID[fact_id]


def render_for_prompt(*categories: str) -> str:
    """Render facts as a citation-tagged block to inject into a system prompt.

    Each line ends with its source(s) so the model can attribute claims, e.g.:
      - A new lump or mass ... (Source: American Cancer Society (2024))
    """
    facts = by_category(*categories) if categories else KNOWLEDGE
    lines = []
    for f in facts:
        srcs = "; ".join(f.sources_short())
        lines.append(f"- [{f.id}] {f.text} (Source: {srcs})")
    return "\n".join(lines)


def used_sources(*categories: str):
    """Return the de-duplicated set of source dicts used by these categories."""
    facts = by_category(*categories) if categories else KNOWLEDGE
    seen, out = set(), []
    for f in facts:
        for sid in f.source_ids:
            if sid not in seen:
                seen.add(sid)
                out.append(SOURCES[sid].as_dict())
    return out
