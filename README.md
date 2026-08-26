# Kiran — کرن

### Pakistan's first private, in-home breast-health companion agent

> **Kiran means "ray of light."** Women in Pakistan aren't dying because
> treatment doesn't exist — they're dying because cancer is found **too late**.
> Kiran is a private, multi-agent companion that helps a woman *know her body,
> check in monthly, decide when to seek care, and find where to go* — entirely
> in her own words, in Urdu, and **without ever asking for a photo of her body**.

---

## The problem (every number is sourced)

- Pakistan has **one of the highest breast cancer incidence rates in Asia**;
  roughly **1 in 9 women** is at lifetime risk.
  ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7283186/),
  [Aslam 2024](https://onlinelibrary.wiley.com/doi/full/10.1155/2024/2128388))
- A meta-analysis of **9,766 women** found only **28.7% practise self-exam**
  and just **15.3%** have ever had a clinical breast exam.
  ([PLOS One 2024](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0298275))
- In Peshawar, only **2.5%** of women examined themselves even once a month.
  ([PMC8236781](https://pmc.ncbi.nlm.nih.gov/articles/PMC8236781/))

The barriers women themselves report: **embarrassment, transport, and
confidentiality.** Kiran is designed around exactly those barriers — it is
private, at home, judgment-free, and it never needs a photo.

---

## What Kiran does — four agents, one companion

| Agent | Role |
|---|---|
| 🌸 **Awareness Guide** | Teaches *breast awareness* — how to look, how to feel, what is normal, which changes matter. (Evidence-based framing, not outdated "ritual BSE".) |
| 🗓️ **Monthly Companion** | Remembers her, checks in each month, and tracks changes over time. |
| 🩺 **Risk Assessor** | Listens to a reported change, runs **conservative, rule-based triage**, and writes a single honest sentence she can say to **someone she trusts** (husband, parent, or sibling) to get support to see a doctor. |
| 📍 **Care Finder** | Calls a real tool to find the nearest free/low-cost screening facility (Shaukat Khanum, Pink Ribbon, PAEC hospitals). |

An **orchestrator** routes each turn to the right agent and writes the monthly
log to memory — this is the agent loop tying the four specialists together.

---

## Why it's safe (we have no medical reviewer — so the sources are the reviewer)

1. **Closed, sourced knowledge base.** Agents may state medical facts *only*
   from `kiran_agent/src/knowledge/`, where every statement carries a citation
   (WHO, American Cancer Society, Shaukat Khanum, peer-reviewed studies). The
   UI shows a `📚 Source` chip on every claim, and `/sources` lists them all.
2. **Conservative triage is deterministic, not vibes.** Urgency is computed by
   `knowledge/triage.py` from a structured assessment — the model only reports
   what she said; the *rules* decide urgency, and they **never say "it's
   nothing."**
3. **Privacy by design.** No body images are ever requested, processed, or
   stored. Only her own words.
4. **Always in scope.** Kiran states clearly it is an educational companion,
   not a diagnosis, and not a replacement for a doctor.

---

## Architecture

```
AI_Hackathon/
├── kiran_agent/                 # FastAPI backend (the agent)
│   └── src/
│       ├── config/   settings + safety constants
│       ├── knowledge/ sourced facts (sources.py, knowledge_base.py, triage.py)
│       ├── memory/    per-user monthly check-in log
│       ├── tools/     Care Finder + OpenAI tool registry
│       ├── agents/    orchestrator + 4 specialists + llm wrapper
│       └── api/        FastAPI app (chat, SSE stream, voice, demo seed)
├── kiran-web/                   # Next.js 14 + Tailwind premium frontend
│   ├── app/        layout, page, fonts (incl. Noto Nastaliq Urdu)
│   ├── components/ Header, ActivityFeed, MessageCard, SourcesModal, KiranApp
│   └── lib/        api (SSE client), types, display metadata
├── render.yaml                  # one-click backend deploy (Render)
└── README.md
```

**Stack:** Python · FastAPI · OpenAI (GPT-4o structured outputs + function
calling, Whisper STT, TTS) · Next.js · TypeScript · Tailwind. Multimodal &
voice-first: she can **speak in Urdu and hear Kiran speak back**.

---

## Run it locally

**1) Backend**
```bash
cd kiran_agent
pip install -r requirements.txt
cp .env.example .env          # then paste your OPENAI_API_KEY into .env
uvicorn src.api.app:app --reload --port 8000
```

**2) Frontend** (in a second terminal)
```bash
cd kiran-web
npm install
cp .env.local.example .env.local   # NEXT_PUBLIC_API_BASE=http://localhost:8000
npm run dev
```
Open http://localhost:3000.

> On Windows, if `python` isn't found, use `py -m uvicorn ...`.

---

## Deploy

- **Backend → Render:** push to GitHub, then *New → Blueprint* and select this
  repo (`render.yaml`). Add `OPENAI_API_KEY` in the dashboard. (Railway/Fly/any
  container host also work via `kiran_agent/Dockerfile`.)
- **Frontend → Vercel:** *New Project* → set **Root Directory** to `kiran-web`,
  and set env var `NEXT_PUBLIC_API_BASE` to your deployed backend URL.

---

## The demo: "Ayesha's journey" (≈3 minutes)

Use the **⋯ Demo → Seed "Ayesha"** button (it backdates a check-in one month
so the Monthly Companion works without waiting).

1. **Meet Ayesha** (Peshawar, 34). Seeding triggers the **Monthly Companion**,
   which greets her by name and references last month — *memory, live*.
2. **Awareness Guide** — tap "Teach me to check"; play the gentle **Urdu
   voice** with English subtitles on screen. Don't dwell; show the tone.
3. **The pivot** — "I noticed something": the **Risk Assessor** runs triage and
   produces the **sentence for someone she trusts.** Read it aloud. *(The money moment.)*
4. **Care Finder** — watch the live **tool call** find a free screening centre
   near Peshawar.
5. **Close on the data** — open **📚 Sources**: every claim, cited.

Keep `🔒 Private · no photos` visible throughout. Have a screen-recording as a
backup in case live fails.

---

## Responsible-design note

We are a team building a tool for women's health and we are not the clinical
experts. That is *why* Kiran states no medical fact without an authoritative
citation, why its triage is conservative by rule, and why it always points to
a real clinician. Before any real-world use it should be reviewed by female
breast-health specialists and the women who would use it.
