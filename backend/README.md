# NGX Stock Trading Agent — Backend

FastAPI + LangGraph backend for the NGX Stock Trading Agent. Exposes a conversational REST API powered by a stateful LangGraph agent that can query live Nigerian Stock Exchange (NGX) prices via `yfinance` and process buy orders with Human-in-the-Loop (HITL) approval.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **FastAPI** | Async REST API framework |
| **LangGraph** | Stateful agent graph with `interrupt()` for HITL |
| **LangChain** | LLM orchestration + tool binding |
| **Gemini 2.0 Flash** | Default LLM via `google-generativeai` |
| **yfinance** | Live NGX stock prices (Yahoo Finance `.LG` suffix) |
| **MemorySaver** | In-memory conversation checkpointing |

---

## Project Structure

```
backend/
├── main.py          # FastAPI app — routes & Pydantic schemas
├── agent.py         # LangGraph graph, HITL helpers (run_turn / resume_turn)
├── tools.py         # LangChain tools for NGX stock data
├── requirements.txt
└── .env.example
```

---

## Setup

### Prerequisites

- Python 3.10+
- A Google Gemini API key — get one free at [aistudio.google.com](https://aistudio.google.com)

### Install & Run

Two options — **uv** (recommended, faster) or **pip**.

#### Option A — uv

[uv](https://docs.astral.sh/uv/) is a fast Rust-based Python package manager that handles virtual environments automatically.

```bash
# Install uv (once, globally)
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# From the backend/ directory — creates .venv and installs all deps in one step
uv venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
uv pip install -r requirements.txt

cp .env.example .env
# Edit .env and fill in GOOGLE_API_KEY

uv run uvicorn main:app --reload --port 8000
```

#### Option B — pip

```bash
# From the backend/ directory
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install -r requirements.txt

cp .env.example .env
# Edit .env and fill in GOOGLE_API_KEY

uvicorn main:app --reload --port 8000
```

Interactive API docs: **http://localhost:8000/docs**

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | ✅ | Google Gemini API key |
| `LANGSMITH_API_KEY` | Optional | Enable LangSmith tracing |
| `LANGSMITH_TRACING` | Optional | `true` to activate tracing |
| `LANGSMITH_PROJECT` | Optional | LangSmith project name |
| `LLM_MODEL` | Optional | Override model (default: `google_genai:gemini-2.0-flash`) |

---

## API Reference

### `POST /api/chat`

Start or continue a conversation. Omit `thread_id` to start a new one.

**Request**
```json
{
  "message": "What is the current price of DANGCEM?",
  "thread_id": null
}
```

**Response — normal reply**
```json
{
  "type": "message",
  "thread_id": "abc-123",
  "content": "Dangote Cement (DANGCEM) is currently trading at ₦750.00."
}
```

**Response — HITL buy-order approval needed**
```json
{
  "type": "interrupt",
  "thread_id": "abc-123",
  "question": "Approve buying 10 shares of DANGCEM at ₦750.00 each — total ₦7,500.00?",
  "meta": {
    "symbol": "DANGCEM",
    "quantity": 10,
    "price_per_share": 750.0,
    "total": 7500.0
  }
}
```

---

### `POST /api/approve`

Resume a paused conversation after a HITL interrupt.

**Request**
```json
{
  "thread_id": "abc-123",
  "decision": "yes"
}
```

`decision` must be `"yes"` (execute order) or `"no"` (cancel).

**Response** — same shape as `/api/chat`.

---

### `GET /api/stocks`

List all 15 supported NGX stocks with live prices.

**Response**
```json
[
  { "symbol": "DANGCEM", "name": "Dangote Cement", "price": 750.0, "currency": "NGN" },
  { "symbol": "GTCO",    "name": "Guaranty Trust Holding", "price": 58.5, "currency": "NGN" }
]
```

---

### `GET /api/stocks/{symbol}`

Single stock price lookup.

```
GET /api/stocks/ZENITHBANK
```

Returns `404` if the symbol is not in the supported list.

---

## Agent Tools

Defined in [tools.py](tools.py) and registered in [agent.py](agent.py).

| Tool | Description |
|------|-------------|
| `get_ngx_stock_price(symbol)` | Latest ₦ price for one NGX ticker via yfinance |
| `list_ngx_stocks()` | All supported tickers and company names |
| `get_multiple_ngx_prices(symbols)` | Batch price lookup |
| `buy_ngx_stocks(symbol, quantity, price_per_share)` | Initiates `interrupt()` for HITL approval, then executes or cancels the order |

### How `interrupt()` works

When the agent calls `buy_ngx_stocks`, LangGraph suspends the graph and the API serialises the interrupt payload as an `"interrupt"` response. The conversation thread remains checkpointed in memory. Calling `POST /api/approve` with the same `thread_id` resumes exactly where it left off.

---

## Supported NGX Stocks

| Symbol | Company |
|--------|---------|
| DANGCEM | Dangote Cement |
| GTCO | Guaranty Trust Holding |
| ZENITHBANK | Zenith Bank |
| MTNN | MTN Nigeria |
| AIRTELAFRI | Airtel Africa |
| BUACEMENT | BUA Cement |
| ACCESSCORP | Access Holdings |
| UBA | United Bank for Africa |
| FBNH | FBN Holdings |
| SEPLAT | Seplat Energy |
| NB | Nigerian Breweries |
| NESTLE | Nestle Nigeria |
| WAPCO | Lafarge Africa |
| STANBIC | Stanbic IBTC Holdings |
| FIDELITYBK | Fidelity Bank |

> Prices are fetched with the Yahoo Finance `.LG` (Lagos) suffix, e.g. `DANGCEM.LG`.
