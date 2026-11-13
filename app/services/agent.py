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
# pyrefly: ignore[missing-import]
from langchain_core.messages import SystemMessage


from app.services.tools import (
    get_order_details,
    search_return_policy
)

#Define tools
@tool
def order_lookup(order_id: str) -> dict:
    """Retrieve order details using the order ID."""
    return get_order_details(order_id)

@tool
def return_policy_lookup(category: str) -> dict:
    """Retrieve the return policy for a product category."""
    return search_return_policy(category)

tools = [order_lookup, return_policy_lookup]

#Define state
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

#Configure LLM
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)

#Define chatbot node
def chatbot(state: AgentState):
    messages = state["messages"]

    if len(messages) == 1:
        messages = [
            SystemMessage(
                content="You are a concise e-commerce customer support assistant. "
                        "Use tools for order details and return policies. "
                        "Never invent business information."
            )
        ] + messages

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
        }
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