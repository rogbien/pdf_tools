# Helpers (size formatting, error handling)

from datetime import datetime
import re
import os
import logging

logger = logging.getLogger(__name__)

def parse_pdf_date(raw_date):
    """
    Convert PDF metadata date formats into yyyy-mm-dd hh:mm:ss.
    PDF dates often look like: D:20210305123045-05'00'
    """

    if not raw_date:
        return None

    # Remove leading "D:"
    if raw_date.startswith("D:"):
        raw_date = raw_date[2:]

    # Remove timezone offsets like -05'00'
    raw_date = re.sub(r"[-+]\d{2}'?\d{2}'?", "", raw_date)

    # Keep only digits
    raw_date = re.sub(r"[^\d]", "", raw_date)

    # Pad if too short
    raw_date = raw_date.ljust(14, "0")

    try:
        dt = datetime.strptime(raw_date[:14], "%Y%m%d%H%M%S")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


def validate_pdf_path(pdf_path: str) -> None:
    """Validate that a PDF path exists, is a file, and is readable.

    Args:
        pdf_path (str): Absolute or relative path to the PDF file.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path points to a directory.
        PermissionError: If the file is not readable.
        ValueError: If the file does not have a .pdf extension.
    """
    if not os.path.exists(pdf_path):
        logger.error(f"FileNotFoundError: Path does not exist: {pdf_path}")
        raise FileNotFoundError(f"Path does not exist: {pdf_path}")

    if not os.path.isfile(pdf_path):
        logger.error(f"IsADirectoryError: Expected a file but found a directory: {pdf_path}")
        raise IsADirectoryError(f"Expected a file but found a directory: {pdf_path}")

    if not pdf_path.lower().endswith(".pdf"):
        logger.error(f"ValueError: Not a PDF file: {pdf_path}")
        raise ValueError(f"Not a PDF file: {pdf_path}")

    if not os.access(pdf_path, os.R_OK):
        logger.error(f"PermissionError: File is not readable: {pdf_path}")
        raise PermissionError(f"File is not readable: {pdf_path}")