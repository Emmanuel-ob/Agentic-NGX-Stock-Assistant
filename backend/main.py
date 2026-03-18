"""
FastAPI entry-point for the NGX stock-trading LangGraph agent.

Routes
------
POST /api/chat          – Send user message; returns agent reply or interrupt
POST /api/approve       – Resume a paused (HITL) graph
GET  /api/stocks        – List all supported NGX stocks with live prices
GET  /api/stocks/{sym}  – Get live price for a single stock
"""

from __future__ import annotations

import uuid
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent import resume_turn, run_turn
from tools import NGX_STOCKS, _fetch_price

# ─────────────────────────────────────────────
# App setup
# ─────────────────────────────────────────────

app = FastAPI(
    title="NGX Stock Trading Agent",
    description="LangGraph-powered agentic assistant for Nigerian Stock Exchange (NGX) stocks.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# Request / Response schemas
# ─────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., description="User message to the agent")
    thread_id: str | None = Field(
        default=None,
        description="Conversation thread ID.  Omit to start a new conversation.",
    )


class ApproveRequest(BaseModel):
    thread_id: str = Field(..., description="Thread ID of the paused conversation")
    decision: Literal["yes", "no"] = Field(..., description="User approval decision")


class MessageResponse(BaseModel):
    type: Literal["message"] = "message"
    thread_id: str
    content: str


class InterruptResponse(BaseModel):
    type: Literal["interrupt"] = "interrupt"
    thread_id: str
    question: str
    meta: dict = Field(default_factory=dict)


class StockPrice(BaseModel):
    symbol: str
    name: str
    price: float | None
    currency: str = "NGN"
    error: str | None = None


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/", summary="Health check")
def root():
    return {"status": "ok", "service": "NGX Stock Trading Agent"}


@app.post(
    "/api/chat",
    response_model=MessageResponse | InterruptResponse,
    summary="Send a message to the stock-trading agent",
)
def chat(req: ChatRequest):
    thread_id = req.thread_id or str(uuid.uuid4())
    result = run_turn(thread_id, req.message)

    if result["type"] == "interrupt":
        return InterruptResponse(
            thread_id=thread_id,
            question=result["question"],
            meta=result.get("meta", {}),
        )

    return MessageResponse(thread_id=thread_id, content=result["content"])


@app.post(
    "/api/approve",
    response_model=MessageResponse | InterruptResponse,
    summary="Approve or decline a pending buy order",
)
def approve(req: ApproveRequest):
    result = resume_turn(req.thread_id, req.decision)

    if result["type"] == "interrupt":
        return InterruptResponse(
            thread_id=req.thread_id,
            question=result["question"],
            meta=result.get("meta", {}),
        )

    return MessageResponse(thread_id=req.thread_id, content=result["content"])


@app.get(
    "/api/stocks",
    response_model=list[StockPrice],
    summary="List all supported NGX stocks with live prices",
)
def list_stocks():
    results = []
    for symbol in NGX_STOCKS:
        data = _fetch_price(symbol)
        results.append(StockPrice(**data))
    return results


@app.get(
    "/api/stocks/{symbol}",
    response_model=StockPrice,
    summary="Get live price for a single NGX stock",
)
def get_stock(symbol: str):
    symbol_upper = symbol.upper()
    if symbol_upper not in NGX_STOCKS:
        raise HTTPException(
            status_code=404,
            detail=f"Symbol '{symbol_upper}' not found. Use GET /api/stocks to see supported tickers.",
        )
    data = _fetch_price(symbol_upper)
    return StockPrice(**data)
