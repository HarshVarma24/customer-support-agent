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
from langgraph.types import interrupt, Command
from langchain_core.tools import InjectedToolCallId
from langchain_core.runnables import RunnableConfig

from app.services.tools import (
    get_order_details,
    search_return_policy,
    check_refund_eligibility,
    create_refund_request,
    update_refund_status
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

@tool
def request_refund(
    order_id: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
    config: RunnableConfig
) -> dict:
    """Request human approval when the customer explicitly
    asks to initiate a refund."""

    thread_id = config["configurable"]["thread_id"]

    eligibility = check_refund_eligibility(order_id)

    if eligibility.get("eligible") is not True:
        return eligibility

    refund = create_refund_request(
        order_id=eligibility["order_id"],
        thread_id=thread_id,
        operation_id=f"{thread_id}:{tool_call_id}",
        reason="Customer requested a refund"
    )

    decision = interrupt({
        "action": "refund_approval",
        "refund_id": refund["refund_id"],
        "order_id": order_id,
        "eligibility": eligibility,
        "message": "Human approval required for refund."
    })

    result = update_refund_status(
        refund["refund_id"],
        decision
    )

    return result

tools = [
    order_lookup,
    return_policy_lookup,
    refund_eligibility_lookup,
    request_refund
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
    "Use refund_eligibility_lookup for eligibility inquiries. "
    "Use request_refund only when the customer explicitly "
    "requests to initiate a refund. "
    "Never invent business information. "
    "Never bypass human approval. "
    "Never claim that actual money has been refunded. "
    "Refund approvals are simulated."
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
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15
    }

    if graph.get_state(config).next:
        return {
            "status": "pending",
            "thread_id": thread_id,
            "message": "An existing workflow requires attention."
        }

    result = graph.invoke(
        {"messages": [("human", message)]},
        config=config
    )

    return process_result(result, thread_id)


def process_result(result: dict, thread_id: str):

    if "__interrupt__" in result:
        return {
            "status": "pending_approval",
            "thread_id": thread_id,
            "approval_request": result["__interrupt__"][0].value
        }

    return {
        "status": "completed",
        "thread_id": thread_id,
        "response": result["messages"][-1].content
    }

def resume_response(thread_id: str, approved: bool):

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15
    }

    state = graph.get_state(config)

    if not any(task.interrupts for task in state.tasks):
        raise ValueError("No pending approval for this thread.")

    result = graph.invoke(
        Command(resume=approved),
        config=config
    )

    return process_result(result, thread_id)


