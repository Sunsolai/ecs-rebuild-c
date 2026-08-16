<p align="center">
  <img src="docs/assets/banner.png" alt="ECS Rebuild-B — LangGraph + Temporal" width="100%"/>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/语言-简体中文-1B4F72?style=for-the-badge" alt="简体中文"/></a>
  &nbsp;
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-117A65?style=for-the-badge" alt="English"/></a>
</p>

<p align="center">
  <b>Scheme B</b> · LangGraph 对话编排 + Temporal 写路径<br/>
  种子自 <a href="https://github.com/Sunsolai/ecs-rebuild">ecs-rebuild（方案 A）</a> · 独立仓库（非 fork）
</p>

---

# ECS Rebuild-B — 方案 B（LangGraph + Temporal）

在方案 A 多智能体客服基础上，将**取消订单 / 改收货地址 / 提交售后**等写操作改为 **Temporal 持久化工作流**：Agent 只负责澄清与下发命令，Worker 执行可重试、可审计的写库逻辑。

| 对比 | 方案 A (`ecs-rebuild`) | 方案 B（本仓） |
|------|------------------------|----------------|
| 对话编排 | LangGraph Supervisor | 同左 |
| 读路径 | Tools → MySQL | 同左 |
| 写路径 | Tools 内直接 `commit` | `start_*` → Temporal → Activity |
| 进程 | Gateway | Gateway + Worker + Temporal |

## 架构

```text
Client
  → FastAPI Gateway (/v1/chat, /v1/workflows/{id})
  → LangGraph Supervisor → 领域 Agent
       ├─ 只读 Tools → MySQL
       └─ Command Tools → Temporal start_workflow
                              → Worker Activities → MySQL
```

工作流：`CancelOrderWorkflow` · `ModifyAddressWorkflow` · `CreatePostsaleWorkflow`

## 目录

```text
ecs-rebuild-b/
├── apps/
│   ├── gateway/           # FastAPI（含工作流查询 API）
│   ├── orchestrator/      # LangGraph
│   ├── tools/             # 只读 Tools + commands.py
│   ├── knowledge/         # GraphRAG
│   └── workflows/         # Temporal definitions / activities / worker
├── packages/shared/       # 配置、ORM、命令 DTO
├── docker-compose.yml     # gateway + worker + temporal + mysql + neo4j
└── scripts/run_worker.py
```

## 快速开始

### 1. 环境

- Python 3.10+
- MySQL 8（可与方案 A 共用 `ecs` 业务库）
- Temporal（推荐 Compose `temporalio/auto-setup`）
- DashScope `API_KEY`

```bash
cd ecs-rebuild-b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 2. 启动 Temporal（Compose）

```bash
docker compose up -d temporal temporal-db temporal-ui
```

- Temporal gRPC：`localhost:7233`
- Temporal UI：`http://localhost:8088`

### 3. 启动 Worker 与 Gateway

```bash
set PYTHONPATH=.
python -m apps.workflows.worker
# 另开终端
uvicorn apps.gateway.main:app --host 0.0.0.0 --port 8080 --reload
```

或：`docker compose up -d --build`

### 4. 调用

```bash
curl -X POST http://127.0.0.1:8080/v1/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\": \"帮我取消订单\", \"user_id\": \"1\", \"thread_id\": \"b-demo-1\"}"

curl http://127.0.0.1:8080/v1/workflows/<workflow_id>
```

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查（`scheme=B`） |
| POST | `/v1/chat` | 多轮对话 |
| GET | `/v1/workflows/{id}` | 查询 Temporal 工作流状态/结果 |

## 与方案 C 的衔接

方案 C 将把 `apps/tools` / activities 抽成独立领域微服务；本仓 Temporal 命令层可改为调用那些 HTTP API。
