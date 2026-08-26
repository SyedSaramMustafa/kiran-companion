"""Citation registry for Kiran.

Every medical statement in the knowledge base references one or more of
these sources by id. Nothing Kiran says about health is allowed to exist
without a source here. This is our substitute for a human medical reviewer:
the authorities below are the reviewers.
"""
from __future__ import annotations

from typing import Dict


class Source:
    def __init__(self, id: str, org: str, title: str, url: str, year: str):
        self.id = id
        self.org = org
        self.title = title
        self.url = url
        self.year = year

    def short(self) -> str:
        """Short label for UI source chips, e.g. 'WHO (2024)'."""
        return f"{self.org} ({self.year})"

    def citation(self) -> str:
        return f"{self.org}. {self.title}. {self.year}. {self.url}"

    def as_dict(self) -> Dict[str, str]:
        return {
            "id": self.id,
            "org": self.org,
            "title": self.title,
            "url": self.url,
            "year": self.year,
            "short": self.short(),
        }


SOURCES: Dict[str, Source] = {
    "WHO_BC": Source(
        id="WHO_BC",
        org="World Health Organization",
        title="Breast cancer (fact sheet)",
        url="https://www.who.int/news-room/fact-sheets/detail/breast-cancer",
        year="2024",
    ),
    "ACS_SYMPTOMS": Source(
        id="ACS_SYMPTOMS",
        org="American Cancer Society",
        title="Breast Cancer Signs and Symptoms",
        url="https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/breast-cancer-signs-and-symptoms.html",
        year="2024",
    ),
    "ACS_SCREENING": Source(
        id="ACS_SCREENING",
        org="American Cancer Society",
        title="ACS Recommendations for the Early Detection of Breast Cancer",
        url="https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/american-cancer-society-recommendations-for-the-early-detection-of-breast-cancer.html",
        year="2024",
    ),
    "BCO_BSE": Source(
        id="BCO_BSE",
        org="Breastcancer.org",
        title="Breast Self-Exam — step-by-step",
        url="https://www.breastcancer.org/screening-testing/breast-self-exam-bse",
        year="2024",
    ),
    "PLOS_META_2024": Source(
        id="PLOS_META_2024",
        org="PLOS One (systematic review & meta-analysis)",
        title="Awareness regarding breast cancer amongst women in Pakistan: A systematic review and meta-analysis",
        url="https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0298275",
        year="2024",
    ),
    "PESHAWAR_2021": Source(
        id="PESHAWAR_2021",
        org="Cureus / PMC (cross-sectional study, Peshawar)",
        title="Breast Cancer Awareness and Associated Factors Amongst Women in Peshawar, Pakistan",
        url="https://pmc.ncbi.nlm.nih.gov/articles/PMC8236781/",
        year="2021",
    ),
    "PJMS_ALARMING": Source(
        id="PJMS_ALARMING",
        org="PMC (review)",
        title="Breast Cancer in Pakistan: Alarming Situation of Breast Cancer in Near Future",
        url="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7283186/",
        year="2020",
    ),
    "ASLAM_2024": Source(
        id="ASLAM_2024",
        org="International Journal of Breast Cancer (Wiley)",
        title="Assessing Awareness, Attitude, and Practices of Breast Cancer Screening and Prevention in Pakistan: A Nation With the Highest Breast Cancer Incidence in Asia",
        url="https://onlinelibrary.wiley.com/doi/full/10.1155/2024/2128388",
        year="2024",
    ),
}


def get_source(source_id: str) -> Source:
    if source_id not in SOURCES:
        raise KeyError(f"Unknown source id: {source_id}")
    return SOURCES[source_id]


def cite(source_ids) -> str:
    """Render a human-readable citation string for one or more source ids."""
    return " | ".join(get_source(sid).citation() for sid in source_ids)
