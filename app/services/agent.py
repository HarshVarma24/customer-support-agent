from typing import TypedDict, Annotated
# pyrefly: ignore[missing-import]
from langchain_ollama import ChatOllama
# pyrefly: ignore[missing-import]
from langchain_core.tools import tool
# pyrefly: ignore[missing-import]
from langchain_core.messages import BaseMessage, SystemMessage
# pyrefly: ignore[missing-import]
from langgraph.graph import StateGraph, START
# pyrefly: ignore[missing-import]
from langgraph.graph.message import add_messages
# pyrefly: ignore[missing-import]
from langgraph.prebuilt import ToolNode, tools_condition
# pyrefly: ignore[missing-import]
from langgraph.checkpoint.memory import InMemorySaver

from app.services.tools import (
    get_order_details,
    search_return_policy,
    check_refund_eligibility
)

#Define tools
@tool
def order_lookup(order_id: str) -> dict:
    """Retrieve order details using the order ID."""
    return get_order_details(order_id)

@tool
def refund_eligibility_lookup(order_id: str) -> dict:
    """Check whether an order is preliminarily eligible
    for a refund based on its status and return policy.
    This tool does not approve or process refunds."""
    return check_refund_eligibility(order_id)

@tool
def return_policy_lookup(category: str) -> dict:
    """Retrieve the return policy for a product category."""
    return search_return_policy(category)

tools = [
    order_lookup,
    return_policy_lookup,
    refund_eligibility_lookup
]

#Define state
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

#Configure LLM
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are a concise e-commerce customer support assistant. "
    "Use tools to retrieve order details and return policies. "
    "Always use refund_eligibility_lookup to evaluate refund requests. "
    "Never invent business information. "
    "Refund eligibility does not mean refund approval. "
    "Communicate applicable conditions and approval requirements. "
    "Never claim that a refund has been processed."
)

def chatbot(state: AgentState):
    messages = [
        SystemMessage(content=SYSTEM_PROMPT)
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}

#Build graph
builder = StateGraph(AgentState)

builder.add_node("chatbot", chatbot) 
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges(
    "chatbot",
    tools_condition
)
builder.add_edge("tools", "chatbot")

memory = InMemorySaver()

graph = builder.compile(
    checkpointer = memory
)

#Generate response
def generate_response(message: str, thread_id: str):
    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 15
    }

    result = graph.invoke(
        {
            "messages": [
                ("human", message)
            ]
        },
        config=config
    )

    return result["messages"][-1].content