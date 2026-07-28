"""Load and chunk the approved Markdown knowledge corpus."""

import hashlib
import re
from pathlib import Path

from langchain_core.documents import Document


APPROVED_KNOWLEDGE_FILES = (
    Path("docs/kpi_definitions.md"),
    Path("docs/schema_dictionary.md"),
    Path("docs/agent_guardrails.md"),
)
MAX_CHUNK_CHARACTERS = 2_200
_HEADING_PATTERN = re.compile(r"^(#{1,3})\s+(.+?)\s*$")


def _split_long_section(text: str) -> list[str]:
    """Split an unusually long Markdown section at paragraph boundaries."""

    if len(text) <= MAX_CHUNK_CHARACTERS:
        return [text]

    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_length = 0

    for paragraph in paragraphs:
        additional_length = len(paragraph) + (2 if current else 0)
        if current and current_length + additional_length > MAX_CHUNK_CHARACTERS:
            chunks.append("\n\n".join(current))
            current = []
            current_length = 0

        current.append(paragraph)
        current_length += len(paragraph) + (2 if current_length else 0)

    if current:
        chunks.append("\n\n".join(current))

    return chunks


def split_markdown_document(text: str, source: str) -> list[Document]:
    """Create heading-aware Documents with traceable source metadata."""

    heading_stack: dict[int, str] = {}
    section_lines: list[str] = []
    documents: list[Document] = []

    def flush_section() -> None:
        if not section_lines:
            return

        section_text = "\n".join(section_lines).strip()
        if not section_text:
            return

        section_path = " > ".join(
            heading_stack[level] for level in sorted(heading_stack)
        )
        section_path = section_path or "Document"

        for chunk_number, chunk in enumerate(
            _split_long_section(section_text),
            start=1,
        ):
            documents.append(
                Document(
                    page_content=(
                        f"Source: {source}\n"
                        f"Section: {section_path}\n\n"
                        f"{chunk}"
                    ),
                    metadata={
                        "source": source,
                        "section": section_path,
                        "chunk": chunk_number,
                    },
                )
            )

    for line in text.splitlines():
        heading_match = _HEADING_PATTERN.match(line)
        if heading_match:
            flush_section()
            section_lines = [line]

            level = len(heading_match.group(1))
            heading_stack[level] = heading_match.group(2)
            heading_stack = {
                existing_level: heading
                for existing_level, heading in heading_stack.items()
                if existing_level <= level
            }
        else:
            section_lines.append(line)

    flush_section()
    return documents


def load_knowledge_documents(project_root: Path) -> list[Document]:
    """Load only the explicitly approved project documentation files."""

    documents: list[Document] = []
    for relative_path in APPROVED_KNOWLEDGE_FILES:
        absolute_path = project_root / relative_path
        if not absolute_path.is_file():
            raise FileNotFoundError(
                f"Approved knowledge source is missing: {relative_path}"
            )

        text = absolute_path.read_text(encoding="utf-8")
        documents.extend(
            split_markdown_document(
                text=text,
                source=relative_path.as_posix(),
            )
        )

    return documents


def document_ids(documents: list[Document]) -> list[str]:
    """Return stable IDs so the same corpus produces the same identifiers."""

    identifiers = []
    for document in documents:
        identity = "|".join(
            [
                str(document.metadata["source"]),
                str(document.metadata["section"]),
                str(document.metadata["chunk"]),
                document.page_content,
            ]
        )
        identifiers.append(
            hashlib.sha256(identity.encode("utf-8")).hexdigest()
        )
    return identifiers
