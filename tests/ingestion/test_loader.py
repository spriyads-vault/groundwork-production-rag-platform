"""Tests for FileDocumentLoader."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from src.ingestion.loader import FileDocumentLoader


@pytest.fixture()
def loader() -> FileDocumentLoader:
    return FileDocumentLoader()


class TestFileDocumentLoader:
    def test_load_txt_file(self, loader: FileDocumentLoader, tmp_path: Path) -> None:
        txt_file = tmp_path / "readme.txt"
        txt_file.write_text("Hello, this is a text file.")

        docs = loader.load(tmp_path)

        assert len(docs) == 1
        assert docs[0].content == "Hello, this is a text file."
        assert docs[0].source == "readme.txt"
        assert docs[0].page == 1

    def test_load_md_file(self, loader: FileDocumentLoader, tmp_path: Path) -> None:
        md_file = tmp_path / "notes.md"
        md_file.write_text("# Title\n\nSome markdown content.")

        docs = loader.load(tmp_path)

        assert len(docs) == 1
        assert "# Title" in docs[0].content
        assert docs[0].source == "notes.md"
        assert docs[0].page == 1

    def test_load_pdf_file(self, loader: FileDocumentLoader, tmp_path: Path) -> None:
        pdf_path = tmp_path / "doc.pdf"
        pdf_path.write_bytes(b"dummy")

        mock_page_1 = MagicMock()
        mock_page_1.extract_text.return_value = "Page one content."
        mock_page_2 = MagicMock()
        mock_page_2.extract_text.return_value = "Page two content."

        mock_reader = MagicMock()
        mock_reader.pages = [mock_page_1, mock_page_2]

        with patch("src.ingestion.loader.PdfReader", return_value=mock_reader):
            docs = loader.load(tmp_path)

        assert len(docs) == 2
        assert docs[0].content == "Page one content."
        assert docs[0].metadata["source"] == "doc.pdf"
        assert docs[0].metadata["page"] == 1
        assert docs[1].content == "Page two content."
        assert docs[1].metadata["page"] == 2

    def test_skip_unsupported_extension(
        self, loader: FileDocumentLoader, tmp_path: Path
    ) -> None:
        (tmp_path / "image.png").write_bytes(b"\x89PNG")
        (tmp_path / "data.csv").write_text("a,b,c")

        docs = loader.load(tmp_path)

        assert len(docs) == 0

    def test_skip_empty_files(
        self, loader: FileDocumentLoader, tmp_path: Path
    ) -> None:
        (tmp_path / "empty.txt").write_text("")
        (tmp_path / "whitespace.md").write_text("   \n\n  ")

        docs = loader.load(tmp_path)

        assert len(docs) == 0

    def test_nonexistent_directory(self, loader: FileDocumentLoader) -> None:
        with pytest.raises(FileNotFoundError):
            loader.load(Path("/nonexistent/path"))

    def test_multiple_files(
        self, loader: FileDocumentLoader, tmp_path: Path
    ) -> None:
        (tmp_path / "a.txt").write_text("File A")
        (tmp_path / "b.md").write_text("File B")

        docs = loader.load(tmp_path)

        assert len(docs) == 2
        sources = {doc.source for doc in docs}
        assert sources == {"a.txt", "b.md"}
