# Parcel Tracking Assistant

Minimal monorepo with a React + TypeScript frontend and a Python + FastAPI backend.

```text
apps/
  frontend/   React application (Vite)
  backend/    FastAPI application
```

Requires Node.js 22.12+, pnpm 12.4.2, and Python 3.10+.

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
The backend health endpoint is http://127.0.0.1:8000/health and its API documentation is at http://127.0.0.1:8000/docs.

## Build

```sh
pnpm run build
```

This type-checks the frontend and writes its production build to `apps/frontend/dist`.
The backend runs directly from Python source.

The frontend and backend are independent placeholders. Application features and API integration will be added later.
