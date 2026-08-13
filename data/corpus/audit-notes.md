# Demo Audit Notes

These fictional audit notes describe how TraceRAG Inspector should make its own
retrieval trail visible during a local demonstration.

## Provenance Timeline

The timeline starts with query validation, moves through corpus loading and
chunk scoring, then ends when the cited answer is assembled. Each event should
be simple enough for a reviewer to connect the user query to the displayed
evidence.

## Graph Display

The provenance graph links the query to ranked chunks and then links each chunk
to its source document. Edge labels should expose the score or source path so a
reviewer can tell why a chunk appeared in the answer panel.

## Demo Boundaries

The project is a working prototype for local inspection. It does not measure
production retrieval quality, prove benchmark performance, or claim adoption by
teams. Its value is transparency over a known, seeded Markdown corpus.
