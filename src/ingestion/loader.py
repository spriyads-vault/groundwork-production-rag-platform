"""Document loading from PDF, Markdown, and plain-text files."""

import logging
from pathlib import Path
from typing import Protocol

from PyPDF2 import PdfReader

from src.ingestion.models import Document

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".md", ".txt"}


class DocumentLoader(Protocol):
    """Protocol for loading documents from a source."""

    def load(self, source_dir: Path) -> list[Document]: ...


class FileDocumentLoader:
    """Loads PDF, Markdown, and plain-text files from a directory."""

    def load(self, source_dir: Path) -> list[Document]:
        """Walk source_dir and load all supported files into Documents."""
        if not source_dir.is_dir():
            msg = f"Source directory does not exist: {source_dir}"
            raise FileNotFoundError(msg)

        documents: list[Document] = []
        for file_path in sorted(source_dir.rglob("*")):
            if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                logger.debug("Skipping unsupported file: %s", file_path.name)
                continue
            if file_path.suffix.lower() == ".pdf":
                documents.extend(self._load_pdf(file_path))
            else:
                documents.extend(self._load_text(file_path))
        logger.info("Loaded %d documents from %s", len(documents), source_dir)
        return documents

    def _load_pdf(self, file_path: Path) -> list[Document]:
        """Load a PDF file with per-page extraction."""
        documents: list[Document] = []
        reader = PdfReader(str(file_path))
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                documents.append(
                    Document(
                        content=text,
                        metadata={"source": file_path.name, "page": page_num},
                    )
                )
        return documents

    def _load_text(self, file_path: Path) -> list[Document]:
        """Load a Markdown or plain-text file as a single Document."""
        text = file_path.read_text(encoding="utf-8")
        if not text.strip():
            return []
        return [
            Document(
                content=text,
                metadata={"source": file_path.name, "page": 1},
            )
        ]
