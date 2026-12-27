from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    order_id: str
    approved: bool
    status: str

def human_approval(state: State):
    decision = interrupt({
        "order_id": state["order_id"],
        "message": "Do you approve this refund?"
    })

    return{
        "approved": decision,
        "status": "approved" if decision else "rejected"
    }

builder = StateGraph(State)

builder.add_node("human_approval", human_approval)
builder.add_edge(START, "human_approval")
builder.add_edge("human_approval", END)

memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)
