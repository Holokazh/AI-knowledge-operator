# AI Knowledge Operator

A production-oriented AI system combining **LLM integration**, **RAG (Retrieval-Augmented Generation)**, **AI Agents with reasoning loops**, and **Model Context Protocol (MCP)** orchestration — built with modern Python practices and a clean, modular architecture.

> **Purpose:** Demonstrate end-to-end design skills across LLM engineering, vector search, agent orchestration, and tool integration in a single cohesive system.

---

## Architecture Overview

```
┌─────────────┐     ┌──────────┐     ┌─────────────┐
│  FastAPI    │────▶│ Agents   │────▶│  LLM Client │
│  (HTTP API) │     │ Planner  │     │  (abstracted)│
└─────────────┘     │ Executor │     └─────────────┘
                    └────┬─────┘            ▲
                         │                  │ context injection
                    ┌────▼─────┐     ┌─────┴─────┐
                    │  Tools   │     │  RAG      │
                    │  (MCP)   │     │  Pipeline │
                    └──────────┘     └───────────┘
```

| Layer | Responsibility |
|---|---|
| **API** | HTTP surface, request validation, response contracts |
| **Agents** | Reasoning loops: plan → act → observe |
| **RAG** | Document ingestion → embedding → semantic search → context |
| **Tools / MCP** | Standardised tool interfaces exposed to agents |
| **LLM Client** | Abstraction over the language model provider |

---

## Tech Stack

| Tool | Role |
|---|---|
| **Python 3.11+** | Runtime |
| **FastAPI** | Async HTTP framework |
| **Poetry** | Dependency management |
| **Ruff + Black** | Linting & formatting |
| **mypy** | Static type checking |
| **pytest + httpx** | Test suite |

---

## Getting Started

### Prerequisites

- Python 3.11+
- [Poetry](https://python-poetry.org/) installed

### Setup & Run

```bash
# 1. Install dependencies
poetry install

# 2. Start the dev server
poetry run uvicorn ai_knowledge_operator.main:app --reload

# 3. Health check
curl http://localhost:8000/health
# → {"status":"ok","version":"0.1.0"}
```

### Run Tests

```bash
poetry run pytest
```

### Lint & Format

```bash
poetry run ruff check src/
poetry run black --check src/
poetry run mypy src/
```

---

## Project Roadmap

| Step | What | Status |
|---|---|---|
| 1 | Industrial project initialisation | ✅ Done |
| 2 | Configuration & environment management | ⬜ Next |
| 3 | LLM integration | ⬜ Planned |
| 4 | RAG pipeline | ⬜ Planned |
| 5 | AI Agent architecture | ⬜ Planned |
| 6 | MCP tool integration | ⬜ Planned |
| 7 | Orchestration layer | ⬜ Planned |
| 8 | Quality, tests & observability | ⬜ Planned |
| 9 | Portfolio finalisation | ⬜ Planned |

---

## Design Principles

- **Modularity** — each layer is independently testable and replaceable.
- **Explainability** — agent decisions are logged and traceable.
- **Type safety** — strict mypy across the entire `src/` tree.
- **No shortcuts** — no monkey-patching, no global state, no magic.

---

*Built as a portfolio project demonstrating modern AI-system engineering practices (2026).*
