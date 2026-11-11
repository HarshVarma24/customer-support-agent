from typing import TypedDict, Annotated

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.services.tools import (
    get_order_details,
    search_return_policy
)

# Define tools
@tool
def order_lookup(order_id: str) -> dict:
    """Get order details using the customer's order ID."""
    return get_order_details(order_id)

@tool
def return_policy_lookup(category: str) -> dict:
    """Search the return policy for a product category."""
    return search_return_policy(category)

tools = [order_lookup, return_policy_lookup]


#Define the agent's state
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


#Configure the LLM
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)

#Define the LLM node
def chatbot(state: AgentState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

#Build the graph
builder = StateGraph(AgentState)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")

builder.add_conditional_edges(
    "chatbot",
    tools_condition
)

builder.add_edge("tools", "chatbot")

graph = builder.compile()


#Function called by FastAPI
def generate_response(message: str):
    result = graph.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    return result["messages"][-1].content

