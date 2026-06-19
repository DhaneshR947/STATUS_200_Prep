# STATUS 200 — Hackathon Starter Kit 🚀

> A **theme-agnostic social-impact platform**. Build once, re-skin in 30 minutes
> into almost any "safer communities / public safety / mental health / disaster
> response / child protection / road safety" product on hackathon day.

Full-stack, AI-native, demo-ready:

* **Backend** — FastAPI · SQLAlchemy · PostgreSQL · JWT · Alembic
* **AI layer** — one interface, four providers: **Ollama · Gemini · OpenAI · Groq**
* **RAG** — ChromaDB + LangChain · upload PDFs · chat with documents
* **Frontend** — Streamlit · Plotly charts · KPI cards · 8 pages
* **Demo data** — 100 users · 500 incidents · AI analyses · conversations
* **Docker** — `docker compose up` brings up everything

See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for diagrams, schema and the
30-minute theme-switch playbook.

---

## ⚡ Quick start

```bash
cp .env.example .env          # set ACTIVE_PACK + one AI key (GROQ_API_KEY is easiest)
docker compose up --build     # postgres + chromadb + backend + frontend
```

* Frontend: <http://localhost:8501>
* API docs: <http://localhost:8000/docs>
* Default admin (seeded): **admin@status200.dev / admin123**

The backend auto-runs migrations and seeds 100 users / 500 incidents on first boot
(`SEED_ON_START=true`), so the dashboards look impressive immediately.

---

## 🎭 Switch themes in 30 minutes

Everything that changes between themes lives in **one file**:
`backend/app/prompts/packs.py` (20 ready-made packs). To re-skin the entire
product — branding, colours, AI behaviour, categories, severity rules, dashboard
labels, pitch — change **one line**:

```env
ACTIVE_PACK=domestic_safety   # or cyber_safety, disaster_response, mental_health, ...
```

Restart, optionally re-seed (`docker compose run --rm backend python -m scripts.seed`),
and the same codebase is now a different product. No migrations. No code edits.

Available packs: `community_safety` · `cyber_safety` · `domestic_safety` ·
`mental_health` · `child_protection` · `road_safety` · `disaster_response` ·
`elderly_support` · `scam_detection` · `public_service` · `crime_reporting` ·
`womens_safety` · `campus_safety` · `flood_alert` · `fire_safety` ·
`substance_support` · `bullying_report` · `lost_found_persons` ·
`food_security` · `environmental_hazard`.

---

## 🧠 Choosing an AI provider

```env
AI_PROVIDER=groq        # groq | openai | gemini | ollama
GROQ_API_KEY=...        # recommended: fast + free tier
```

* **Groq** — fastest, generous free tier → best hackathon default.
* **Ollama** — fully local, no key, works offline (set `AI_PROVIDER=ollama`).
* **Gemini / OpenAI** — drop in a key.
* **No key at all?** The analyzer falls back to a deterministic heuristic, so demos
  never hard-crash.

---

## 🗂️ Project layout

```
backend/   FastAPI app (models, schemas, crud, services/ai, services/rag, prompts)
frontend/  Streamlit app (8 pages, Plotly, API client)
docker-compose.yml
.env.example
ARCHITECTURE.md
```

## 🧪 Local dev without Docker

```bash
# Backend
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg2://status200:status200pass@localhost:5432/status200
alembic upgrade head
python -m scripts.seed
uvicorn app.main:app --reload

# Frontend
cd frontend && pip install -r requirements.txt
export API_BASE_URL=http://localhost:8000
streamlit run app.py
```
