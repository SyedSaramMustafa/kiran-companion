"""The Finder tool — locate the nearest place to get a breast check.

Given a city, it returns city-specific public cancer hospitals plus the two
nationwide breast-focused options (Shaukat Khanum early detection and Pink
Ribbon free screening), which are ALWAYS included so the user is never left
without a next step — directly answering the documented barrier of "I don't
know where to go."
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .facilities_data import BY_CITY, NATIONAL


def find_facilities(city: Optional[str] = None) -> Dict:
    """Return matching facilities for a city, plus nationwide fallbacks.

    Returns a dict with `city`, `local` (city-specific), and `national`
    (always-available) facility lists.
    """
    normalized = (city or "").strip().lower()
    local: List[Dict] = BY_CITY.get(normalized, [])

    print(f"[finder] looked up facilities for city='{city}' -> {len(local)} local match(es)")

    return {
        "city": city or "your area",
        "local": local,
        "national": NATIONAL,
        "note": (
            "Shaukat Khanum runs walk-in clinics and diagnostic centres in 50+ "
            "cities, so an early-detection option is available almost anywhere. "
            "Please reconfirm timings and contact details before visiting."
        ),
    }


def format_facilities(result: Dict) -> str:
    """Render the finder result as readable text for the agent / UI."""
    lines = [f"Places to get a breast check near {result['city']}:", ""]

    if result["local"]:
        lines.append("In your city:")
        for f in result["local"]:
            lines.append(f"  • {f['name']} — {f.get('cost', '')}".rstrip(" —"))
            lines.append(f"    Services: {', '.join(f.get('services', []))}")
            lines.append(f"    More: {f.get('website', '')}")
        lines.append("")

    lines.append("Available nationwide (recommended first stop):")
    for f in result["national"]:
        lines.append(f"  • {f['name']} — {f.get('cost', '')}".rstrip(" —"))
        lines.append(f"    Services: {', '.join(f.get('services', []))}")
        if f.get("contact"):
            lines.append(f"    Contact: {f['contact']}")
        lines.append(f"    More: {f.get('website', '')}")

    lines.append("")
    lines.append(result["note"])
    return "\n".join(lines)
