from trace_rag_inspector.corpus import load_corpus
from trace_rag_inspector.retrieval import LexicalRetriever


def test_lexical_retriever_ranks_water_damage_evidence():
    _, chunks = load_corpus()
    retriever = LexicalRetriever(chunks)

    hits = retriever.search("water damage coverage", top_k=3)

    assert hits
    assert hits[0].rank == 1
    assert "water" in hits[0].matched_terms
    assert hits[0].score > 0
    assert any("Water Damage" in hit.chunk.heading for hit in hits)


def test_lexical_retriever_is_deterministic():
    _, chunks = load_corpus()
    retriever = LexicalRetriever(chunks)

    first = retriever.search("provenance graph source path", top_k=4)
    second = retriever.search("provenance graph source path", top_k=4)

    assert [hit.chunk.chunk_id for hit in first] == [hit.chunk.chunk_id for hit in second]
    assert [hit.score for hit in first] == [hit.score for hit in second]
