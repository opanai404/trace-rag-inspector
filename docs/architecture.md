# Architecture

TraceRAG Inspector is a local RAG inspection prototype. It is designed to make a
small retrieval flow visible end to end rather than to maximize retrieval
quality.

## Runtime Flow

1. `load_corpus()` reads Markdown files from `data/corpus/`.
2. `chunk_markdown()` creates heading-aware chunks and records source line
   ranges.
3. `LexicalRetriever` tokenizes each chunk and builds document-frequency
   statistics in memory.
4. `POST /api/query` validates the query with Pydantic and asks the retriever
   for ranked chunks.
5. `synthesize_answer()` selects short excerpts and attaches citation markers.
6. `build_graph()` and `build_timeline()` expose how the answer was assembled.
7. The static dashboard renders the answer, evidence, graph, and timeline.

## Retrieval Scoring

The current scorer is deterministic and lexical:

- Term frequency is normalized by chunk length.
- Inverse document frequency rewards terms that appear in fewer chunks.
- Heading and document-title matches receive small transparent boosts.
- Full query phrase matches receive a fixed bonus.
- Sorting is deterministic for equal scores.

This makes the score easy to inspect, but it is not a calibrated probability and
should not be presented as model confidence.

## Data Model

- `DocumentSummary`: source path, title, line count, and chunk count.
- `Chunk`: text plus document, heading, and line provenance.
- `RetrievalHit`: rank, score, matched terms, and score components.
- `Citation`: answer citation marker with source location and excerpt.
- `ProvenanceGraph`: query, chunk, and document nodes.
- `TimelineEvent`: ordered trace events for the dashboard.

## Provider Extension Boundary

The prototype documents a future extension point for external providers, but no
external provider is implemented here. A future extension could define a
separate retrieval interface that returns the same `RetrievalHit` contract while
keeping provider credentials and network behavior outside the default local
demo.

Example boundary, for documentation only:

```python
class RetrievalProvider:
    def search(self, query: str, top_k: int) -> list[RetrievalHit]:
        ...
```

The default app should continue to run without API keys, model credentials, or
network access.

## Security Notes

The app serves static files and local API responses only. It does not accept file
uploads, execute user-provided code, or store user queries. Production use would
need authentication, request logging policy, deployment hardening, and a broader
threat model.
