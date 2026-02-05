"""
main.py — Hackathon Agent Scaffold (LangGraph)
================================================
A general-purpose agentic skeleton built on LangGraph.
Fill in the TODOs to wire up your own LLM, tools, and logic.

Run:
    python main.py
"""

from __future__ import annotations

import os
from typing import Annotated, Any, Literal, Optional

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

# If you add a checkpointer for memory (see Section 4), import it here:
# from langgraph.checkpoint.memory import MemorySaver            # in-memory
# from langgraph.checkpoint.sqlite import SqliteSaver            # persistent

load_dotenv()

# ── 1. LLM SETUP ──────────────────────────────────────────────────────────────

# TODO: Choose your LLM provider and model.
# Examples (uncomment ONE):
#
# --- Google Gemini ---
# from langchain_google_genai import ChatGoogleGenerativeAI
# llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.2)
#
# --- OpenAI ---
# from langchain_openai import ChatOpenAI
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
#
# --- Anthropic ---
# from langchain_anthropic import ChatAnthropic
# llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0.2)
#
# --- Local / Ollama ---
# from langchain_ollama import ChatOllama
# llm = ChatOllama(model="llama3")

llm = None  # <-- replace with your initialised LLM
assert llm is not None, "⚠️  Set up your LLM above before running!"


# ── 2. TOOLS ──────────────────────────────────────────────────────────────────

# Import your tools from the tools/ package.
# See tools/example_tool.py for the expected format.
#
# from tools.example_tool import example_tool

# TODO: Import and list all tools your agent can use.
tools: list = [
    # example_tool,
]

# Bind tools to the LLM so it can request tool calls.
llm_with_tools = llm.bind_tools(tools) if tools else llm


# ── 3. STATE ──────────────────────────────────────────────────────────────────

from typing import TypedDict


class AgentState(TypedDict):
    """Shared state that flows through every node in the graph.

    `messages` uses the built-in `add_messages` reducer so that each
    node can *append* messages rather than overwrite the full list.
    """

    messages: Annotated[list, add_messages]

    # TODO: Add any custom state fields your agent needs.
    # Examples:
    #   query_type:     Optional[str]     # "rag" | "tools" | "chat"
    #   retrieved_docs: Optional[list[str]]
    #   user_intent:    Optional[str]
    #   loop_count:     int               # safety counter for max iterations


# ── 4. MEMORY / CHECKPOINTER ─────────────────────────────────────────────────

# A checkpointer gives your agent conversational memory across turns.
# Without one, every invocation is stateless.

# TODO: Enable a checkpointer (uncomment one):
# checkpointer = MemorySaver()                                   # volatile
# checkpointer = SqliteSaver.from_conn_string("agent_memory.db") # persistent

checkpointer = None  # <-- no memory by default


# ── 5. SYSTEM PROMPT ──────────────────────────────────────────────────────────

# TODO: Write a system prompt that describes your agent's persona and rules.
SYSTEM_PROMPT = """You are a helpful assistant built for [HACKATHON PROJECT NAME].

Your capabilities:
- ...

Rules:
- ...
"""


# ── 6. NODE DEFINITIONS ──────────────────────────────────────────────────────

def agent_node(state: AgentState) -> dict:
    """Core LLM node — calls the model (with tool bindings) and returns its response."""
    system_msg = SystemMessage(content=SYSTEM_PROMPT)
    response = llm_with_tools.invoke([system_msg] + state["messages"])
    return {"messages": [response]}


# TODO: Add domain-specific nodes.  Some ideas:
#
# def router_node(state: AgentState) -> dict:
#     """Classify the user's intent and write it into state['query_type']."""
#     ...
#
# def rag_retrieval_node(state: AgentState) -> dict:
#     """Retrieve relevant docs from a vector store and store in state['retrieved_docs']."""
#     ...
#
# def response_synthesiser_node(state: AgentState) -> dict:
#     """Take retrieved docs + original query and produce a final answer."""
#     ...
#
# def guardrail_node(state: AgentState) -> dict:
#     """Check the LLM output for safety / compliance before returning."""
#     ...


# ── 7. ROUTING FUNCTIONS ─────────────────────────────────────────────────────

def should_use_tools(state: AgentState) -> Literal["tools", "__end__"]:
    """Built-in routing: if the last LLM message contains tool_calls → run tools.
    Otherwise, finish."""
    return tools_condition(state)


# TODO: Add custom routers if your graph has branching logic.
#
# def route_by_intent(state: AgentState) -> Literal["rag", "tools", "chat"]:
#     return state["query_type"]


# ── 8. GRAPH CONSTRUCTION ────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Assemble the LangGraph workflow.

    Default topology (the standard ReAct tool-loop):

        START ─→ agent ──(tool calls?)──→ tools ─→ agent ─→ …
                    │                                   │
                    └──────── (no tool calls) ──────────┘──→ END
    """
    workflow = StateGraph(AgentState)

    # -- nodes --
    workflow.add_node("agent", agent_node)

    if tools:
        workflow.add_node("tools", ToolNode(tools))

    # TODO: Register additional nodes here.
    # workflow.add_node("router",    router_node)
    # workflow.add_node("retriever", rag_retrieval_node)
    # workflow.add_node("responder", response_synthesiser_node)

    # -- edges --
    workflow.add_edge(START, "agent")

    if tools:
        workflow.add_conditional_edges("agent", should_use_tools, {
            "tools": "tools",
            "__end__": END,
        })
        workflow.add_edge("tools", "agent")  # loop back after tool execution
    else:
        workflow.add_edge("agent", END)

    # TODO: Wire up custom edges / conditional routing.
    # Example with a router node:
    #   workflow.add_edge(START, "router")
    #   workflow.add_conditional_edges("router", route_by_intent, {
    #       "rag":   "retriever",
    #       "tools": "agent",
    #       "chat":  "agent",
    #   })
    #   workflow.add_edge("retriever", "responder")
    #   workflow.add_edge("responder", END)

    return workflow


# ── 9. COMPILE & RUN ──────────────────────────────────────────────────────────

def main():
    workflow = build_graph()

    compile_kwargs: dict[str, Any] = {}
    if checkpointer:
        compile_kwargs["checkpointer"] = checkpointer

    app = workflow.compile(**compile_kwargs)

    # Print the graph (requires graphviz / mermaid; safe to skip).
    try:
        app.get_graph().print_ascii()
    except Exception:
        print("(graph visualisation skipped — install pygraphviz for ASCII art)")

    # ── simple chat loop ──────────────────────────────────────────────────
    print("\n🤖 Agent is running. Type 'quit' to exit.\n")

    # If using memory, every conversation needs a unique thread_id.
    config = {"configurable": {"thread_id": "hackathon-demo"}} if checkpointer else {}

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"quit", "exit", "q"}:
            print("Goodbye! 👋")
            break
        if not user_input:
            continue

        result = app.invoke(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
        )

        ai_msg = result["messages"][-1]
        print(f"Agent: {ai_msg.content}\n")


if __name__ == "__main__":
    main()
