import pytest
from pdf_tools.utils import validate_pdf_path

def test_validate_pdf_path_success(tmp_path):
    """Ensures a valid PDF path passes validation.

    This test creates a temporary PDF file using the `tmp_path` fixture,
    writes dummy PDF content to it, and verifies that the validation
    function accepts the file path without raising exceptions.

    Args:
        tmp_path (pathlib.Path): A built-in pytest fixture that provides a 
            temporary directory unique to the test invocation.
    """
    pdf_file = tmp_path / "valid.pdf"
    pdf_file.write_bytes(b"%PDF-1.4 content")

    # Should not raise any exception
    validate_pdf_path(str(pdf_file))


def test_validate_pdf_path_missing_file():
    """Ensure missing files raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        validate_pdf_path("/non/existent/path.pdf")

def test_validate_pdf_path_directory_instead_of_file(tmp_path):
    """Ensure directories raise IsADirectoryError."""
    with pytest.raises(IsADirectoryError):
        validate_pdf_path(str(tmp_path))

def test_validate_pdf_path_wrong_extension(tmp_path):
    """Ensure non-PDF files raise ValueError."""
    txt_file = tmp_path / "file.txt"
    txt_file.write_text("not a pdf")

    with pytest.raises(ValueError):
        validate_pdf_path(str(txt_file))

def test_validate_pdf_path_unreadable_file(tmp_path):
    """Ensure unreadable files raise PermissionError."""
    pdf_file = tmp_path / "locked.pdf"
    pdf_file.write_bytes(b"%PDF-1.4 content")

    # Remove read permissions
    pdf_file.chmod(0o000)

    try:
        with pytest.raises(PermissionError):
            validate_pdf_path(str(pdf_file))
    finally:
        # Restore permissions so pytest can clean up the temp directory
        pdf_file.chmod(0o644)