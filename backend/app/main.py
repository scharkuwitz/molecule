"""HTTP endpoints. Run: uvicorn app.main:app"""
import logging
import os

from fastapi import APIRouter, FastAPI, HTTPException, UploadFile
from openai import OpenAIError

from . import db, extract

MAX_BYTES = 200 * 1024
ALLOWED = (".txt", ".md")

log = logging.getLogger("kgc")
app = FastAPI(title="KGC backend", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")
api = APIRouter(prefix="/api")


@api.get("/health")
def health():
    return {"status": "ok"}


@api.post("/graphs", status_code=201)
def create_graph(file: UploadFile):
    filename = os.path.basename(file.filename or "")
    if not filename.lower().endswith(ALLOWED):
        raise HTTPException(400, "Only .txt and .md files are accepted.")

    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "File is larger than 200 KB.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(400, "File is not valid UTF-8 text.")

    sentences = extract.split_sentences(text)
    if not sentences:
        raise HTTPException(400, "File contains no sentences.")

    try:
        triples = extract.extract_triples(sentences)
    except OpenAIError as e:
        # Only the error type is logged/returned: OpenAI messages can echo part of the API key.
        log.error("OpenAI request failed: %s", type(e).__name__)
        raise HTTPException(502, f"OpenAI request failed ({type(e).__name__}).")

    return db.get_graph(db.save_graph(filename, triples))


@api.get("/graphs")
def list_graphs():
    return db.list_graphs()


@api.get("/graphs/{graph_id}")
def get_graph(graph_id: int):
    graph = db.get_graph(graph_id)
    if graph is None:
        raise HTTPException(404, "Graph not found.")
    return graph


@api.delete("/graphs/{graph_id}", status_code=204)
def delete_graph(graph_id: int):
    if not db.delete_graph(graph_id):
        raise HTTPException(404, "Graph not found.")


app.include_router(api)
