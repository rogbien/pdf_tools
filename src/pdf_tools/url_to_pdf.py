import argparse
from playwright.sync_api import sync_playwright

def url_to_pdf(url: str, output_path: str):
    """
    Opens Webpage of the input URL in a Chrome window and waits for user action. 
    Once User presses enter, converts the content of the web page into PDF and save the file as the name passed as input.

    The approach is:
    - open a real Chromium window
    - close/ignore anything you don’t want (if it ever appears)
    - scroll so lazy content loads
    - press Enter in the terminal
    - the script captures a perfect PDF of that exact state

    Args:
        url (str): URL of the web page to be converted
        output_path (str): Location and name of PDF 
    """

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # visible browser
        page = browser.new_page(
            viewport={"width": 1100, "height": 720},  # a bit narrower
            device_scale_factor=1.0,
        )

        print(f"Opening page: {url}")
        page.goto(url, wait_until="networkidle")

        print(
            "\n>>> In the browser window:\n"
            "1. Close any popup if you see one.\n"
            "2. Zoom OUT once if needed (Ctrl + -) so everything fits nicely.\n"
            "3. Scroll through the whole article so all content loads.\n"
            "4. Make sure the page looks exactly how you want it in the PDF.\n"
        )
        input("When you're ready, come back here and press Enter to generate the PDF...")

        print(f"Generating PDF: {output_path}")
        page.pdf(
            path=output_path,
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "20mm", "bottom": "20mm", "left": "15mm", "right": "15mm"},
            scale=0.9,  # slightly shrink to avoid right truncation
        )

        browser.close()
        print("Done.")

def main():
    parser = argparse.ArgumentParser(
        description="Interactively capture a webpage as a high-fidelity PDF using Playwright."
    )
    parser.add_argument("url", help="The webpage URL to convert")
    parser.add_argument("output", help="Output PDF file path, e.g., article.pdf")

    args = parser.parse_args()
    url_to_pdf(args.url, args.output)

if __name__ == "__main__":
    main()
