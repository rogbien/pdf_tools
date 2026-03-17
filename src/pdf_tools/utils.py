# Helpers (size formatting, error handling)

from datetime import datetime
import re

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

