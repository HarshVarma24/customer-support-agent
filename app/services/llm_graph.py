from typing import TypedDict, Annotated
# pyrefly: ignore[missing-import]
from langchain_ollama import ChatOllama
# pyrefly: ignore[missing-import]
from langchain_core.messages import BaseMessage, HumanMessage
# pyrefly: ignore[missing-import]
from langgraph.graph.message import add_messages
# pyrefly: ignore[missing-import]
from langgraph.graph import StateGraph, START, END

# 1. Define state
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# 2. Configure LLM
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)

# 3. Define LLM node
def chatbot(state: AgentState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 4. Build graph
builder = StateGraph(AgentState)

builder.add_node("chatbot", chatbot)

builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

graph = builder.compile()

# 5. Execute graph
def generate_response(message: str):
    result = graph.invoke({
        "messages": [
            HumanMessage(content=message)
        ]
    })

    return result["messages"][-1].content