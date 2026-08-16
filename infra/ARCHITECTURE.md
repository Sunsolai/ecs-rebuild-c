"""Architecture notes for Scheme B (LangGraph + Temporal)."""

# Scheme B — LangGraph Multi-Agent + Temporal Write Path
#
# Gateway (FastAPI)
#   POST /v1/chat              → Orchestrator.chat()
#   GET  /v1/workflows/{id}    → Temporal describe/result
#
# Orchestrator (LangGraph StateGraph)
#   START → supervisor → {order|logistics|postsale|knowledge|chitchat} → END
#
# Read path: Domain Tools → MySQL
# Write path: Command Tools → Temporal start_workflow → Worker Activities → MySQL
#
# Workflows
#   CancelOrderWorkflow / ModifyAddressWorkflow / CreatePostsaleWorkflow
#
# Seeded from: https://github.com/Sunsolai/ecs-rebuild (Scheme A)
# Next: Scheme C — extract domain microservices
