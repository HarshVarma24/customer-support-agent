from typing import TypedDict

# pyrefly: ignore[missing-import]
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict):
    message: str
    order_id: str
    response: str

def understand_query(state: AgentState):
    message = state["message"]

    if "ORD101" in message:
        return {"order_id": "ORD101"}
    
    return {"order_id": ""}

def retrieve_order(state: AgentState):
    order_id = state["order_id"]

    if order_id:
        return {"response": f"Retrieving details for {order_id}"}

    return {"response": "Please provide a valid order ID."}


# Conditional routing function
def route_query(state: AgentState):
    if state["order_id"]:
        return "retrieve_order"

    return "ask_customer"


# New node
def ask_customer(state: AgentState):
    return {
        "response": "Please provide your order ID so I can check its status."
    }

builder = StateGraph(AgentState)

builder.add_node("understand_query", understand_query)
builder.add_node("retrieve_order", retrieve_order)
builder.add_node("ask_customer", ask_customer)

builder.add_edge(START, "understand_query")

builder.add_conditional_edges(
    "understand_query",
    route_query
)

builder.add_edge("retrieve_order", END)
builder.add_edge("ask_customer", END)

graph = builder.compile()

result = graph.invoke({
    "message": "Where is my order?",
    "order_id": "",
    "response": ""
})

print(result)
