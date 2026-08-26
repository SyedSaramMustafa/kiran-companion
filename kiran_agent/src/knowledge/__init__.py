"""Kiran's grounded medical knowledge: sources, facts, and triage rules.

Nothing Kiran says about health may come from outside this package.
"""
from .sources import SOURCES, Source, get_source, cite
from .knowledge_base import (
    KNOWLEDGE,
    Fact,
    by_category,
    get,
    render_for_prompt,
    used_sources,
)
from .triage import (
    FLAGS,
    URGENT,
    SOON,
    MONITOR,
    NO_FLAGS,
    evaluate,
    assessment_keys,
)

__all__ = [
    "SOURCES", "Source", "get_source", "cite",
    "KNOWLEDGE", "Fact", "by_category", "get", "render_for_prompt", "used_sources",
    "FLAGS", "URGENT", "SOON", "MONITOR", "NO_FLAGS", "evaluate", "assessment_keys",
]
