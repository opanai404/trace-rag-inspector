"""Markdown corpus loading and deterministic chunking."""

from __future__ import annotations

import re
from pathlib import Path

from .models import Chunk, DocumentSummary

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CORPUS_DIR = PROJECT_ROOT / "data" / "corpus"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]*", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    """Return lowercase lexical tokens used by the demo retriever."""

    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "document"


def load_corpus(corpus_dir: Path = DEFAULT_CORPUS_DIR) -> tuple[list[DocumentSummary], list[Chunk]]:
    """Load Markdown files and return document summaries plus chunks."""

    if not corpus_dir.exists():
        raise FileNotFoundError(f"Corpus directory does not exist: {corpus_dir}")

    summaries: list[DocumentSummary] = []
    chunks: list[Chunk] = []

    for path in sorted(corpus_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        title = _document_title(lines, path)
        document_id = slugify(path.stem)
        source_path = str(path.relative_to(PROJECT_ROOT))
        document_chunks = chunk_markdown(
            document_id=document_id,
            document_title=title,
            source_path=source_path,
            lines=lines,
        )
        chunks.extend(document_chunks)
        summaries.append(
            DocumentSummary(
                document_id=document_id,
                title=title,
                source_path=source_path,
                line_count=len(lines),
                chunk_count=len(document_chunks),
            )
        )

    return summaries, chunks


def chunk_markdown(
    *,
    document_id: str,
    document_title: str,
    source_path: str,
    lines: list[str],
    max_chars: int = 900,
) -> list[Chunk]:
    """Split Markdown into heading-aware chunks with line provenance."""

    chunks: list[Chunk] = []
    buffer: list[tuple[int, str]] = []
    heading = document_title

    def flush() -> None:
        nonlocal buffer
        meaningful = [(line_number, line) for line_number, line in buffer if line.strip()]
        if not meaningful:
            buffer = []
            return

        start_line = meaningful[0][0]
        end_line = meaningful[-1][0]
        chunk_text = "\n".join(line for _, line in buffer).strip()
        chunk_number = len(chunks) + 1
        chunks.append(
            Chunk(
                chunk_id=f"{document_id}::c{chunk_number:03d}",
                document_id=document_id,
                document_title=document_title,
                source_path=source_path,
                heading=heading,
                start_line=start_line,
                end_line=end_line,
                text=chunk_text,
                token_count=len(tokenize(chunk_text)),
            )
        )
        buffer = []

    for line_number, line in enumerate(lines, start=1):
        heading_match = HEADING_RE.match(line)
        if heading_match and buffer:
            flush()
        if heading_match:
            heading = heading_match.group(2).strip()

        buffer.append((line_number, line))

        if len("\n".join(value for _, value in buffer)) >= max_chars and not line.strip():
            flush()

    flush()
    return chunks


def _document_title(lines: list[str], path: Path) -> str:
    for line in lines:
        match = HEADING_RE.match(line)
        if match and len(match.group(1)) == 1:
            return match.group(2).strip()
    return path.stem.replace("-", " ").title()
