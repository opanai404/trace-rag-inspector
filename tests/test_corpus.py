from trace_rag_inspector.corpus import load_corpus


def test_demo_corpus_loads_with_line_provenance():
    documents, chunks = load_corpus()

    assert len(documents) == 3
    assert len(chunks) >= 9
    assert all(chunk.start_line <= chunk.end_line for chunk in chunks)
    assert all(chunk.source_path.startswith("data/corpus/") for chunk in chunks)
