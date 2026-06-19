# STATUS 200 — Hackathon Architecture

> A reusable, theme-agnostic **social-impact platform** you can re-skin into almost
> any "safer communities / public safety / mental health / disaster response"
> product in **under 30 minutes**.
>
> The trick: every part of the product that changes between themes (branding,
> AI behaviour, categories, severity rules, dashboard metrics, pitch) is data
> inside a **Prompt Pack**. Change `ACTIVE_PACK` in `.env` → the whole app
> re-skins itself. The code never changes.

---

## 1. System Architecture

```
                                  ┌──────────────────────────────────────────┐
                                  │                BROWSER                     │
                                  └──────────────────────┬─────────────────────┘
                                                         │ HTTP
                                                         ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  FRONTEND  ·  Streamlit  (port 8501)                                         │
│  Login · Register · Dashboard · Submit Incident · History · AI Assistant ·   │
│  Document Q&A · Admin                                                         │
│  - Plotly charts / KPI cards / tables                                        │
│  - api_client.py  (thin REST wrapper, JWT in session_state)                  │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                    │ REST + Bearer JWT
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  BACKEND  ·  FastAPI  (port 8000)                                            │
│                                                                              │
│   api/routes ──► services ──► crud ──► models ──► PostgreSQL                 │
│        │             │                                                        │
│        │             ├── services/ai      (LLM abstraction layer)           │
│        │             │      └── factory → Ollama | Gemini | OpenAI | Groq    │
│        │             ├── services/rag      (PDF → chunks → embeddings)       │
│        │             └── prompts/packs     (20 societal-problem packs)       │
│        │                                                                      │
│   core/security (JWT)   core/config (env)   core/database (SQLAlchemy)       │
└──────────┬───────────────────────┬───────────────────────┬───────────────────┘
           │                       │                        │
           ▼                       ▼                        ▼
   ┌───────────────┐     ┌───────────────────┐    ┌────────────────────────┐
   │  PostgreSQL   │     │   ChromaDB         │    │  LLM Providers          │
   │  (port 5432)  │     │   (port 8000 int)  │    │  Ollama (local)         │
   │  users        │     │   vector store     │    │  Gemini / OpenAI / Groq │
   │  incidents    │     │   doc embeddings   │    │  (HTTP APIs)            │
   │  analyses     │     └───────────────────┘    └────────────────────────┘
   │  conversations│
   │  chat_messages│
   │  documents    │
   └───────────────┘
```

### Request flow — "Submit Incident"

```
User → Streamlit (Submit Incident)
     → POST /incidents            (JWT)
        → crud.incident.create
        → services.ai.analyze_incident(title, description)
            → factory.get_provider()  (env: AI_PROVIDER)
            → provider.classify / summarize / risk / recommend
            → returns {category, severity, confidence, summary, recommended_actions}
        → crud.analysis.create   (linked to incident)
     ← {incident, analysis}
Dashboard auto-updates KPIs + Plotly charts from /dashboard/stats
```

---

## 2. Folder Structure

```
STATUS_200_Prep/
├── docker-compose.yml          # one command: docker compose up
├── .env.example                # copy → .env
├── README.md
├── ARCHITECTURE.md             # this file
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── start.sh                # wait-for-db → migrate → (seed) → uvicorn
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 0001_initial.py
│   ├── scripts/
│   │   ├── seed.py             # Python demo-data generator (100 users / 500 incidents)
│   │   └── seed.sql            # pure-SQL equivalent
│   └── app/
│       ├── main.py             # FastAPI app + router wiring + CORS
│       ├── core/
│       │   ├── config.py       # pydantic-settings (all env vars)
│       │   ├── database.py     # engine, SessionLocal, Base, get_db
│       │   └── security.py     # hashing + JWT encode/decode
│       ├── models/             # SQLAlchemy ORM
│       │   ├── user.py  incident.py  analysis.py
│       │   ├── conversation.py  chat_message.py  document.py
│       ├── schemas/            # Pydantic v2 request/response
│       ├── crud/               # DB access (generic Base + per-model)
│       ├── api/
│       │   ├── deps.py         # get_db, get_current_user, require_admin
│       │   └── routes/         # auth users incidents analysis chat documents dashboard meta
│       ├── services/
│       │   ├── ai/
│       │   │   ├── base.py            # LLMProvider ABC
│       │   │   ├── ollama_provider.py
│       │   │   ├── gemini_provider.py
│       │   │   ├── openai_provider.py
│       │   │   ├── groq_provider.py
│       │   │   ├── factory.py         # env → provider
│       │   │   └── analyzer.py        # analyze_incident() + chat/summarize/risk
│       │   └── rag/
│       │       ├── vector_store.py    # ChromaDB client + embeddings
│       │       └── rag_service.py     # upload → chunk → embed → retrieve → answer
│       └── prompts/
│           └── packs.py        # 20 societal-problem PROMPT PACKS  ← the secret weapon
│
└── frontend/
    ├── Dockerfile
    ├── requirements.txt
    ├── app.py                  # entry, routing, auth gate, theming
    ├── api_client.py           # REST wrapper
    ├── theme.py                # pulls active pack branding from backend
    └── views/                  # one module per page
        ├── login.py register.py dashboard.py submit_incident.py
        ├── history.py assistant.py documents.py admin.py
```

