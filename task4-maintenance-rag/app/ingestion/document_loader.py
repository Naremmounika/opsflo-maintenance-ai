
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from app.core.config import MANUALS_DIR, settings


@dataclass
class DocumentChunk:
    chunk_id: str
    source: str
    section: str
    chunk_index: int
    content: str


def extract_sections(markdown_text: str) -> list[tuple[str, str]]:
    """Extract meaningful Markdown sections without heading-only sections."""
    sections = []
    current_heading = "Introduction"
    current_lines = []

    def has_body(lines):
        return any(
            line.strip()
            and not re.match(r"^#{1,6}\s+", line.strip())
            for line in lines
        )

    for line in markdown_text.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())

        if heading_match:
            if current_lines and has_body(current_lines):
                content = "\n".join(current_lines).strip()
                sections.append((current_heading, content))

            current_heading = heading_match.group(2).strip()
            current_lines = [line.strip()]
        else:
            current_lines.append(line)

    if current_lines and has_body(current_lines):
        content = "\n".join(current_lines).strip()
        sections.append((current_heading, content))

    return sections


def split_into_chunks(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """
    Split text into overlapping chunks.
    Prefer paragraph boundaries where possible and preserve all text.
    """
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            # Prefer a nearby paragraph or word boundary.
            minimum_boundary = start + int(chunk_size * 0.75)

            paragraph_boundary = text.rfind("\n\n", minimum_boundary, end)
            word_boundary = text.rfind(" ", minimum_boundary, end)

            if paragraph_boundary > start:
                end = paragraph_boundary
            elif word_boundary > start:
                end = word_boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - overlap)

        # Avoid starting the next chunk in the middle of a word.
        while (
            next_start < end
            and next_start < len(text)
            and not text[next_start].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks


def create_document_chunks(
    file_path: Path,
) -> list[DocumentChunk]:
    """Convert one Markdown manual into metadata-preserving chunks."""
    markdown_text = file_path.read_text(encoding="utf-8")
    sections = extract_sections(markdown_text)

    document_chunks = []
    chunk_index = 0

    for section_name, section_content in sections:
        chunks = split_into_chunks(
            text=section_content,
            chunk_size=settings.CHUNK_SIZE,
            overlap=settings.CHUNK_OVERLAP,
        )

        for chunk_content in chunks:
            content_hash = hashlib.sha256(
                chunk_content.encode("utf-8")
            ).hexdigest()[:12]

            chunk_id = (
                f"{file_path.stem}-{chunk_index}-{content_hash}"
            )

            document_chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    source=file_path.name,
                    section=section_name,
                    chunk_index=chunk_index,
                    content=chunk_content,
                )
            )

            chunk_index += 1

    return document_chunks


def load_maintenance_documents(
    directory: Path | None = None,
) -> list[DocumentChunk]:
    """Load all Markdown manuals from the knowledge-base directory."""
    documents_directory = directory or MANUALS_DIR

    if not documents_directory.exists():
        raise FileNotFoundError(
            f"Maintenance manuals directory not found: "
            f"{documents_directory}"
        )

    markdown_files = sorted(documents_directory.glob("*.md"))

    if not markdown_files:
        raise ValueError(
            f"No Markdown manuals found in {documents_directory}"
        )

    all_chunks = []

    for file_path in markdown_files:
        all_chunks.extend(create_document_chunks(file_path))

    return all_chunks
