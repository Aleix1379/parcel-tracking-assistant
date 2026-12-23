# Parcel Tracking Assistant

A hands-on **study project** where I am learning to build LLM-powered applications: Python and FastAPI, tool calling, RAG, evals, MCP and spec-driven development.

The domain is deliberately small (mock data, one fictional carrier, no real carrier APIs) so the focus stays on the AI engineering and not on integrations. The goal is not a product. The goal is to understand each piece well enough to explain it, defend its trade-offs and show evidence that it works.

## What I'm learning

| Topic | What I'm practising | Status | Where |
| --- | --- | --- | --- |
| Python + FastAPI | Typed service layer, dependency injection, error handling (404 vs 503), pytest | In progress | [apps/backend](apps/backend) |
| Spec-driven development | Write the spec (behavior, failure cases, checks) first, then implement against it | In progress | [docs/specs](docs/specs) |
| React + TypeScript | Package list, detail view, tests | Planned | [apps/frontend](apps/frontend) |
| Tool calling | An agent loop over shipment tools | Planned | |
| Evals | Eval set, graders, every failure becomes a regression case | Planned | |
| MCP | Exposing the same shipment tools through an MCP server | Planned | |
| RAG | Chunking, retrieval, separating retrieval failures from answer failures | Planned | |
| PostgreSQL, notifications | Persisting shipments, detecting issues, deduplicating alerts | Planned | |

Statuses are updated as I go. "Planned" means I have not built it yet.

## Evidence of learning

- [Roadmap and progress tracker](docs/learning/full-stack-ai-study-project.md): the phases, what each one practises and how it is checked.
- [DECISIONS.md](DECISIONS.md): a log of design decisions, failures and trade-offs, with how I measured each one.
- [docs/specs](docs/specs): the specs I write before implementing each phase.
- Evals: results will be added here once the first eval set exists.

## How I work on it

- I write the core pieces myself: the tool-calling loop, retrieval, the eval runner and graders, the MCP tool handlers and the service layer.
- I use Claude as a tutor and reviewer. It explains concepts, gives hints and reviews my code. It writes scaffolding, config and boilerplate.
- When something is delegated, I log it in [DECISIONS.md](DECISIONS.md) and explain it back in my own words.
- I break things on purpose (stale data, tool timeouts, invented delivery dates) to see the failure modes.

## Architecture

Minimal monorepo with a React + TypeScript frontend and a Python + FastAPI backend.

```text
apps/
  frontend/   React application (Vite)
  backend/    FastAPI application
docs/
  learning/   Roadmap and phase guides
  specs/      Specs written before implementing
```

## Running the project

Requires Node.js 22.12 or later in the 22.x series, or Node.js 24 and newer.
Use pnpm 12.4.2 and Python 3.10 or later.

### Setup

From the repository root:

```sh
pnpm install --frozen-lockfile
python3 -m venv apps/backend/.venv
apps/backend/.venv/bin/python -m pip install -r apps/backend/requirements.txt
```

### Development

Run each command in a separate terminal, from the repository root:

```sh
pnpm run dev:frontend
```

```sh
pnpm run dev:backend
```

Open the frontend at the URL printed by Vite (normally http://localhost:5173).
Vite forwards requests under `/api/` to FastAPI on port `8000`, stripping the
`/api` prefix. With both apps running, check the connection through Vite.

```sh
curl --fail http://localhost:5173/api/health
```

The expected response is `{"status":"ok"}`. If Vite prints a different port, use
that port in the command. FastAPI's docs are available at http://127.0.0.1:8000/docs.

### Build

```sh
pnpm run build
```

This type-checks the frontend and writes its production build to `apps/frontend/dist`.
The backend runs directly from Python source.

For production, serve the frontend and API on the same origin. Configure the
hosting platform or reverse proxy to strip `/api` and forward those requests to
FastAPI. The production frontend build does not include the Vite proxy.

### Frontend linting and formatting

Run these commands from the repository root.

| Command | Purpose |
| --- | --- |
| `pnpm run lint` | Check the frontend with Biome, including React Hook rules. |
| `pnpm run format:check` | Check frontend formatting without editing files. |
| `pnpm run format` | Apply the frontend formatting rules. |

### Frontend tests

Run `pnpm test` from the repository root. Vitest runs the frontend tests once.
The app smoke test uses React Testing Library and jsdom to verify that the main
heading renders without starting the backend.
