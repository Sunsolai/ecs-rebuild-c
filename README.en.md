<p align="center">
  <img src="docs/assets/banner.png" alt="ECS Rebuild-C — Domain Microservices" width="100%"/>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/语言-简体中文-1B4F72?style=for-the-badge" alt="简体中文"/></a>
  &nbsp;
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-117A65?style=for-the-badge" alt="English"/></a>
</p>

<p align="center">
  <b>Scheme C</b> · Domain microservices + thin LangGraph + Temporal writes<br/>
  Seeded from <a href="https://github.com/Sunsolai/ecs-rebuild-b">ecs-rebuild-b</a>
  · See also <a href="https://github.com/Sunsolai/ecs-rebuild">A</a> /
  <a href="https://github.com/Sunsolai/ecs-rebuild-b">B</a>
</p>

---

# ECS Rebuild-C — Scheme C (Domain Microservices)

Splits order / logistics / postsale / knowledge into **standalone FastAPI services**. The dialog layer and Temporal worker access domain capabilities **only via HTTP**, enabling multi-channel reuse.

| | A | B | C (this repo) |
|--|---|---|----------------|
| Dialog | LangGraph | LangGraph | Thin LangGraph |
| Domain logic | In-process tools | In-process tools | **Four microservices** |
| Writes | Direct tools | Temporal→MySQL | Temporal→**HTTP domain APIs** |

## Architecture

```text
Client → Gateway(:8080)
       → LangGraph (HTTP tools)
            ├─ order-service(:8001)
            ├─ logistics-service(:8002)
            ├─ postsale-service(:8003)
            ├─ knowledge-service(:8004)
            └─ Temporal start_* → Worker → order/postsale HTTP
```

## Ports

| Service | Port | Role |
|---------|------|------|
| gateway | 8080 | Chat + workflow status |
| order-service | 8001 | Orders, cancel, address |
| logistics-service | 8002 | Carriers, tracking, complaints |
| postsale-service | 8003 | Postsale read/create |
| knowledge-service | 8004 | GraphRAG search |
| temporal | 7233 | Workflow engine |
| temporal-ui | 8088 | Temporal UI |

## Quick Start

```bash
cd ecs-rebuild-c
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

```bash
set PYTHONPATH=.
uvicorn services.order_service.main:app --port 8001
uvicorn services.logistics_service.main:app --port 8002
uvicorn services.postsale_service.main:app --port 8003
uvicorn services.knowledge_service.main:app --port 8004

docker compose up -d temporal temporal-db temporal-ui
python -m apps.workflows.worker
uvicorn apps.gateway.main:app --port 8080 --reload
```

Or: `docker compose up -d --build`

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | `scheme=C` |
| POST | `/v1/chat` | Multi-turn chat |
| GET | `/v1/workflows/{id}` | Temporal status |

Each domain service also exposes `/health` (e.g. `http://127.0.0.1:8001/health`).
