"""Curated, verified directory of breast-screening & cancer facilities in Pakistan.

For a live demo this is more reliable than open web search (which returns
noise). Two nationwide options (Shaukat Khanum early detection + Pink Ribbon
free screening) are always offered, plus city-specific public cancer
hospitals run by the Pakistan Atomic Energy Commission (PAEC), which are
free or subsidised.

NOTE: phone numbers and timings change — reconfirm contact details before
relying on them. Every record carries the official website for that.
Sources:
  - Shaukat Khanum: https://shaukatkhanum.org.pk/
  - Pink Ribbon Pakistan: https://pinkribbon.org.pk/national-screening/
  - PAEC cancer hospitals: https://paec.gov.pk/Medical/
"""
from __future__ import annotations

from typing import Dict, List

# Always-available, nationwide, breast-focused options.
NATIONAL: List[Dict] = [
    {
        "id": "skmch",
        "name": "Shaukat Khanum Memorial Cancer Hospital — Early Detection",
        "scope": "national",
        "type": "screening + cancer hospital",
        "cities": ["Lahore", "Peshawar", "Karachi", "50+ walk-in/diagnostic centres"],
        "services": [
            "Breast cancer screening & early detection",
            "Clinical breast examination",
            "Diagnostics (ultrasound, mammography, biopsy)",
        ],
        "cost": "Free for eligible patients (financial assistance programme)",
        "website": "https://shaukatkhanum.org.pk/",
        "contact": None,
    },
    {
        "id": "pink_ribbon",
        "name": "Pink Ribbon Pakistan — Free Breast Screening",
        "scope": "national",
        "type": "screening + helpline",
        "cities": ["Lahore (hospital)", "national screening camps in 12+ cities"],
        "services": [
            "Free clinical breast examination",
            "Free ultrasound / mammography at screening camps",
            "Guidance for further treatment",
        ],
        "cost": "Free",
        "website": "https://pinkribbon.org.pk/national-screening/",
        "contact": "Helpline / WhatsApp: 0333 8888 335 — Pink Ribbon Hospital, Gulberg III, Lahore: 042 3588 3570-72 (by appointment, Mon–Sat 9am–1pm)",
    },
]

# City-specific public (PAEC) and major centres. Keyed by lowercase city.
BY_CITY: Dict[str, List[Dict]] = {
    "lahore": [
        {"id": "inmol", "name": "INMOL Cancer Hospital (PAEC)", "type": "public cancer hospital",
         "services": ["Cancer diagnosis & treatment", "Nuclear medicine & radiotherapy"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "karachi": [
        {"id": "kiran", "name": "KIRAN — Karachi Institute of Radiotherapy & Nuclear Medicine (PAEC)",
         "type": "public cancer hospital",
         "services": ["Cancer diagnosis & treatment", "Radiotherapy & nuclear medicine"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
        {"id": "akuh", "name": "Aga Khan University Hospital — Breast Clinic",
         "type": "tertiary hospital", "services": ["Clinical breast exam", "Mammography", "Diagnosis"],
         "cost": "Paid (private)", "website": "https://hospitals.aku.edu/"},
    ],
    "islamabad": [
        {"id": "nori", "name": "NORI — Nuclear Medicine, Oncology & Radiotherapy Institute (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment", "Radiotherapy"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "rawalpindi": [
        {"id": "nori_rwp", "name": "NORI Cancer Hospital, Islamabad (serves Rawalpindi, PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "peshawar": [
        {"id": "irnum", "name": "IRNUM — Institute of Radiotherapy & Nuclear Medicine (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment", "Radiotherapy"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "quetta": [
        {"id": "cenar", "name": "CENAR — Centre for Nuclear Medicine & Radiotherapy (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "multan": [
        {"id": "minar", "name": "MINAR — Multan Institute of Nuclear Medicine & Radiotherapy (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "faisalabad": [
        {"id": "pinum", "name": "PINUM — Punjab Institute of Nuclear Medicine (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "bahawalpur": [
        {"id": "bino", "name": "BINO — Bahawalpur Institute of Nuclear Medicine & Oncology (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
    "nawabshah": [
        {"id": "norin", "name": "NORIN — Nuclear Medicine, Oncology & Radiotherapy Institute (PAEC)",
         "type": "public cancer hospital", "services": ["Cancer diagnosis & treatment"],
         "cost": "Free / subsidised", "website": "https://paec.gov.pk/Medical/"},
    ],
}