---

## 3. Database Schema

```
┌────────────── users ──────────────┐         ┌──────────── incidents ────────────┐
│ id            PK                   │1       *│ id            PK                    │
│ email         UNIQUE               ├────────►│ reporter_id   FK → users.id        │
│ full_name                          │         │ title                              │
│ hashed_password                    │         │ description   TEXT                  │
│ role          enum(user,admin,...) │         │ category                           │
│ is_active     bool                 │         │ severity      enum                  │
│ created_at                         │         │ status        enum(open,...)        │
└────────────────────────────────────┘         │ location / lat / lng               │
                                                │ is_anonymous  bool                 │
                                                │ created_at                         │
                                                └──────────┬─────────────────────────┘
                                                           │1
                                                           ▼1
                                          ┌──────────── analyses ─────────────┐
                                          │ id            PK                    │
                                          │ incident_id   FK → incidents.id     │
                                          │ category                            │
                                          │ severity                            │
                                          │ confidence    float                 │
                                          │ summary       TEXT                  │
                                          │ recommended_actions  JSON           │
                                          │ provider / model                    │
                                          │ raw           JSON                   │
                                          │ created_at                          │
                                          └─────────────────────────────────────┘

┌──────── conversations ────────┐1     *┌──────── chat_messages ────────┐
│ id          PK                 ├──────►│ id            PK               │
│ user_id     FK → users.id      │       │ conversation_id FK            │
│ title                          │       │ role  enum(user,assistant,sys)│
│ kind  enum(assistant,document) │       │ content       TEXT            │
│ document_id FK → documents.id? │       │ created_at                    │
│ created_at                     │       └───────────────────────────────┘
└────────────────────────────────┘

┌──────────────── documents ────────────────┐
│ id            PK                            │
│ owner_id      FK → users.id                 │
│ filename / content_type / size_bytes        │
│ collection    (chroma collection name)      │
│ num_chunks    int                           │
│ status        enum(processing,ready,failed) │
│ created_at                                  │
└─────────────────────────────────────────────┘
```

`category` / `severity` **values are not hard-coded** — they come from the active
Prompt Pack, so the same columns describe cyberbullying reports, flood alerts or
mental-health check-ins without a migration.

---

## 4. API Endpoints

| Method | Path                         | Auth   | Purpose                                  |
|--------|------------------------------|--------|------------------------------------------|
| POST   | `/auth/register`             | –      | Create account                           |
| POST   | `/auth/login`                | –      | OAuth2 password → JWT                     |
| GET    | `/auth/me`                   | user   | Current user                             |
| GET    | `/users`                     | admin  | List users                               |
| PATCH  | `/users/{id}`                | admin  | Update role / active                     |
| POST   | `/incidents`                 | user   | Create incident (auto AI-analysis)       |
| GET    | `/incidents`                 | user   | List (own; admin sees all) + filters     |
| GET    | `/incidents/{id}`            | user   | Detail + analysis                         |
| PATCH  | `/incidents/{id}`            | user   | Update status / fields                   |
| DELETE | `/incidents/{id}`            | owner  | Delete                                   |
| POST   | `/analysis/analyze`          | user   | Stateless analyze {title, description}   |
| POST   | `/analysis/incident/{id}`    | user   | (Re)run analysis for an incident         |
| POST   | `/chat/conversations`        | user   | Start a conversation                     |
| GET    | `/chat/conversations`        | user   | List conversations                       |
| POST   | `/chat/conversations/{id}/messages` | user | Send message → AI reply             |
| GET    | `/chat/conversations/{id}/messages` | user | History                             |
| POST   | `/documents/upload`          | user   | Upload PDF → chunk → embed               |
| GET    | `/documents`                 | user   | List documents                           |
| POST   | `/documents/{id}/ask`        | user   | RAG question over a document             |
| DELETE | `/documents/{id}`            | owner  | Delete doc + embeddings                  |
| GET    | `/dashboard/stats`           | user   | KPIs + breakdowns for charts             |
| GET    | `/dashboard/admin`           | admin  | Org-wide metrics                         |
| GET    | `/meta/pack`                 | –      | Active pack branding (theme, categories) |
| GET    | `/health`                    | –      | Liveness                                 |

