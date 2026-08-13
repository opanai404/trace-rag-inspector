"""Deterministic lexical retrieval over local chunks."""

from __future__ import annotations

from collections import Counter
from math import log, sqrt

from .corpus import tokenize
from .models import Chunk, RetrievalHit, ScoreDetails

QUERY_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "be",
    "does",
    "for",
    "how",
    "is",
    "of",
    "or",
    "should",
    "the",
    "to",
    "what",
    "when",
    "with",
}


class LexicalRetriever:
    """Small deterministic scorer for local demo retrieval.

    The implementation is intentionally transparent: no embeddings, models,
    network calls, or randomization are involved.
    """

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self._term_frequencies = [Counter(tokenize(chunk.text)) for chunk in chunks]
        self._heading_terms = [set(tokenize(chunk.heading)) for chunk in chunks]
        self._title_terms = [set(tokenize(chunk.document_title)) for chunk in chunks]
        self._doc_frequency = self._build_document_frequency()

    def search(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        raw_terms = list(dict.fromkeys(tokenize(query)))
        query_terms = [term for term in raw_terms if term not in QUERY_STOPWORDS] or raw_terms
        if not query_terms:
            return []

        hits: list[RetrievalHit] = []
        query_lower = query.strip().lower()
        chunk_count = max(len(self.chunks), 1)

        for index, chunk in enumerate(self.chunks):
            term_frequency = self._term_frequencies[index]
            heading_terms = self._heading_terms[index]
            title_terms = self._title_terms[index]
            matched_terms: list[str] = []
            lexical_score = 0.0
            heading_bonus = 0.0
            title_bonus = 0.0

            length_norm = sqrt(max(chunk.token_count, 1))
            for term in query_terms:
                count = term_frequency.get(term, 0)
                idf = log((chunk_count + 1) / (self._doc_frequency.get(term, 0) + 1)) + 1
                if count:
                    matched_terms.append(term)
                    lexical_score += (count / length_norm) * idf
                if term in heading_terms:
                    heading_bonus += 0.35 * idf
                if term in title_terms:
                    title_bonus += 0.2 * idf

            phrase_bonus = 0.75 if query_lower and query_lower in chunk.text.lower() else 0.0
            score = lexical_score + heading_bonus + title_bonus + phrase_bonus
            if score <= 0:
                continue

            hits.append(
                RetrievalHit(
                    rank=0,
                    chunk=chunk,
                    score=round(score, 4),
                    matched_terms=matched_terms,
                    score_details=ScoreDetails(
                        lexical_score=round(lexical_score, 4),
                        phrase_bonus=round(phrase_bonus, 4),
                        heading_bonus=round(heading_bonus, 4),
                        title_bonus=round(title_bonus, 4),
                        matched_term_count=len(matched_terms),
                    ),
                )
            )

        hits.sort(key=lambda hit: (-hit.score, hit.chunk.document_id, hit.chunk.start_line))
        ranked = []
        for rank, hit in enumerate(hits[:top_k], start=1):
            ranked.append(hit.model_copy(update={"rank": rank}))
        return ranked

    def _build_document_frequency(self) -> Counter[str]:
        document_frequency: Counter[str] = Counter()
        for term_frequency in self._term_frequencies:
            document_frequency.update(term_frequency.keys())
        return document_frequency
