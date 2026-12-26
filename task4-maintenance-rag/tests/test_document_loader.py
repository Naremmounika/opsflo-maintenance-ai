
import pytest

from app.ingestion.document_loader import (
    create_document_chunks,
    extract_sections,
    load_maintenance_documents,
    split_into_chunks,
)


def test_extract_sections_preserves_section_content():
    markdown = """
# Introduction

This is an introduction.

## Motor Overheating

The motor may overheat due to excessive load.

## Preventive Maintenance

Inspect cooling fans regularly.
"""

    sections = extract_sections(markdown)

    assert len(sections) == 3
    assert sections[0][0] == "Introduction"
    assert sections[1][0] == "Motor Overheating"
    assert sections[2][0] == "Preventive Maintenance"

    assert "excessive load" in sections[1][1]
    assert "cooling fans" in sections[2][1]


def test_extract_sections_ignores_heading_only_sections():
    markdown = """
# Introduction

## Motor Overheating

The motor may overheat due to excessive load.
"""

    sections = extract_sections(markdown)

    assert len(sections) == 1
    assert sections[0][0] == "Motor Overheating"


def test_split_into_chunks_returns_non_empty_chunks():
    text = " ".join(
        f"maintenance sentence number {i}."
        for i in range(30)
    )

    chunks = split_into_chunks(
        text=text,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)
    assert all(len(chunk) <= 100 for chunk in chunks)


def test_split_into_chunks_handles_empty_text():
    assert split_into_chunks(
        text="   ",
        chunk_size=100,
        overlap=20,
    ) == []


@pytest.mark.parametrize(
    "chunk_size,overlap",
    [
        (0, 0),
        (100, -1),
        (100, 100),
        (100, 120),
    ],
)
def test_split_into_chunks_rejects_invalid_parameters(
    chunk_size,
    overlap,
):
    with pytest.raises(ValueError):
        split_into_chunks(
            text="Some maintenance content.",
            chunk_size=chunk_size,
            overlap=overlap,
        )


def test_create_document_chunks_preserves_metadata(tmp_path):
    manual = tmp_path / "motor-manual.md"

    manual.write_text(
        """
# Motor Maintenance

## Overheating

Inspect motor load and cooling ventilation regularly.
""",
        encoding="utf-8",
    )

    chunks = create_document_chunks(manual)

    assert len(chunks) >= 1

    first_chunk = chunks[0]

    assert first_chunk.source == "motor-manual.md"
    assert first_chunk.section == "Overheating"
    assert first_chunk.chunk_index == 0
    assert first_chunk.chunk_id.startswith("motor-manual-")
    assert "cooling ventilation" in first_chunk.content


def test_load_maintenance_documents_loads_markdown_files(tmp_path):
    (tmp_path / "motor.md").write_text(
        "# Motor\n\nMotor maintenance instructions.",
        encoding="utf-8",
    )

    (tmp_path / "pump.md").write_text(
        "# Pump\n\nPump maintenance instructions.",
        encoding="utf-8",
    )

    chunks = load_maintenance_documents(tmp_path)

    assert len(chunks) >= 2
    assert {chunk.source for chunk in chunks} == {
        "motor.md",
        "pump.md",
    }


def test_load_maintenance_documents_rejects_missing_directory(
    tmp_path,
):
    missing_directory = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        load_maintenance_documents(missing_directory)


def test_load_maintenance_documents_rejects_empty_directory(
    tmp_path,
):
    with pytest.raises(ValueError):
        load_maintenance_documents(tmp_path)
