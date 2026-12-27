from app.services.hitl_demo import graph
from langgraph.types import Command

config = {
    "configurable": {
        "thread_id": "approval_001"
    }
}

# Start the graph
result = graph.invoke(
    {"order_id": "ORD102"},
    config=config
)

print("Paused:", result)

# Take human input
decision = input("Approve refund? (yes/no): ").strip().lower()

# Resume the graph
result = graph.invoke(
    Command(resume=(decision == "yes")),
    config=config
)

print("Final result:", result)