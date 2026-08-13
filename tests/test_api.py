from trace_rag_inspector.app import corpus_endpoint, health_endpoint, query_endpoint
from trace_rag_inspector.models import QueryRequest


def test_health_endpoint_reports_local_retriever():
    payload = health_endpoint()

    assert payload["status"] == "ok"
    assert payload["retriever"] == "deterministic_lexical"
    assert payload["documents"] == 3
    assert payload["chunks"] >= 9


def test_query_endpoint_returns_citations_and_provenance():
    response = query_endpoint(QueryRequest(query="How is provenance shown?", top_k=4))

    assert response.citations
    assert response.retrieval
    assert response.graph.nodes[0].id == "query"
    assert response.timeline[-1].label == "Answer assembled"
    assert "deterministic lexical heuristics" in response.disclosure


def test_query_endpoint_uses_body_excerpts_for_citations():
    response = query_endpoint(
        QueryRequest(query="How is water damage coverage evaluated?", top_k=3)
    )

    excerpts = {citation.excerpt for citation in response.citations}
    assert "Water Damage Triage" not in excerpts
    assert "Coverage Scope" not in excerpts
    assert any("reviewer first confirms" in excerpt for excerpt in excerpts)
    assert any("property policy covers" in excerpt for excerpt in excerpts)


def test_corpus_endpoint_exposes_seeded_documents():
    documents = corpus_endpoint()

    assert {document.document_id for document in documents} == {
        "audit-notes",
        "claims-playbook",
        "policy-handbook",
    }
