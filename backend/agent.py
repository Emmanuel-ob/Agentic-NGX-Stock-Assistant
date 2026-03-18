"""
LangGraph agent with Human-in-the-Loop (HITL) support.
The graph manages Nigerian stock queries and buy-order approvals.
"""

from __future__ import annotations

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt
from typing_extensions import TypedDict

from tools import get_multiple_ngx_prices, get_ngx_stock_price, list_ngx_stocks

load_dotenv()

# ─────────────────────────────────────────────
# State
# ─────────────────────────────────────────────

class State(TypedDict):
    messages: Annotated[list, add_messages]


# ─────────────────────────────────────────────
# Buy-stocks tool (requires HITL interrupt)
# ─────────────────────────────────────────────

@tool
def buy_ngx_stocks(symbol: str, quantity: int, price_per_share: float) -> str:
    """
    Purchase NGX stocks after obtaining human approval.

    This tool will pause and ask the user for confirmation before
    executing the order.  The total cost is expressed in Nigerian Naira (₦).

    Args:
        symbol: NGX ticker, e.g. DANGCEM.
        quantity: Number of shares to buy.
        price_per_share: Price per share in ₦ (use get_ngx_stock_price first).
    """
    total = quantity * price_per_share
    decision: str = interrupt(
        {
            "question": (
                f"Approve buying {quantity} shares of {symbol} "
                f"at ₦{price_per_share:,.2f} each — "
                f"total ₦{total:,.2f}?"
            ),
            "symbol": symbol,
            "quantity": quantity,
            "price_per_share": price_per_share,
            "total": total,
        }
    )

    if str(decision).strip().lower() == "yes":
        return (
            f"✅ Order executed: bought {quantity} shares of {symbol} "
            f"at ₦{price_per_share:,.2f} each for a total of ₦{total:,.2f}."
        )
    return f"❌ Order declined: purchase of {quantity} shares of {symbol} was cancelled."


# ─────────────────────────────────────────────
# Graph construction
# ─────────────────────────────────────────────

TOOLS = [get_ngx_stock_price, list_ngx_stocks, get_multiple_ngx_prices, buy_ngx_stocks]

_llm = init_chat_model(os.getenv("LLM_MODEL", "google_genai:gemini-2.0-flash"))
_llm_with_tools = _llm.bind_tools(TOOLS)

memory = MemorySaver()


def chatbot_node(state: State) -> dict:
    msg = _llm_with_tools.invoke(state["messages"])
    return {"messages": [msg]}


def _build_graph() -> StateGraph:
    builder = StateGraph(State)
    builder.add_node("chatbot", chatbot_node)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "chatbot")
    builder.add_conditional_edges("chatbot", tools_condition)
    builder.add_edge("tools", "chatbot")
    builder.add_edge("chatbot", END)
    return builder.compile(checkpointer=memory)


# Single compiled graph instance shared across all requests
graph = _build_graph()


# ─────────────────────────────────────────────
# Helper: run one turn, detect interrupts
# ─────────────────────────────────────────────

def run_turn(thread_id: str, message: str) -> dict:
    """
    Send a user message and run the graph until it completes or hits an interrupt.

    Returns:
        {
          "type": "message",   # normal completion
          "content": str
        }
        or
        {
          "type": "interrupt",   # HITL pause
          "question": str,
          "meta": dict           # extra info for the UI
        }
    """
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=config,
    )
    return _parse_state(state)


def resume_turn(thread_id: str, decision: str) -> dict:
    """
    Resume a paused graph after a HITL decision.

    Args:
        thread_id: The conversation thread to resume.
        decision: "yes" or "no".

    Returns: same shape as run_turn.
    """
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.invoke(Command(resume=decision), config=config)
    return _parse_state(state)


def _parse_state(state: dict) -> dict:
    interrupt_info = state.get("__interrupt__")
    if interrupt_info:
        # interrupt_info is a tuple of Interrupt objects
        payload = interrupt_info[0].value if hasattr(interrupt_info[0], "value") else interrupt_info[0]
        if isinstance(payload, dict):
            question = payload.get("question", str(payload))
            meta = {k: v for k, v in payload.items() if k != "question"}
        else:
            question = str(payload)
            meta = {}
        return {"type": "interrupt", "question": question, "meta": meta}

    last_msg = state["messages"][-1]
    content = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
    return {"type": "message", "content": content}
