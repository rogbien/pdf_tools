import argparse
import logging
import os
import pandas as pd
from rich.table import Table
from rich.console import Console
from .scanner import scan_pdf_folder
from .config import load_config
from .logging_setup import setup_logging
# from rich_tools import df_to_table

console = Console()

def parse_args():
    """Parse CLI arguments for the PDF scanning tool.

    Returns:
        argparse.Namespace: Parsed command-line arguments containing:
            - folder (str): Path to folder containing PDFs.
            - output (str): Output file path (.csv or .xlsx).
            - recursive (bool): Whether to scan subfolders.
    """
    parser = argparse.ArgumentParser(
        description="Scan PDFs in a folder; report size, pages, and metadata; export results to CSV or Excel."
    )

    parser.add_argument("folder", type=str, help="Absolute path to the folder containing PDFs")

    parser.add_argument(
        "-o", "--output",
        type=str,
        required=True,
        help="Absolute path to output file (.csv or .xlsx)"
    )

    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Scan folders recursively"
    )

    return parser.parse_args()

def validate_paths(folder_path: str, output_path: str):
    """Validate input folder and output file path.

    Args:
        folder_path (str): Absolute path to the folder to scan.
        output_path (str): Absolute path to the output file.

    Raises:
        FileNotFoundError: If the folder does not exist.
        ValueError: If the output file extension is not .csv or .xlsx.
    """
    if not os.path.exists(folder_path):
        logging.error(f"FileNotFoundError: Folder does not exist: {folder_path}")
        raise FileNotFoundError(f"Folder does not exist: {folder_path}")

    if not (output_path.lower().endswith(".csv") or output_path.lower().endswith(".xlsx")):
        logging.error("ValueError: Output file must end with .csv or .xlsx")
        raise ValueError("Output file must end with .csv or .xlsx")

def export_results(df: pd.DataFrame, output_path: str):
    """Export scan results to CSV or Excel.

    Args:
        df (pd.DataFrame): DataFrame containing scan results.
        output_path (str): Destination file path (.csv or .xlsx).

    Raises:
        ValueError: If the output extension is unsupported.
    """
    if os.path.exists(output_path):
        logging.info(f"Overwriting existing file: {output_path}")
        os.remove(output_path)

    if output_path.lower().endswith(".csv"):
        df.to_csv(output_path, index=False)
    elif output_path.lower().endswith(".xlsx"):
        df.to_excel(output_path, index=False)
    else:
        raise ValueError("Output file must end with .csv or .xlsx")

    logging.info(f"Results exported to {output_path}")

def render_preview(results: list[dict], limit: int = 20):
    """Render a Rich table preview of scan results.

    Args:
        results (list[dict]): List of PDF scan result dictionaries.
        limit (int, optional): Number of rows to preview. Defaults to 20.

    Returns:
        Table: A Rich Table object (useful for testing).
    """
    table = Table(title="PDF Scan Results (Preview)")
    table.add_column("File Name")
    table.add_column("Size (MB)")
    table.add_column("Pages")
    table.add_column("Created")
    table.add_column("Status")

    for r in results[:limit]:
        table.add_row(
            r.get("file_name", ""),
            str(r.get("size_mb", "")),
            str(r.get("pages", "")),
            str(r.get("created", "")),
            r.get("status", "")
        )

    console.print(table)
    return table

def main():

    args = parse_args()

    # Load config + initialize logging
    config = load_config()
    setup_logging(config)

    logging.info("Starting PDF scan")

    abs_folder_path = os.path.abspath(args.folder)
    output_path = os.path.abspath(args.output)

    validate_paths(abs_folder_path, output_path)

    # Scan PDFs
    results = scan_pdf_folder(abs_folder_path, recursive=args.recursive)
    df = pd.DataFrame(results)

    # Export
    export_results(df, output_path)
    console.print(f"[green]Output saved to:[/green] {output_path}")

    # Preview table
    render_preview(results)

