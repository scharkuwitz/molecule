"""SQLite storage for graphs, nodes and edges."""
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS graphs (
    id INTEGER PRIMARY KEY,
    filename TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS nodes (
    id INTEGER PRIMARY KEY,
    graph_id INTEGER NOT NULL REFERENCES graphs(id) ON DELETE CASCADE,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS edges (
    id INTEGER PRIMARY KEY,
    graph_id INTEGER NOT NULL REFERENCES graphs(id) ON DELETE CASCADE,
    source INTEGER NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    target INTEGER NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    relation TEXT NOT NULL
);
"""


def connect() -> sqlite3.Connection:
    path = os.environ.get("DATABASE_PATH", "./data/graphs.db")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def clean(text: str) -> str:
    """Trim and collapse spaces: '  Marie   Curie ' -> 'Marie Curie'."""
    return " ".join(text.split())


def save_graph(filename: str, triples) -> int:
    with closing(connect()) as conn, conn:
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        graph_id = conn.execute(
            "INSERT INTO graphs (filename, created_at) VALUES (?, ?)", (filename, created_at)
        ).lastrowid

        node_ids = {}  # lowercase name -> node id, so 'Paris' and 'paris' merge

        def node_id(name: str) -> int:
            key = name.lower()
            if key not in node_ids:
                node_ids[key] = conn.execute(
                    "INSERT INTO nodes (graph_id, name) VALUES (?, ?)", (graph_id, name)
                ).lastrowid
            return node_ids[key]

        seen = set()
        for t in triples:
            subject, relation, obj = clean(t.subject), clean(t.relation), clean(t.object)
            if not (subject and relation and obj):
                continue
            edge = (node_id(subject), relation.lower(), node_id(obj))
            if edge in seen:
                continue
            seen.add(edge)
            conn.execute(
                "INSERT INTO edges (graph_id, source, target, relation) VALUES (?, ?, ?, ?)",
                (graph_id, edge[0], edge[2], relation),
            )
        return graph_id


def list_graphs() -> list[dict]:
    with closing(connect()) as conn:
        rows = conn.execute(
            """
            SELECT g.id, g.filename, g.created_at,
                   (SELECT COUNT(*) FROM nodes WHERE graph_id = g.id) AS node_count,
                   (SELECT COUNT(*) FROM edges WHERE graph_id = g.id) AS edge_count
            FROM graphs g ORDER BY g.id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_graph(graph_id: int) -> dict | None:
    with closing(connect()) as conn:
        graph = conn.execute("SELECT * FROM graphs WHERE id = ?", (graph_id,)).fetchone()
        if graph is None:
            return None
        nodes = conn.execute("SELECT id, name FROM nodes WHERE graph_id = ?", (graph_id,))
        edges = conn.execute(
            "SELECT id, source, target, relation FROM edges WHERE graph_id = ?", (graph_id,)
        )
        return {
            **dict(graph),
            "nodes": [dict(r) for r in nodes.fetchall()],
            "edges": [dict(r) for r in edges.fetchall()],
        }


def delete_graph(graph_id: int) -> bool:
    with closing(connect()) as conn, conn:
        return conn.execute("DELETE FROM graphs WHERE id = ?", (graph_id,)).rowcount > 0
