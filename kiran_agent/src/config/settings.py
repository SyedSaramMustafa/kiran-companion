"""Central configuration for Kiran.

Loads environment variables from .env and fails loudly if anything
required is missing, so misconfiguration is caught at startup rather
than mid-conversation.
"""
import os

from dotenv import load_dotenv

load_dotenv()

# --- Secrets ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# --- Models ---
# gpt-5.1: current generation, fast, supports structured outputs + tools.
# Override via .env (e.g. CHAT_MODEL=gpt-5.5 for max quality, or gpt-4o for speed).
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-5.1")
STT_MODEL = os.getenv("STT_MODEL", "whisper-1")
TTS_MODEL = os.getenv("TTS_MODEL", "gpt-4o-mini-tts")
TTS_VOICE = os.getenv("TTS_VOICE", "shimmer")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

# --- App ---
APP_NAME = "Kiran"
APP_TAGLINE = "Your private breast-health companion"
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Lahore")

# --- Safety guardrails (used across agents) ---
# Kiran never diagnoses. These constants are referenced by the agents so the
# scope limits live in exactly one place.
SCOPE_DISCLAIMER = (
    "Kiran is an educational companion, not a doctor and not a diagnosis. "
    "It can help you learn, check, and decide when to seek care — but only a "
    "qualified clinician can examine you and tell you what something is."
)

_REQUIRED = {"OPENAI_API_KEY": OPENAI_API_KEY}


def _validate() -> None:
    missing = [name for name, value in _REQUIRED.items() if not value]
    if missing:
        raise EnvironmentError(
            "Missing required environment variable(s): "
            + ", ".join(missing)
            + ". Copy .env.example to .env and fill it in."
        )


_validate()
