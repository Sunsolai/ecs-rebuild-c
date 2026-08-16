"""Architecture notes for Scheme C."""

# Scheme C — Domain Microservices + Thin LangGraph + Temporal
#
# services/order_service      :8001  MySQL
# services/logistics_service  :8002  MySQL
# services/postsale_service   :8003  MySQL
# services/knowledge_service  :8004  Neo4j GraphRAG
#
# apps/gateway + orchestrator  → HTTP clients only
# apps/workflows activities    → Order/Postsale HTTP
#
# Seeded from ecs-rebuild-b (Scheme B)
