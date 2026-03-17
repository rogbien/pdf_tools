# Shared fixtures - This file provides reusable fixtures for temporary directories, fake configs, and monkeypatching.
# This ensures your tests never touch real user directories.

import pytest
import os
import shutil
from pathlib import Path


@pytest.fixture
def temp_dir(tmp_path):
    """Create a temporary directory for tests."""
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