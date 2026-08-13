"""Build transparent provenance artifacts for API responses."""

from __future__ import annotations

from .models import GraphEdge, GraphNode, ProvenanceGraph, RetrievalHit, TimelineEvent


def build_graph(query: str, hits: list[RetrievalHit]) -> ProvenanceGraph:
    nodes: list[GraphNode] = [
        GraphNode(id="query", label=query, type="query", weight=1.0)
    ]
    edges: list[GraphEdge] = []
    seen_documents: set[str] = set()

    for hit in hits:
        chunk_node_id = f"chunk:{hit.chunk.chunk_id}"
        nodes.append(
            GraphNode(
                id=chunk_node_id,
                label=f"{hit.rank}. {hit.chunk.heading}",
                type="chunk",
                weight=hit.score,
            )
        )
        edges.append(
            GraphEdge(
                source="query",
                target=chunk_node_id,
                label=f"score {hit.score:.4f}",
                weight=hit.score,
            )
        )

        document_node_id = f"doc:{hit.chunk.document_id}"
        if document_node_id not in seen_documents:
            seen_documents.add(document_node_id)
            nodes.append(
                GraphNode(
                    id=document_node_id,
                    label=hit.chunk.document_title,
                    type="document",
                    weight=1.0,
                )
            )
        edges.append(
            GraphEdge(
                source=chunk_node_id,
                target=document_node_id,
                label=hit.chunk.source_path,
                weight=1.0,
            )
        )

    return ProvenanceGraph(nodes=nodes, edges=edges)


def build_timeline(hits: list[RetrievalHit]) -> list[TimelineEvent]:
    events = [
        TimelineEvent(
            step=1,
            label="Query accepted",
            detail="Validated request payload and normalized lexical terms.",
            relative_time_ms=0,
        ),
        TimelineEvent(
            step=2,
            label="Corpus indexed",
            detail="Loaded bundled Markdown and scored chunks with deterministic lexical weights.",
            relative_time_ms=2,
        ),
    ]

    for hit in hits:
        events.append(
            TimelineEvent(
                step=len(events) + 1,
                label=f"Chunk ranked #{hit.rank}",
                detail=(
                    f"{hit.chunk.chunk_id} matched "
                    f"{', '.join(hit.matched_terms) or 'heading/title terms'}."
                ),
                relative_time_ms=2 + hit.rank,
            )
        )

    events.append(
        TimelineEvent(
            step=len(events) + 1,
            label="Answer assembled",
            detail="Selected excerpts were joined with explicit citation markers.",
            relative_time_ms=3 + len(hits),
        )
    )
    return events
