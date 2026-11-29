# Molecule 3.0

Turn plain text into an interactive knowledge graph.

## What it does

Upload a `.txt` or `.md` file (up to 200 KB). Molecule extracts the facts in it as
**subject → relation → object** triples, saves them as a graph, and draws it in the browser.
Entities that differ only in case or spacing (`Marie Curie`, ` marie curie `) become one node.
Click a node to highlight its relations.

## How it works

1. The file is split into sentences.
2. Sentences are sent to OpenAI in batches of 20, using Structured Outputs with a strict triple schema.
3. Triples are stored in SQLite as nodes and edges.
4. The web page lists saved graphs and renders them with Cytoscape.js.

| Part | Stack |
|---|---|
| `caddy/` | Caddy reverse proxy, the only entry point |
| `backend/` | Python, FastAPI, OpenAI SDK, SQLite |
| `frontend/` | Next.js, React, Cytoscape.js |

Everything runs in Docker Compose. Caddy listens on port 80 and sends `/api/*` to the backend and
everything else to the frontend; neither is reachable directly. The page calls the backend only
through relative `/api` URLs, so the same build works on any host.

## Quick start

Requires Docker and an OpenAI API key.

```sh
cp .env.example .env        # then set OPENAI_API_KEY and OPENAI_MODEL
docker compose up --build -d
```

- App: http://localhost (or the server's address)
- API docs: http://localhost/api/docs

## Commands

| Task | Command |
|---|---|
| Start | `docker compose up --build -d` |
| Stop | `docker compose down` |
| Logs | `docker compose logs -f` |
| Access logs (JSON) | `docker compose logs -f caddy` |
| Backend tests | `docker compose run --rm backend python -m pytest -v` |
| Frontend with live reload (http://localhost:3001, this machine only) | `docker compose --profile dev up backend frontend-dev` |

## API

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | `{"status":"ok"}` |
| POST | `/api/graphs` | Upload a file (form field `file`), returns the new graph |
| GET | `/api/graphs` | List graphs with node and edge counts |
| GET | `/api/graphs/{id}` | Nodes and edges of one graph |
| DELETE | `/api/graphs/{id}` | Delete a graph |

Errors are JSON `{"detail": "..."}`: `400` for invalid files, `404` for unknown graphs, `502` when OpenAI fails.
Request bodies over 1 MB are rejected by Caddy with `413`.

## Configuration

| Variable | Where | Default |
|---|---|---|
| `OPENAI_API_KEY` | `.env` | — (required) |
| `OPENAI_MODEL` | `.env` | `gpt-4o-mini` |
| `DATABASE_PATH` | `docker-compose.yml` | `/data/graphs.db` (Docker volume `graph-data`) |
| `BACKEND_URL` | `docker-compose.yml` | `http://backend:8000` |

## License

[GPL-3.0](LICENSE)
