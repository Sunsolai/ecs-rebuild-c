<p align="center">
  <img src="docs/assets/banner.png" alt="ECS Rebuild-B — LangGraph + Temporal" width="100%"/>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/语言-简体中文-1B4F72?style=for-the-badge" alt="简体中文"/></a>
  &nbsp;
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-117A65?style=for-the-badge" alt="English"/></a>
</p>

<p align="center">
  <b>Scheme B</b> · LangGraph orchestration + Temporal write path<br/>
  Seeded from <a href="https://github.com/Sunsolai/ecs-rebuild">ecs-rebuild (Scheme A)</a> · independent repo (not a fork)
</p>

---

# ECS Rebuild-B — Scheme B (LangGraph + Temporal)

Builds on Scheme A multi-agent CS by moving **cancel order / modify address / create postsale** writes onto **Temporal durable workflows**. Agents clarify and emit commands; workers perform retryable, auditable DB updates.

| | Scheme A (`ecs-rebuild`) | Scheme B (this repo) |
|--|--------------------------|----------------------|
| Dialog | LangGraph Supervisor | Same |
| Reads | Tools → MySQL | Same |
| Writes | Direct `commit` in tools | `start_*` → Temporal → Activity |
| Processes | Gateway | Gateway + Worker + Temporal |

## Architecture

```text
Client
  → FastAPI Gateway (/v1/chat, /v1/workflows/{id})
  → LangGraph Supervisor → specialist agents
       ├─ Read tools → MySQL
       └─ Command tools → Temporal start_workflow
                              → Worker activities → MySQL
```

Workflows: `CancelOrderWorkflow` · `ModifyAddressWorkflow` · `CreatePostsaleWorkflow`

## Layout

```text
ecs-rebuild-b/
├── apps/
│   ├── gateway/           # FastAPI (+ workflow status API)
│   ├── orchestrator/      # LangGraph
│   ├── tools/             # Read tools + commands.py
│   ├── knowledge/         # GraphRAG
│   └── workflows/         # Temporal definitions / activities / worker
├── packages/shared/       # Config, ORM, command DTOs
├── docker-compose.yml
└── scripts/run_worker.py
```

## Quick Start

### 1. Prerequisites

- Python 3.10+
- MySQL 8 (same `ecs` schema as Scheme A, reusable)
- Temporal (Compose `temporalio/auto-setup` recommended)
- DashScope `API_KEY`

```bash
cd ecs-rebuild-b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 2. Start Temporal

```bash
docker compose up -d temporal temporal-db temporal-ui
```

- gRPC: `localhost:7233`
- UI: `http://localhost:8088`

### 3. Worker + Gateway

```bash
set PYTHONPATH=.
python -m apps.workflows.worker
# other terminal
uvicorn apps.gateway.main:app --host 0.0.0.0 --port 8080 --reload
```

Or: `docker compose up -d --build`

### 4. Call

```bash
curl -X POST http://127.0.0.1:8080/v1/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\": \"Cancel my order\", \"user_id\": \"1\", \"thread_id\": \"b-demo-1\"}"

curl http://127.0.0.1:8080/v1/workflows/<workflow_id>
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health (`scheme=B`) |
| POST | `/v1/chat` | Multi-turn chat |
| GET | `/v1/workflows/{id}` | Temporal workflow status/result |

## Next: Scheme C

Extract domain tools/activities into microservices; Temporal activities call those HTTP APIs instead of SQLAlchemy directly.
