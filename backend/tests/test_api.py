"""API tests. OpenAI is replaced by a fake function, so no network calls happen."""
import pytest
from fastapi.testclient import TestClient
from openai import OpenAIError

from app import extract
from app.extract import Extraction, Triple
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))  # throwaway DB per test
    return TestClient(app)


def upload(client, name, content):
    return client.post("/api/graphs", files={"file": (name, content)})


def test_upload_batches_merges_and_crud(client, monkeypatch):
    batch_sizes = []
    replies = iter([
        Extraction(triples=[Triple(subject="Marie Curie", relation="discovered", object="polonium")]),
        Extraction(triples=[Triple(subject="  marie   curie ", relation="discovered", object="Radium")]),
    ])

    def fake_openai(batch):
        batch_sizes.append(len(batch))
        return next(replies)

    monkeypatch.setattr(extract, "call_openai", fake_openai)
    assert client.get("/api/health").json() == {"status": "ok"}

    text = " ".join(f"Fact number {i}." for i in range(25)).encode()
    resp = upload(client, "notes.txt", text)
    assert resp.status_code == 201
    graph = resp.json()

    assert batch_sizes == [20, 5]  # 25 sentences -> 2 batches
    assert sorted(n["name"] for n in graph["nodes"]) == ["Marie Curie", "Radium", "polonium"]
    assert len(graph["edges"]) == 2

    [summary] = client.get("/api/graphs").json()
    assert summary["filename"] == "notes.txt"
    assert (summary["node_count"], summary["edge_count"]) == (3, 2)

    assert client.get(f"/api/graphs/{graph['id']}").json() == graph
    assert client.delete(f"/api/graphs/{graph['id']}").status_code == 204
    assert client.get(f"/api/graphs/{graph['id']}").status_code == 404


def test_bad_files_return_400(client):
    assert upload(client, "doc.pdf", b"Hello.").status_code == 400
    assert upload(client, "big.txt", b"a" * (200 * 1024 + 1)).status_code == 400
    assert upload(client, "bin.txt", b"\xff\xfe\x00bad").status_code == 400
    assert upload(client, "empty.md", b"   \n  ").status_code == 400


def test_openai_failure_returns_502_without_key(client, monkeypatch, caplog):
    secret = "sk-test-SECRET-123"
    monkeypatch.setenv("OPENAI_API_KEY", secret)

    def failing_openai(batch):
        raise OpenAIError(f"Incorrect API key provided: {secret}")

    monkeypatch.setattr(extract, "call_openai", failing_openai)
    resp = upload(client, "notes.md", b"Paris is in France.")

    assert resp.status_code == 502
    assert "detail" in resp.json()
    assert secret not in resp.text
    assert secret not in caplog.text
