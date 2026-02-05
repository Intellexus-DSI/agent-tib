"""
tools/example_tool.py — Tool Template
======================================
Copy this file to create new tools for your agent.
Each tool is a plain Python function decorated with @tool.

LangGraph's ToolNode will automatically:
  1. Match the function name to the tool_call the LLM emits.
  2. Pass the arguments the LLM chose.
  3. Return the result as a ToolMessage back into state["messages"].

Guidelines:
  - The **docstring is critical** — the LLM reads it to decide when to call the tool.
  - Use clear type hints for every parameter.
  - Return a *string* (or something easily serialisable).
  - Handle errors gracefully; don't let exceptions crash the graph.
"""

from langchain_core.tools import tool


# ┌──────────────────────────────────────────────┐
# │  TEMPLATE — copy & modify for your own tool  │
# └──────────────────────────────────────────────┘

@tool
def example_tool(query: str) -> str:
    """Short one-line description of what this tool does.

    Use this tool when <describe the situations where the LLM should pick it>.
    Examples of user queries that should trigger this tool:
      - "..."
      - "..."

    Args:
        query: Describe the expected input.

    Returns:
        A string with the tool's result.
    """
    # TODO: implement your logic here
    try:
        result = f"echo: {query}"
        return result
    except Exception as e:
        return f"Error running example_tool: {e}"




# ── API call (generic pattern) ────────────────────────────────────────────────
#
# import requests
#
# @tool
# def call_external_api(endpoint: str, params: str) -> str:
#     """Call an external REST API.
#
#     Use when the user needs live data from a third-party service.
#
#     Args:
#         endpoint: The API URL to call.
#         params: JSON-encoded query parameters.
#     """
#     import json
#     try:
#         resp = requests.get(endpoint, params=json.loads(params), timeout=10)
#         resp.raise_for_status()
#         return resp.text[:2000]
#     except Exception as e:
#         return f"API error: {e}"
