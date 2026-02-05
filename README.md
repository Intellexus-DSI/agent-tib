# 🤖 Hackathon Agent — LangGraph Starter

A ready-to-hack agent scaffold built on **LangGraph**.
Clone it, pick your LLM, wire up tools, and start building.

---

## Repo structure

```
.
├── main.py               # Agent core — state, nodes, graph, chat loop
├── tools/
│   ├── __init__.py
│   └── example_tool.py   # Tool template + commented real-world examples
├── requirements.txt
├── .env.example           # API-key template (copy → .env)
└── README.md
```

---

## Architecture

The default graph implements the **ReAct tool-loop**:

```
          ┌──────────────────────────────────────────────┐
          │                                              │
START ──→ agent ──(tool calls?)──→ tools ──→ agent ──→ … │
            │                                            │
            └────── (no tool calls) ─────────────────→ END
```

Extend it with routers, RAG retrieval, guardrails — whatever the hackathon needs.
`main.py` has commented-out skeletons for all of those.

---

## Quickstart

```bash
# 1. Clone & enter
git clone <repo-url> && cd <repo>

# 2. Create a virtual env
python -m venv .venv && source .venv/bin/activate

# 3. Install deps
pip install -r requirements.txt

# 4. Set your API key
cp .env.example .env
# edit .env with your key

# 5. Uncomment your LLM in main.py (Section 1)

# 6. Run
python main.py
```

---

## How to add a tool

1. Copy `tools/example_tool.py` → `tools/my_tool.py`
2. Implement your function with the `@tool` decorator
3. Write a clear docstring — **the LLM reads it to decide when to call your tool**
4. Import it in `main.py` and add it to the `tools` list

That's it — LangGraph's `ToolNode` handles execution and message routing automatically.

See `tools/example_tool.py` for detailed examples (calculator, web search, RAG retriever, API calls).

---

## Key TODOs

| Section | File | What to do |
|---|---|---|
| **LLM** | `main.py` § 1 | Uncomment your provider |
| **Tools** | `main.py` § 2 | Import and register tools |
| **State** | `main.py` § 3 | Add custom fields (`query_type`, `retrieved_docs`, …) |
| **Memory** | `main.py` § 4 | Enable a checkpointer for multi-turn conversations |
| **System prompt** | `main.py` § 5 | Describe your agent's persona and rules |
| **Nodes** | `main.py` § 6 | Add router, RAG, guardrail, or any custom nodes |
| **Routing** | `main.py` § 7 | Add conditional edge functions |
| **Graph** | `main.py` § 8 | Wire everything together |

---

## Tech stack

| Layer | Library |
|---|---|
| Agent framework | [LangGraph](https://github.com/langchain-ai/langgraph) |
| LLM abstraction | [LangChain](https://github.com/langchain-ai/langchain) |
| Vector store (optional) | ChromaDB / FAISS |
| Embeddings (optional) | HuggingFace `sentence-transformers` |
| Web search (optional) | DuckDuckGo |

---

## Useful patterns from the course notebook

**Conditional routing** — classify intent, then branch:
```python
workflow.add_conditional_edges("router", route_fn, {
    "rag":   "retriever",
    "tools": "agent",
    "chat":  "agent",
})
```

**Memory** — persist across turns with a checkpointer:
```python
from langgraph.checkpoint.sqlite import SqliteSaver
app = workflow.compile(checkpointer=SqliteSaver.from_conn_string("memory.db"))
app.invoke(input, config={"configurable": {"thread_id": "user-123"}})
```

**Multi-tool agent loop** — tools → agent → tools → … until done:
```python
workflow.add_conditional_edges("agent", tools_condition, {
    "tools": "tools",
    "__end__": END,
})
workflow.add_edge("tools", "agent")
```

---

## Team

| Name | Role |
|---|---|
| | |
| | |
| | |

Happy hacking! 🚀
