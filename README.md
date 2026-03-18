# NGX Agentic Chatbot

Monorepo for an NGX stock assistant with:
- a FastAPI + LangGraph backend (agent, tools, HITL approvals)
- a Nuxt 3 frontend (chat UI, stock ticker, approval modal)

This README is the project entry point. For full implementation details, use the service-specific READMEs:
- Backend docs: [backend/README.md](backend/README.md)
- Frontend docs: [frontend/README.md](frontend/README.md)

---

## Repository Structure

```text
NGX-Agentic-Chatbot/
├── backend/   # FastAPI + LangGraph API
└── frontend/  # Nuxt 3 client app
```

---

## Quick Start (Run Both)

### 1) Start the backend

```bash
cd backend
# follow environment setup in backend/README.md
```

Then run it on `http://localhost:8000`.

### 2) Start the frontend

Open a second terminal:

```bash
cd frontend
# follow environment setup in frontend/README.md
```

Then run it on `http://localhost:3000`.

---

## Service Docs

### Backend

The backend README covers:
- environment variables and Python setup
- LangGraph agent flow and Human-in-the-Loop approval flow
- API endpoints (`/api/chat`, `/api/approve`, `/api/stocks`)

Read: [backend/README.md](backend/README.md)

### Frontend

The frontend README covers:
- Nuxt setup and runtime configuration
- UI component roles and composables
- backend API integration points

Read: [frontend/README.md](frontend/README.md)

---

## Integration Notes

- Frontend expects backend API at `http://localhost:8000` by default.
- Configure the frontend API base with `NUXT_PUBLIC_API_BASE` when needed.
- Start backend first, then frontend, to ensure chat and stock endpoints are available.
