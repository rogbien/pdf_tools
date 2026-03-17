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

def main():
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

    args = parser.parse_args()

    # Load config + initialize logging
    config = load_config()
    setup_logging(config)

    logging.info("Starting PDF scan")

    abs_folder_path = os.path.abspath(args.folder)
    output_path = os.path.abspath(args.output)

    results = scan_pdf_folder(abs_folder_path, recursive=args.recursive)

    # table = df_to_table(results_df, title="PDF Scan Results")
    df = pd.DataFrame(results)

    # Overwrite output file
    if os.path.exists(output_path):
        logging.info(f"Overwriting existing file: {output_path}")
        os.remove(output_path)

    # Export logic
    if output_path.lower().endswith(".csv"):
        df.to_csv(output_path, index=False)
    elif output_path.lower().endswith(".xlsx"):
        df.to_excel(output_path, index=False)
    else:
        raise ValueError("Output file must end with .csv or .xlsx")

    console.print(f"[green]Output saved to:[/green] {output_path}")

    # Pretty table preview
    table = Table(title="PDF Scan Results (Preview)")
    table.add_column("File Name")
    table.add_column("Size (MB)")
    table.add_column("Pages")
    # table.add_column("Author")
    table.add_column("Created")
    table.add_column("Status")

    for r in results[:20]:  # preview first 20
        table.add_row(
            r["file_name"],
            str(r["size_mb"]),
            str(r["pages"]),
            # str(r["author"]),
            str(r["created"]),
            r["status"]
        )

    console.print(table)

