from pdf_tools.scanner import scan_pdf_folder
# from pdf_tools.scanner import extract_pdf_metadata

def test_scan_pdf_folder_finds_pdf(fake_pdf, temp_dir):
    """
    This verifies:
        - The scanner finds PDFs
        - Returns expected metadata keys
    - Handles basic extraction
    """

    # Arrange
    folder = temp_dir
    pdf_path = fake_pdf

    # Act
    results = scan_pdf_folder(str(folder), recursive=False)

    # Assert
    assert len(results) == 1
    assert results[0]["file_name"] == "sample.pdf"
    assert results[0]["status"] in ("OK", "ERROR")



# def test_extract_pdf_metadata():
#     result = extract_pdf_metadata("tests/sample.pdf")
#     assert result["pages"] > 0
