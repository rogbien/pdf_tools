import os
import logging
from pypdf import PdfReader
from .utils import parse_pdf_date
# import pandas as pd

logger = logging.getLogger(__name__)

def extract_pdf_metadata(pdf_path):
    logger.info(f"Processing PDF: {pdf_path}")

    try:
        size_bytes = os.path.getsize(pdf_path)
        size_mb = round(size_bytes / (1024 * 1024), 3)

        reader = PdfReader(pdf_path)
        pages = len(reader.pages)

        metadata = reader.metadata or {}

        # Taking raw date returned by PDF
        created_raw = metadata.get("/CreationDate")
        mod_raw = metadata.get("/ModDate")

        # Converting raw date into yyyy-mm-dd hh:mm:ss date format
        created = parse_pdf_date(created_raw)
        modified = parse_pdf_date(mod_raw)

        # Extracting just the file name from the full path
        filename = os.path.basename(pdf_path)
        # Extracting directory of the file
        file_location = os.path.dirname(pdf_path)

        return {
            "file_name": filename,
            "file_path": file_location,
            "size_mb": size_mb,
            "pages": pages,
            "title": metadata.get("/Title"),
            # "author": metadata.get("/Author"),
            # "creator": metadata.get("/Creator"),
            # "producer": metadata.get("/Producer"),
            "created": created,
            "modified": modified,
            "status": "OK"
        }

    except Exception as e:
        logger.error(f"Error processing {pdf_path}: {e}")
        return {
            "file_name": os.path.basename(pdf_path),
            "file_path": pdf_path,
            "size_mb": None,
            "pages": None,
            "title": None,
            # "author": None,
            # "creator": None,
            # "producer": None,
            "created": None,
            "modified": None,
            "status": f"ERROR: {str(e)}"
        }

def scan_pdf_folder(abs_folder_path, recursive=True):
    folder_path = os.path.abspath(abs_folder_path)
    logger.info(f"Scanning folder: {folder_path} (recursive={recursive})")

    pdf_files = []

    if recursive:
        for root, _, files in os.walk(folder_path):
            for f in files:
                if f.lower().endswith(".pdf"):
                    pdf_files.append(os.path.join(root, f))
    else:
        for f in os.listdir(folder_path):
            if f.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(folder_path, f))

    logger.info(f"Found {len(pdf_files)} PDF files")

    return [extract_pdf_metadata(pdf) for pdf in pdf_files]
    # results = [extract_pdf_metadata(pdf) for pdf in pdf_files]
    # return pd.DataFrame(results)

