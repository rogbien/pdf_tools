import logging
import json
from pdf_tools.logging_setup import setup_logging

# We don’t test actual file rotation here — that’s Python’s job. We test handler setup, directory creation, and JSON formatting.
# This ensures: - Logging directory is created, - JSON logs are written, - Log format is correct

def test_logging_creates_directory(tmp_path, monkeypatch):
    # Arrange
    log_dir = tmp_path / "logs"
    log_file = log_dir / "pdfscan.log"

    cfg = {
        "logging": {
            "log_file": str(log_file),
            "max_bytes": 1000,
            "backup_count": 3,
            "level": "INFO"
        }
    }

    # Act
    setup_logging(cfg)

    # Assert
    assert log_dir.exists()


def test_logging_writes_json(tmp_path, monkeypatch):
    # Arrange
    log_file = tmp_path / "test.log"
    cfg = {
        "logging": {
            "log_file": str(log_file),
            "max_bytes": 1000,
            "backup_count": 3,
            "level": "INFO"
        }
    }

    setup_logging(cfg)

    # Act
    logger = logging.getLogger("pdf_tools_test")
    logger.info("Hello world")

    # Assert
    content = log_file.read_text().strip()
    data = json.loads(content)
    assert data["message"] == "Hello world"
    assert data["level"] == "INFO"