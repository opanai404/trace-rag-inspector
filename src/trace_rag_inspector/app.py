"""FastAPI application for TraceRAG Inspector."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .corpus import DEFAULT_CORPUS_DIR, load_corpus
from .models import DocumentSummary, QueryRequest, QueryResponse
from .provenance import build_graph, build_timeline
from .retrieval import LexicalRetriever
from .synthesis import DISCLOSURE, synthesize_answer

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="TraceRAG Inspector",
    version="0.1.0",
    summary="Transparent local RAG retrieval and citation inspection demo.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@lru_cache(maxsize=1)
def get_index() -> tuple[list[DocumentSummary], list, LexicalRetriever]:
    documents, chunks = load_corpus(DEFAULT_CORPUS_DIR)
    return documents, chunks, LexicalRetriever(chunks)


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health_endpoint() -> dict[str, object]:
    documents, chunks, _ = get_index()
    return {
        "status": "ok",
        "retriever": "deterministic_lexical",
        "documents": len(documents),
        "chunks": len(chunks),
        "disclosure": DISCLOSURE,
    }


@app.get("/api/corpus", response_model=list[DocumentSummary])
def corpus_endpoint() -> list[DocumentSummary]:
    documents, _, _ = get_index()
    return documents


@app.post("/api/query", response_model=QueryResponse)
def query_endpoint(request: QueryRequest) -> QueryResponse:
    _, _, retriever = get_index()
    hits = retriever.search(request.query, top_k=request.top_k)
    answer, citations = synthesize_answer(request.query, hits)
    return QueryResponse(
        query=request.query,
        answer=answer,
        citations=citations,
        retrieval=hits,
        graph=build_graph(request.query, hits),
        timeline=build_timeline(hits),
        disclosure=DISCLOSURE,
    )


def main() -> None:
    uvicorn.run("trace_rag_inspector.app:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
