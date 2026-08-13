"""Citation-backed demo answer synthesis."""

from __future__ import annotations

import re

from .corpus import HEADING_RE, tokenize
from .models import Citation, RetrievalHit

DISCLOSURE = (
    "This response is synthesized with deterministic lexical heuristics over "
    "the bundled fictional demo corpus. It does not call a model or external API."
)


def synthesize_answer(query: str, hits: list[RetrievalHit]) -> tuple[str, list[Citation]]:
    if not hits:
        return (
            "No local corpus chunk passed the lexical retrieval threshold for this query. "
            f"{DISCLOSURE}",
            [],
        )

    citations: list[Citation] = []
    evidence_sentences: list[str] = []
    query_terms = set(tokenize(query))

    for citation_index, hit in enumerate(hits[:3], start=1):
        citation = Citation(
            citation_id=f"C{citation_index}",
            chunk_id=hit.chunk.chunk_id,
            document_title=hit.chunk.document_title,
            heading=hit.chunk.heading,
            source_path=hit.chunk.source_path,
            line_range=f"{hit.chunk.start_line}-{hit.chunk.end_line}",
            excerpt=_best_excerpt(hit.chunk.text, query_terms),
        )
        citations.append(citation)
        evidence_sentences.append(
            f"{citation.excerpt} [{citation.citation_id}]"
        )

    leading = (
        f"For '{query}', the local lexical index found {len(hits)} relevant chunk"
        f"{'' if len(hits) == 1 else 's'}."
    )
    answer = " ".join([leading, *evidence_sentences, DISCLOSURE])
    return answer, citations


def _best_excerpt(text: str, query_terms: set[str]) -> str:
    paragraphs: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            paragraphs.append(" ".join(buffer))
            buffer.clear()

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if HEADING_RE.match(line):
            flush()
            continue
        if not line:
            flush()
            continue
        buffer.append(line)
    flush()

    candidates = [
        candidate.strip(" -#\n\t")
        for paragraph in paragraphs
        for candidate in re.split(r"(?<=[.!?])\s+", paragraph)
        if candidate.strip(" -#\n\t")
    ]
    if not candidates:
        return ""

    _, best = max(
        enumerate(candidates),
        key=lambda item: (
            len(query_terms.intersection(tokenize(item[1]))),
            -item[0],
        ),
    )
    if len(best) <= 240:
        return best
    return best[:237].rstrip() + "..."
