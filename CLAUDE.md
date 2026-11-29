# CLAUDE.md

## Project summary

A sentence-to-knowledge-graph web app: the user types a sentence, OpenAI extracts entities and relations, and the app stores and draws them as a graph. Stack: FastAPI backend (owns SQLite and all OpenAI calls), Next.js frontend only (UI, talks to the backend over HTTP, never touches the DB or OpenAI directly). Deployed with Docker Compose to the user's home server at 192.168.0.89.

## Standing rules

### 1. The user is a novice
- Before coding any task, explain the plan in plain language.
- Define each new concept in 1-2 sentences the first time it appears.
- Be straight to the point. No filler.

### 2. After each run, report the state change
- One line per file changed (created / modified / deleted, and why).

### 3. Keep code simple
- Prefer small, readable code over clever code.
- Prefer few dependencies. Justify any new one in a sentence before adding it.

### 4. Docker only, no OS dependence
- Everything runs in Docker containers. Nothing may depend on the user's OS (Windows) or on tools installed on it.
- Build, run, test, and install commands go through `docker` / `docker compose`, never bare `npm`, `node`, `python`, `pip`, etc. on the host.
- Two services in one `docker-compose.yml`: `backend` (FastAPI) and `frontend` (Next.js). The SQLite file lives in a Docker volume owned by `backend`.
- The frontend calls the backend only with relative URLs starting with `/api` (e.g. `fetch("/api/graphs")`). Never hardcode localhost, a port or an IP in frontend code. Next.js rewrites in `next.config.mjs` forward `/api` to `BACKEND_URL`.
- Load no fonts, scripts or styles from external CDNs. Next.js telemetry stays disabled.
- Use LF line endings in every file. Keep a `.gitattributes` with `* text=auto eol=lf` and an `.editorconfig` with `end_of_line = lf`.
- Deployment target is Docker Compose on 192.168.0.89. Do not hardcode host paths from the dev machine.

### 5. Verification: show the exact command
- When verifying anything, give the exact command so the user can run it themselves.
- Keep the system modular. Each module (e.g. OpenAI extraction, SQLite storage, API route, UI) must be verifiable on its own by a command, or through another module, so the user can see what that module does and any side effects (files written, rows inserted, network calls).
- State the expected output next to each command, and name any side effects (e.g. "adds one row to `nodes`").
