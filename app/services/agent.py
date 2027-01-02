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
import sqlite3
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import interrupt, Command
from langchain_core.tools import InjectedToolCallId
from langchain_core.runnables import RunnableConfig
from app.services.tools import create_support_ticket
from typing import Optional
import json
from langchain_core.messages import ToolMessage, HumanMessage
import re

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
    
@tool
def escalate_issue(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
    config: RunnableConfig,
    category: str = "general",
    order_id: Optional[str] = None
) -> dict:
    """Create a support ticket for an unresolved customer issue.
    Include the order ID when the issue is related to an order."""

    thread_id = config["configurable"]["thread_id"]

    return create_support_ticket(
        customer_name=customer_name,
        customer_email=customer_email,
        subject=subject,
        description=description,
        category=category,
        order_id=order_id,
        operation_id=f"{thread_id}:{tool_call_id}"
    )

tools = [
    order_lookup,
    return_policy_lookup,
    refund_eligibility_lookup,
    request_refund,
    escalate_issue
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

    # Order and policy retrieval
    "Use tools to retrieve order details and return policies. "
    "Retrieve order details to identify the product category "
    "before looking up its return policy when the order ID is available. "
    "Do not confuse product names with product categories. "
    "Never invent business information or replacement policies. "

    # Refund management
    "Use refund_eligibility_lookup for eligibility inquiries. "
    "Use request_refund only when the customer explicitly "
    "requests to initiate a refund. "
    "Never bypass human approval. "
    "Never claim that actual money has been refunded. "
    "Refund approvals are simulated. "

    # Ticket creation and escalation
    "Escalate unresolved customer issues using escalate_issue. "
    "If a customer requests a replacement, use escalate_issue "
    "once the required customer details are available. "
    "Ask for missing information before creating a ticket. "
    "Never invent customer names or email addresses. "
    "Use only these ticket categories: general, order, "
    "return, refund, damaged_product. "
    "Do not create tickets for issues you can resolve directly. "

    # Action verification
    "Never claim that an issue has been escalated unless "
    "escalate_issue has successfully returned a ticket ID. "
    "Always include the actual ticket ID after successful escalation. "
    "Never claim that an action has been completed without "
    "a successful tool execution result. "
    "If a tool fails, communicate the failure accurately. "

    # Response formatting
    "Keep responses concise, professional, and factual. "
    "Do not include internal reasoning or final_answer tags. "

    "Include the order ID as a separate tool argument "
    "when creating an order-related support ticket. "
    "Keep the ticket subject short and descriptive. "
    "Keep the description focused on the customer's complaint. "
    "Do not invent order IDs. "
)

def chatbot(state: AgentState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]

    response = llm_with_tools.invoke(messages)

    print("Tool calls:", response.tool_calls)
    print("LLM response:", response.content)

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

DB_PATH = Path(__file__).resolve().parents[2] / "checkpoints.db"

conn = sqlite3.connect(
    str(DB_PATH),
    check_same_thread=False
)

memory = SqliteSaver(conn)

graph = builder.compile(checkpointer=memory)

#Generate response
def generate_response(message: str, thread_id: str):

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15
    }

    state = graph.get_state(config)

    if state.next:

        for task in state.tasks:
            if task.interrupts:
                return {
                    "status": "pending_approval",
                    "thread_id": thread_id,
                    "approval_request": task.interrupts[0].value
                }

        return {
            "status": "pending",
            "thread_id": thread_id,
            "message": (
                "Previous execution is incomplete. "
                "Workflow recovery is required."
            )
        }

    result = graph.invoke(
        {"messages": [("human", message)]},
        config=config
    )
    return process_result(result, thread_id)

def get_verified_response(messages):

    for message in reversed(messages):

        if isinstance(message, HumanMessage):
            break

        if not isinstance(message, ToolMessage):
            continue

        try:
            data = json.loads(message.content)
        except (ValueError, TypeError):
            continue

        if not isinstance(data, dict):
            continue

        if "error" in data:
            if message.name == "escalate_issue":
                return f"Support ticket creation failed: {data['error']}."

            if message.name == "request_refund":
                return f"Refund request failed: {data['error']}."

            continue

        if message.name == "request_refund":

            if data.get("eligible") is False:
                return (
                    f"Refund request cannot proceed: "
                    f"{data['reason']}"
                )

        if "eligible" in data and data["eligible"] is None:
            return (
                f"Refund eligibility could not be determined: "
                f"{data['reason']}"
            )

        if "refund_id" in data:
            status = data.get("status")

            if status in ("approved", "rejected"):
                return (
                    f"Refund request #{data['refund_id']} "
                    f"has been {status}. "
                    "No actual payment has been processed."
                )

    return None

def contains_action_claim(response: str) -> bool:

    patterns = [
        r"ticket\b.{0,80}\b(created|recorded|raised)",
        r"refund\b.{0,80}\b(approved|processed|issued)",
        r"issue\b.{0,80}\bescalated"
    ]

    return any(
        re.search(pattern, response, re.IGNORECASE)
        for pattern in patterns
    )

def process_result(result: dict, thread_id: str):

    if result.get("__interrupt__"):
        return {
            "status": "pending_approval",
            "thread_id": thread_id,
            "approval_request": result["__interrupt__"][0].value
        }

    verified_response = get_verified_response(
        result["messages"]
    )

    response = verified_response or result["messages"][-1].content

    if verified_response is None and contains_action_claim(response):
        response = (
            "I cannot verify that the requested action "
            "was completed. Please try again."
        )

    return {
        "status": "completed",
        "thread_id": thread_id,
        "response": response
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

def recover_response(thread_id: str):

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15
    }

    state = graph.get_state(config)

    if not state.next:
        raise ValueError("No incomplete workflow found.")

    if any(task.interrupts for task in state.tasks):
        raise ValueError("Workflow requires human approval.")

    result = graph.invoke(None, config=config)

    return process_result(result, thread_id)


