"""Per-user memory for Kiran — the monthly check-in log.

This is what turns Kiran from a one-off chatbot into a *companion over
time*. It remembers who she is, when she last checked, and what she has
noticed across months, so the Monthly Companion agent can pick up the
thread ("last month you mentioned tenderness on the left side — how is
that now?").

Storage is a simple JSON file (no database needed for the demo). Kept
deliberately independent of OpenAI/settings so it can be tested without a
key. NOTE: no body images are ever stored — only the woman's own words.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

_DATA_DIR = os.getenv("KIRAN_DATA_DIR", os.path.join(os.getcwd(), "kiran_data"))
_DATA_FILE = os.path.join(_DATA_DIR, "users.json")

# Default awareness-check cadence.
CHECKIN_PERIOD_DAYS = 30

# In-memory cache of all users, loaded lazily from disk.
_users: Optional[Dict[str, dict]] = None


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _load() -> Dict[str, dict]:
    global _users
    if _users is None:
        try:
            with open(_DATA_FILE, "r", encoding="utf-8") as fh:
                _users = json.load(fh)
        except (FileNotFoundError, json.JSONDecodeError):
            _users = {}
    return _users


def _persist() -> None:
    os.makedirs(_DATA_DIR, exist_ok=True)
    with open(_DATA_FILE, "w", encoding="utf-8") as fh:
        json.dump(_load(), fh, ensure_ascii=False, indent=2)


def get_or_create(user_id: str) -> dict:
    users = _load()
    if user_id not in users:
        users[user_id] = {
            "user_id": user_id,
            "profile": {"name": None, "city": None, "age": None, "notes": None},
            "checkins": [],
            "created_at": _iso(_now()),
        }
        _persist()
    return users[user_id]


def update_profile(user_id: str, **fields) -> dict:
    user = get_or_create(user_id)
    for key, value in fields.items():
        if key in user["profile"] and value is not None:
            user["profile"][key] = value
    _persist()
    return user


def add_checkin(
    user_id: str,
    did_check: bool,
    noticed_changes: bool,
    notes: str = "",
    triage_level: Optional[str] = None,
    when: Optional[datetime] = None,
) -> dict:
    """Record one monthly awareness check-in."""
    user = get_or_create(user_id)
    entry = {
        "date": _iso(when or _now()),
        "did_check": did_check,
        "noticed_changes": noticed_changes,
        "notes": notes,
        "triage_level": triage_level,
    }
    user["checkins"].append(entry)
    _persist()
    return entry


def history(user_id: str) -> List[dict]:
    return get_or_create(user_id)["checkins"]


def last_checkin(user_id: str) -> Optional[dict]:
    checks = history(user_id)
    return checks[-1] if checks else None


def days_since_last_checkin(user_id: str) -> Optional[int]:
    last = last_checkin(user_id)
    if not last:
        return None
    last_dt = datetime.fromisoformat(last["date"])
    return (_now() - last_dt).days


def is_due(user_id: str, period_days: int = CHECKIN_PERIOD_DAYS) -> bool:
    """True if a monthly check is due (never checked, or period elapsed)."""
    days = days_since_last_checkin(user_id)
    return days is None or days >= period_days


def summary_for_prompt(user_id: str, max_history: int = 4) -> str:
    """Compact profile + recent history to inject into an agent prompt."""
    user = get_or_create(user_id)
    p = user["profile"]
    lines = [
        f"Name: {p.get('name') or 'unknown'}",
        f"City: {p.get('city') or 'unknown'}",
    ]
    if p.get("age"):
        lines.append(f"Age: {p['age']}")
    if p.get("notes"):
        lines.append(f"Notes: {p['notes']}")

    days = days_since_last_checkin(user_id)
    lines.append(
        "Last check-in: never" if days is None
        else f"Last check-in: {days} day(s) ago"
    )

    recent = history(user_id)[-max_history:]
    if recent:
        lines.append("Recent check-ins:")
        for c in recent:
            date = c["date"][:10]
            flag = f", triage={c['triage_level']}" if c.get("triage_level") else ""
            changes = "noticed a change" if c["noticed_changes"] else "no change"
            lines.append(f"  - {date}: {changes}{flag}. {c.get('notes', '')}".rstrip())
    return "\n".join(lines)


def clear(user_id: str) -> None:
    """Forget this user entirely (the 'Start Over' action)."""
    users = _load()
    users.pop(user_id, None)
    _persist()


# --- Demo helper: simulate that time has passed -----------------------------
def backdate_last_checkin(user_id: str, days: int) -> None:
    """Move the most recent check-in `days` into the past.

    Used only to demo the Monthly Companion without waiting a real month.
    """
    last = last_checkin(user_id)
    if last:
        new_dt = _now() - timedelta(days=days)
        last["date"] = _iso(new_dt)
        _persist()
