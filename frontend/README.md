# NGX Stock Agent — Frontend

Nuxt 3 frontend for the NGX Stock Trading Agent. Provides a real-time chat interface to interact with the LangGraph AI agent, view live Nigerian Stock Exchange (NGX) prices, and approve or decline AI-initiated buy orders through a Human-in-the-Loop (HITL) modal.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **Nuxt 3** | Vue 3 full-stack framework |
| **Tailwind CSS** | Utility-first styling via `@nuxtjs/tailwindcss` |
| **VueUse** | `useIntervalFn` for auto-refreshing stock prices |
| **TypeScript** | Full type safety across composables, components, and API responses |

---

## Project Structure

```
frontend/
├── app.vue                    # Root layout
├── pages/
│   └── index.vue              # Main page (chat + stock sidebar)
├── components/
│   ├── ChatInterface.vue      # AI chat with message bubbles & typing indicator
│   ├── StockTicker.vue        # Live NGX price sidebar with refresh
│   └── ApprovalModal.vue      # HITL buy-order approval popup
├── composables/
│   ├── useChat.ts             # Chat state, API calls, interrupt handling
│   └── useStocks.ts            # Stock fetching + NGN currency formatter
├── types/
│   └── index.ts               # TypeScript interfaces for API responses
├── nuxt.config.ts
├── tailwind.config.js
├── package.json
└── .env.example
```

---

## Setup

### Prerequisites

- Node.js 18+
- Backend API running at `http://localhost:8000` (see `../backend/README.md`)

### Install & Run

```bash
# From the frontend/ directory
cp .env.example .env
npm install
npm run dev
```

App runs at **http://localhost:3000**

### Production Build

```bash
npm run build
npm run preview
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NUXT_PUBLIC_API_BASE` | `http://localhost:8000` | Base URL of the FastAPI backend |

---

## Pages & Components

### `pages/index.vue`

The main page. Renders a two-column layout:
- **Left** — `ChatInterface` for AI conversation
- **Right** — `StockTicker` sidebar showing live NGX prices
- **Overlay** — `ApprovalModal` when a buy order needs human approval

Also shows a live API health indicator in the navbar and polls stock prices every 60 seconds.

---

### `components/ChatInterface.vue`

Full chat UI featuring:
- Message bubbles (user / assistant / system roles)
- Animated typing indicator while the agent is thinking
- Suggestion chips on an empty conversation
- Auto-scrolls to latest message
- Input is disabled when a HITL approval is pending

---

### `components/StockTicker.vue`

Sidebar panel that:
- Fetches all 15 NGX stocks via `GET /api/stocks`
- Displays price in ₦ (Nigerian Naira) with human-readable formatting
- Shows a skeleton loader on first load
- "Refresh" button + "updated X seconds ago" timestamp

---

### `components/ApprovalModal.vue`

A full-screen overlay modal triggered when the agent needs buy-order approval. Displays:
- Trade summary (ticker, quantity, price per share, total cost in ₦)
- **Approve** and **Decline** buttons
- Sends decision via `POST /api/approve`

---

## Composables

### `useChat.ts`

Manages the entire conversation lifecycle:

```ts
const {
  messages,          // ChatMessage[]
  threadId,          // string | null — persisted across turns
  isLoading,         // bool
  pendingInterrupt,  // InterruptResponse | null
  error,
  sendMessage,       // (text: string) => Promise<void>
  approve,           // ("yes" | "no") => Promise<void>
  resetConversation,
} = useChat()
```

### `useStocks.ts`

Fetches and formats NGX stock data:

```ts
const {
  stocks,          // StockPrice[]
  isLoading,
  error,
  lastUpdated,     // Date | null
  fetchStocks,
  fetchSingleStock,
  formatPrice,     // (price: number | null) => string  — e.g. "₦750.00"
} = useStocks()
```

---

## API Integration

The frontend communicates with the FastAPI backend over HTTP. All requests go through the `NUXT_PUBLIC_API_BASE` runtime config value so the backend URL can be changed without rebuilding.

| Endpoint | Method | Used by |
|----------|--------|---------|
| `/api/chat` | POST | `useChat.sendMessage` |
| `/api/approve` | POST | `useChat.approve` |
| `/api/stocks` | GET | `useStocks.fetchStocks` |
| `/api/stocks/{symbol}` | GET | `useStocks.fetchSingleStock` |

See the backend `README.md` for full request/response schemas.
