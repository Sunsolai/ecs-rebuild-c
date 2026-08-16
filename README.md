<p align="center">
  <img src="docs/assets/banner.png" alt="ECS Rebuild-C — Domain Microservices" width="100%"/>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/语言-简体中文-1B4F72?style=for-the-badge" alt="简体中文"/></a>
  &nbsp;
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-117A65?style=for-the-badge" alt="English"/></a>
</p>

<p align="center">
  <b>Scheme C</b> · 领域微服务 + 薄 LangGraph + Temporal 写路径<br/>
  种子自 <a href="https://github.com/Sunsolai/ecs-rebuild-b">ecs-rebuild-b</a>
  · 对照 <a href="https://github.com/Sunsolai/ecs-rebuild">A</a> /
  <a href="https://github.com/Sunsolai/ecs-rebuild-b">B</a>
</p>

---

# ECS Rebuild-C — 方案 C（领域微服务）

将订单 / 物流 / 售后 / 知识拆为**独立 FastAPI 服务**；对话层与 Temporal Worker **只通过 HTTP** 访问领域能力，便于多端复用。

| | A | B | C（本仓） |
|--|---|---|-----------|
| 对话 | LangGraph | LangGraph | 薄 LangGraph |
| 领域逻辑 | 进程内 Tools | 进程内 Tools | **四微服务** |
| 写路径 | Tools 直写 | Temporal→MySQL | Temporal→**HTTP 领域 API** |

## 架构

```text
Client → Gateway(:8080)
       → LangGraph（HTTP Tools）
            ├─ order-service(:8001)
            ├─ logistics-service(:8002)
            ├─ postsale-service(:8003)
            ├─ knowledge-service(:8004)
            └─ Temporal start_* → Worker → order/postsale HTTP
```

## 服务端口

| 服务 | 端口 | 职责 |
|------|------|------|
| gateway | 8080 | 对话 + 工作流查询 |
| order-service | 8001 | 订单读、取消、改址 |
| logistics-service | 8002 | 快递、轨迹、投诉 |
| postsale-service | 8003 | 售后读、提交 |
| knowledge-service | 8004 | GraphRAG 检索 |
| temporal | 7233 | 工作流引擎 |
| temporal-ui | 8088 | Temporal UI |

## 快速开始

```bash
cd ecs-rebuild-c
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

```bash
# 领域服务（多终端）
set PYTHONPATH=.
uvicorn services.order_service.main:app --port 8001
uvicorn services.logistics_service.main:app --port 8002
uvicorn services.postsale_service.main:app --port 8003
uvicorn services.knowledge_service.main:app --port 8004

# Temporal + Worker + Gateway
docker compose up -d temporal temporal-db temporal-ui
python -m apps.workflows.worker
uvicorn apps.gateway.main:app --port 8080 --reload
```

或：`docker compose up -d --build`

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | `scheme=C` |
| POST | `/v1/chat` | 多轮对话 |
| GET | `/v1/workflows/{id}` | Temporal 状态 |

各领域服务另有 `/health`（如 `http://127.0.0.1:8001/health`）。
