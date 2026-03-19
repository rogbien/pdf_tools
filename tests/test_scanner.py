import pytest
from unittest.mock import patch, MagicMock

from pdf_tools.scanner import extract_pdf_metadata, scan_pdf_folder

@pytest.fixture
def mock_pdf_reader():
    """Mock PdfReader with predictable metadata and pages."""
    mock_reader = MagicMock()
    mock_reader.pages = [1, 2, 3]
    mock_reader.metadata = {
        "/Title": "Sample PDF",
        "/CreationDate": "D:20240101120000",
        "/ModDate": "D:20240201120000",
    }
    return mock_reader

def test_extract_pdf_metadata_success(tmp_path, mock_pdf_reader):
    pdf_file = tmp_path / "test.pdf"
    pdf_file.write_bytes(b"%PDF-1.4 test content")

    with patch("pdf_tools.scanner.PdfReader", return_value=mock_pdf_reader):
        with patch("pdf_tools.scanner.parse_pdf_date", side_effect=lambda x: "2024-01-01 12:00:00"):
            result = extract_pdf_metadata(str(pdf_file))

    assert result["file_name"] == "test.pdf"
    assert result["pages"] == 3
    assert result["title"] == "Sample PDF"
    assert result["status"] == "OK"
    assert result["size_mb"] > 0

def test_extract_pdf_metadata_error(tmp_path):
    pdf_file = tmp_path / "bad.pdf"
    pdf_file.write_text("not a real pdf")

    with patch("pdf_tools.scanner.PdfReader", side_effect=Exception("Invalid PDF")):
        result = extract_pdf_metadata(str(pdf_file))

    assert result["status"].startswith("ERROR")
    assert result["pages"] is None

def test_extract_pdf_metadata_invalid_path():
    """Ensure extract_pdf_metadata returns an error dict when validation fails."""
    with patch("pdf_tools.utils.validate_pdf_path", side_effect=FileNotFoundError("missing")):
        result = extract_pdf_metadata("missing.pdf")

    assert result["status"].startswith("ERROR")
    assert result["pages"] is None

def test_scan_pdf_folder_non_recursive(tmp_path):
    (tmp_path / "a.pdf").write_bytes(b"PDF")
    (tmp_path / "b.txt").write_text("ignore")

    with patch("pdf_tools.scanner.extract_pdf_metadata", return_value={"status": "OK"}):
        results = scan_pdf_folder(str(tmp_path), recursive=False)

    assert len(results) == 1

def test_scan_pdf_folder_recursive(tmp_path):
    sub = tmp_path / "sub"
    sub.mkdir()

    (tmp_path / "a.pdf").write_bytes(b"PDF")
    (sub / "b.pdf").write_bytes(b"PDF")

    with patch("pdf_tools.scanner.extract_pdf_metadata", return_value={"status": "OK"}):
        results = scan_pdf_folder(str(tmp_path), recursive=True)

    assert len(results) == 2

