import pandas as pd
import pytest
from rich.table import Table

from pdf_tools.cli import validate_paths, export_results, render_preview

def test_validate_paths_success(tmp_path):
    folder = tmp_path / "pdfs"
    folder.mkdir()

    output = tmp_path / "out.csv"

    validate_paths(str(folder), str(output))  # Should not raise

def test_validate_paths_missing_folder(tmp_path):
    output = tmp_path / "out.csv"

    with pytest.raises(FileNotFoundError):
        validate_paths("nonexistent_folder", str(output))

@pytest.mark.parametrize("ext", [".txt", ".json", ".pdf"])
def test_validate_paths_bad_extension(tmp_path, ext):
    folder = tmp_path / "pdfs"
    folder.mkdir()

    output = tmp_path / f"out{ext}"

    with pytest.raises(ValueError):
        validate_paths(str(folder), str(output))

def test_export_results_csv(tmp_path):
    df = pd.DataFrame({"a": [1, 2]})
    output = tmp_path / "out.csv"

    export_results(df, str(output))

    assert output.exists()
    loaded = pd.read_csv(output)
    assert loaded.equals(df)

def test_export_results_excel(tmp_path):
    df = pd.DataFrame({"a": [1, 2]})
    output = tmp_path / "out.xlsx"

    export_results(df, str(output))

    assert output.exists()
    loaded = pd.read_excel(output)
    assert loaded.equals(df)

def test_export_results_overwrite(tmp_path):
    df = pd.DataFrame({"a": [1]})
    output = tmp_path / "out.csv"

    # Create an existing file
    output.write_text("old content")

    export_results(df, str(output))

    loaded = pd.read_csv(output)
    assert loaded.equals(df)

def test_render_preview_returns_table():
    results = [
        {"file_name": "a.pdf", "size_mb": 1.2, "pages": 10, "created": "2024-01-01", "status": "OK"},
        {"file_name": "b.pdf", "size_mb": 2.5, "pages": 5, "created": "2024-01-02", "status": "OK"},
    ]

    table = render_preview(results, limit=1)

    assert isinstance(table, Table)
    assert len(table.rows) == 1
    assert table.title == "PDF Scan Results (Preview)"