---

## 5. AI Abstraction Layer

```
                       analyze_incident(title, description)
                                     │
                          ┌──────────▼───────────┐
                          │   analyzer.py        │  builds prompts from ACTIVE_PACK
                          └──────────┬───────────┘
                                     │ calls
                          ┌──────────▼───────────┐
                          │  factory.get_provider│  reads AI_PROVIDER env
                          └──────────┬───────────┘
            ┌──────────────┬─────────┴────────┬───────────────┐
            ▼              ▼                  ▼               ▼
      OllamaProvider  GeminiProvider   OpenAIProvider   GroqProvider
            └──────────────┴────────┬─────────┴───────────────┘
                                    ▼
                       LLMProvider (ABC)
                       - chat(messages) -> str
                       - complete(prompt) -> str
                       - json_complete(prompt, schema) -> dict
                       capabilities: classify · summarize · risk · recommend
```

* **One interface, four backends.** Swap providers with `AI_PROVIDER=groq|openai|gemini|ollama`.
* **Graceful degradation.** If the chosen provider has no key/host, the analyzer
  falls back to a deterministic heuristic so the demo never crashes on stage.
* **Pack-driven prompts.** The system prompt, categories and severity rubric are
  injected from the active Prompt Pack, so the *same* analyzer classifies scams,
  floods or self-harm risk depending only on `ACTIVE_PACK`.

---

## 6. Deployment Strategy

| Stage        | How                                                                    |
|--------------|------------------------------------------------------------------------|
| Local / demo | `docker compose up` — postgres + chromadb + backend + frontend         |
| Migrations   | `start.sh` waits for DB, runs `alembic upgrade head`, optional seed     |
| Seed         | `SEED_ON_START=true` → 100 users / 500 incidents / analyses on boot     |
| Cloud (fast) | Backend+frontend to Render/Railway/Fly; Neon/Supabase Postgres; Chroma as a service or sidecar |
| Config       | 100% env-driven (`.env`), no code edits to change theme/provider/db     |

**Demo-day playbook:** `cp .env.example .env` → set `ACTIVE_PACK` + one AI key →
`docker compose up` → seeded, branded, working product in ~3 minutes.

---

## 7. Docker Architecture

```
docker compose up
   ├── postgres    (postgres:16-alpine)      volume: pgdata
   ├── chromadb    (chromadb/chroma)          volume: chroma_data
   ├── backend     (./backend)  8000          depends_on: postgres, chromadb
   │                 start.sh → migrate → seed? → uvicorn
   └── frontend    (./frontend) 8501          depends_on: backend
```

* Health-checked Postgres + Chroma so the backend only starts when deps are ready.
* Named volumes persist data between runs; delete them to reset the demo.
* `host.docker.internal` lets the backend reach an **Ollama** running on the host.

---

## 8. How to Adapt to Any Theme (≤ 30 min)

The platform separates **mechanism** (report → AI-analyse → triage → dashboard →
chat → docs) from **content** (what we call things). Mechanism is universal across
every hinted theme. Content lives in **Prompt Packs**.

A Prompt Pack (`backend/app/prompts/packs.py`) is one dict:

```python
"domestic_safety": PromptPack(
    name="HavenLine",
    tagline="A discreet companion for safety and support",
    colors={"primary": "#6C5CE7", "accent": "#FD79A8", ...},
    landing="...",
    system_prompt="You are a trauma-informed safety assistant ...",
    categories=["Emotional abuse", "Physical safety", "Financial control", ...],
    severity_rules={"critical": "...", "high": "...", ...},
    dashboard_metrics=["Open cases", "High-risk reports", "Avg response time"],
    pitch="...",
)
```

**The 30-minute switch:**

1. **(2 min)** Read the revealed theme. Pick the closest of the 20 packs.
2. **(1 min)** Set `ACTIVE_PACK=<that pack>` in `.env`. Done — branding, colours,
   AI behaviour, categories, severity, dashboard labels and pitch all change.
3. **(10 min)** Tweak the pack's wording / categories to match the exact brief
   (edit one dict). Optionally add a brand-new pack by copying one.
4. **(10 min)** Add at most one theme-specific feature (e.g. a map, an SOS button,
   a hotline card) as a single Streamlit view + one endpoint.
5. **(5 min)** Re-seed so the demo data uses the new categories: `docker compose
   run backend python -m scripts.seed`.
6. **(2 min)** `docker compose up` and rehearse the pitch from `pack.pitch`.

Because categories/severity are stored as plain strings driven by the pack, **no
database migration** is ever needed to change themes.
