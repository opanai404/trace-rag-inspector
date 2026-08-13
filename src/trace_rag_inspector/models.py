"""Shared Pydantic models for the TraceRAG Inspector API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DocumentSummary(BaseModel):
    document_id: str
    title: str
    source_path: str
    line_count: int
    chunk_count: int


class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    source_path: str
    heading: str
    start_line: int
    end_line: int
    text: str
    token_count: int


class ScoreDetails(BaseModel):
    lexical_score: float
    phrase_bonus: float
    heading_bonus: float
    title_bonus: float
    matched_term_count: int


class RetrievalHit(BaseModel):
    rank: int
    chunk: Chunk
    score: float
    matched_terms: list[str]
    score_details: ScoreDetails


class Citation(BaseModel):
    citation_id: str
    chunk_id: str
    document_title: str
    heading: str
    source_path: str
    line_range: str
    excerpt: str


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    weight: float = 1.0


class GraphEdge(BaseModel):
    source: str
    target: str
    label: str
    weight: float = 1.0


class ProvenanceGraph(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class TimelineEvent(BaseModel):
    step: int
    label: str
    detail: str
    relative_time_ms: int


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=5, ge=1, le=10)


class QueryResponse(BaseModel):
    query: str
    answer: str
    citations: list[Citation]
    retrieval: list[RetrievalHit]
    graph: ProvenanceGraph
    timeline: list[TimelineEvent]
    disclosure: str
