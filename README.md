# Parcel Tracking Assistant

Minimal monorepo with a React + TypeScript frontend and a Python + FastAPI backend.

```text
apps/
  frontend/   React application (Vite)
  backend/    FastAPI application
```

Requires Node.js 22.12 or later in the 22.x series, or Node.js 24 and newer.
Use pnpm 12.4.2 and Python 3.10 or later.

## Setup

From the repository root:

```sh
pnpm install --frozen-lockfile
python3 -m venv apps/backend/.venv
apps/backend/.venv/bin/python -m pip install -r apps/backend/requirements.txt
```

## Development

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

## Build

```sh
pnpm run build
```

This type-checks the frontend and writes its production build to `apps/frontend/dist`.
The backend runs directly from Python source.

For production, serve the frontend and API on the same origin. Configure the
hosting platform or reverse proxy to strip `/api` and forward those requests to
FastAPI. The production frontend build does not include the Vite proxy.

## Frontend linting and formatting

Run these commands from the repository root.

| Command | Purpose |
| --- | --- |
| `pnpm run lint` | Check the frontend with Biome, including React Hook rules. |
| `pnpm run format:check` | Check frontend formatting without editing files. |
| `pnpm run format` | Apply the frontend formatting rules. |

## Frontend tests

Run `pnpm test` from the repository root. Vitest runs the frontend tests once.
The app smoke test uses React Testing Library and jsdom to verify that the main
heading renders without starting the backend.
