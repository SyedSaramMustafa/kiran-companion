# Kiran — کرن

**Pakistan's first private, in-home breast-health companion agent.**

Kiran ("ray of light") is a multi-agent assistant that teaches breast
self-examination in plain Urdu, checks in monthly, helps a woman decide
when a change needs medical attention, and finds the nearest place to get
it checked — entirely privately, with **no images of the body, ever**.

> Kiran is an educational companion, **not a diagnosis** and **not a
> replacement for a doctor**. Every medical statement it makes is grounded
> in a cited authoritative source (WHO, American Cancer Society, Shaukat
> Khanum Memorial Cancer Hospital, and peer-reviewed studies).

## Architecture

```
kiran_agent/            # FastAPI backend (this folder)
  src/
    config/             # settings + safety constants
    knowledge/          # sourced medical knowledge base (the "ground truth")
    memory/             # per-user monthly check-in log
    tools/              # facility finder + tool registry
    agents/             # orchestrator + 4 specialist agents
    api/                # FastAPI routes (streaming + voice)
kiran-web/              # Next.js premium frontend (separate folder)
```

The four agents:
1. **BSE Teacher** — teaches correct self-examination, gently, in Urdu.
2. **Monthly Companion** — guided monthly check-in; logs changes over time.
3. **Risk Assessor** — structured, conservative triage; never falsely reassures.
4. **Finder** — locates the nearest screening/diagnostic facility.

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure your key
cp .env.example .env
# then edit .env and paste your OPENAI_API_KEY

# 3. Run the backend
uvicorn src.api.app:app --reload --port 8000
```

The Next.js frontend lives in `../kiran-web` and is run separately
(`npm install && npm run dev`).

## Safety & sourcing

Kiran does **not** free-generate medical advice. All clinical content is
retrieved from `src/knowledge/`, where every statement is tagged with its
source. The triage agent is conservative by design: any genuine warning
sign routes the user toward a clinician, and Kiran never tells anyone that
a symptom is "nothing."
