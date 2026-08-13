# TraceRAG Inspector

TraceRAG Inspector is a working prototype for inspecting local retrieval,
citations, and provenance in a transparent RAG-style workflow. It serves a
polished static dashboard from FastAPI and runs entirely over a bundled,
fictional Markdown corpus.

This repository is intentionally small. It uses deterministic lexical retrieval
instead of embeddings or external model APIs, then assembles a cited demo answer
from the retrieved chunks.

![TraceRAG Inspector preview](assets/preview.svg)

## Demo Disclosure

- The included corpus in `data/corpus/` is fictional demo content.
- Retrieval is heuristic and lexical: exact terms, heading matches, title
  matches, and a small phrase bonus.
- The answer synthesizer is deterministic string assembly. It is not an LLM.
- The project does not claim production retrieval quality, benchmark results,
  customer adoption, or legal/business decision authority.

## Quickstart

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn trace_rag_inspector.app:app --reload
```

Open `http://127.0.0.1:8000` and submit one of the sample queries.

## API

```bash
curl http://127.0.0.1:8000/api/health
curl -X POST http://127.0.0.1:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query":"How is water damage coverage evaluated?","top_k":5}'
```

The query response includes:

- `answer`: deterministic cited answer text.
- `citations`: citation IDs, line ranges, excerpts, headings, and source paths.
- `retrieval`: ranked chunks with scores and score details.
- `graph`: query to chunk to document nodes and edges.
- `timeline`: ordered trace events for the retrieval flow.

## Architecture

```mermaid
flowchart LR
    Corpus[Seeded Markdown corpus] --> Chunker[Heading-aware chunker]
    Chunker --> Index[Deterministic lexical index]
    Query[POST /api/query] --> Index
    Index --> Hits[Ranked chunks with score details]
    Hits --> Synth[Cited answer synthesis]
    Hits --> Graph[Provenance graph]
    Hits --> Timeline[Trace timeline]
    Synth --> API[FastAPI JSON response]
    Graph --> API
    Timeline --> API
    API --> Dashboard[Static dashboard]
```

See [docs/architecture.md](docs/architecture.md) for implementation details and
extension boundaries.

## Verified Commands

Verified locally on 2026-08-13 with Python 3.14.3:

```bash
python3.14 --version
# Python 3.14.3

python3.14 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[dev]"
# Successfully installed fastapi-0.141.1 pydantic-2.13.4 pytest-9.1.1
# trace-rag-inspector-0.1.0 uvicorn-0.52.1 and transitive dependencies.

.venv/bin/python -m pytest
# 7 passed in 0.56s
```

HTTP smoke test:

```bash
.venv/bin/uvicorn trace_rag_inspector.app:app --host 127.0.0.1 --port 8765
```

In another terminal:

```bash

curl -s http://127.0.0.1:8765/api/health
# {"status":"ok","retriever":"deterministic_lexical","documents":3,"chunks":12,...}

curl -s -X POST http://127.0.0.1:8765/api/query \
  -H "Content-Type: application/json" \
  -d '{"query":"How is water damage coverage evaluated?","top_k":3}'
# Returned 3 citations, 3 retrieval hits, 6 graph edges, and 6 timeline events.

curl -s -o /tmp/tracerag-index.html -w '%{http_code} %{content_type}' \
  http://127.0.0.1:8765/
# 200 text/html; charset=utf-8
```

## Limitations

- No embedding index, semantic reranker, vector database, or external provider
  is implemented.
- Markdown chunking is heading-aware but not a full Markdown AST parser.
- Scores are useful for inspection, not as calibrated relevance probabilities.
- The dashboard is a local prototype interface and not hardened for multi-user
  production deployment.
- The bundled corpus is deliberately tiny so the trace remains easy to inspect.

## Repository Layout

```text
src/trace_rag_inspector/   FastAPI app, retriever, chunker, synthesis, static UI
data/corpus/               Fictional seeded Markdown documents
docs/                      Architecture notes
tests/                     Unit tests for corpus, retrieval, and API contracts
assets/                    Preview artwork
```
