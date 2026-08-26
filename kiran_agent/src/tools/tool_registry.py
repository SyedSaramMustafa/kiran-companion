"""OpenAI function-calling registry for Kiran's tools.

Keeping the tool schemas and the dispatcher in one place means the agents
only need to know tool *names*, and the API layer can stream a clean
"calling tool X" event whenever execute_tool runs.
"""
from __future__ import annotations

import json
from typing import Dict, List

from .facility_finder import find_facilities, format_facilities

TOOL_DEFINITIONS: List[Dict] = [
    {
        "type": "function",
        "function": {
            "name": "find_facilities",
            "description": (
                "Find places where a woman can get a breast clinical exam or "
                "screening near her city in Pakistan. Returns city-specific "
                "public cancer hospitals plus nationwide free/low-cost options. "
                "Call this when she is ready to get something checked or asks "
                "where to go."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The woman's city in Pakistan, e.g. 'Lahore', 'Karachi', 'Peshawar'.",
                    }
                },
                "required": ["city"],
            },
        },
    }
]


def execute_tool(name: str, args: Dict) -> str:
    """Dispatch a tool call by name and return a string result for the model."""
    print(f"[tool] executing: {name} args={args}")
    if name == "find_facilities":
        result = find_facilities(city=args.get("city"))
        return format_facilities(result)
    return f"Error: unknown tool '{name}'."


def execute_tool_structured(name: str, args: Dict) -> Dict:
    """Same dispatch but returns structured data for the UI (source chips, cards)."""
    if name == "find_facilities":
        return find_facilities(city=args.get("city"))
    return {"error": f"unknown tool '{name}'"}
