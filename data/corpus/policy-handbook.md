# Demo Policy Handbook

This fictional Markdown document is part of the TraceRAG Inspector demo corpus.
It is not a real insurance policy, legal source, or operating manual.

## Coverage Scope

The demo property policy covers sudden and accidental water discharge when the
source is inside the covered premises and the insured reports the event within
five business days. Gradual seepage, known maintenance issues, and outdoor flood
events are excluded from the sample coverage language.

## Citation Expectations

Every answer in this prototype should point back to source chunks with line
ranges. A cited answer is allowed to be partial when the corpus has only partial
evidence. The inspector should make uncertainty visible instead of filling gaps
with unstated assumptions.

## Retrieval Notes

The sample retriever is lexical. It rewards exact query terms, heading matches,
title matches, and a small full-phrase bonus. It does not use embeddings,
semantic reranking, external model providers, or private customer data.
