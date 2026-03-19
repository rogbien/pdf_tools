# Shared fixtures - This file provides reusable fixtures for temporary directories, fake configs, and monkeypatching.
# This ensures your tests never touch real user directories.

import pytest
from pathlib import Path
from unittest.mock import patch

@pytest.fixture
def temp_dir(tmp_path):
    """Create a temporary directory for tests.

    Args:
        tmp_path (pathlib.Path): A built-in pytest fixture that provides a 
            temporary directory unique to the test invocation.

    """
    return tmp_path


@pytest.fixture
def fake_pdf(tmp_path):
    """Create a fake PDF file for scanner tests."""
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%Fake PDF content")
    return pdf_path


@pytest.fixture
def clean_home(tmp_path, monkeypatch):
    """Redirect HOME to a temp folder so global config doesn't interfere."""
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path

@pytest.fixture
def mock_scan_pdf_folder():
    """Fixture that mocks scan_pdf_folder and allows tests to control its return value.

    Yields:
        function: A function that accepts a list of dictionaries and sets the mock
                  return value for scan_pdf_folder.
    """
    with patch("pdf_tools.scanner.scan_pdf_folder") as mock_fn:
        def _set_return(value):
            mock_fn.return_value = value
            return mock_fn

        yield _set_return