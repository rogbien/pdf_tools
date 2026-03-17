import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE_DIR = "substack_profile"


def extract_article_metadata(page):
    title = page.title() or "Article"

    # Try to get nicer title, author, date from the DOM
    js = """
    () => {
        const getText = (sel) => {
            const el = document.querySelector(sel);
            return el ? el.textContent.trim() : null;
        };

        const titleCandidates = [
            'h1',
            'h1[data-testid="post-title"]',
            'header h1',
            'div[data-testid="post-title"]'
        ];
        let niceTitle = null;
        for (const sel of titleCandidates) {
            const t = getText(sel);
            if (t && t.length > 5) { niceTitle = t; break; }
        }

        const authorCandidates = [
            '[data-testid="post-author-name"]',
            'a[href*="/@"]',
            'header a',
        ];
        let author = null;
        for (const sel of authorCandidates) {
            const a = getText(sel);
            if (a && a.length > 2 && a.length < 80) { author = a; break; }
        }

        const dateCandidates = [
            'time',
            'time[datetime]',
            '[data-testid="post-published-time"]',
        ];
        let date = null;
        for (const sel of dateCandidates) {
            const d = getText(sel);
            if (d && d.length > 3 && d.length < 80) { date = d; break; }
        }

        return {
            title: niceTitle || document.title || "Article",
            author: author,
            date: date
        };
    }
    """
    meta = page.evaluate(js)
    return meta.get("title") or title, meta.get("author"), meta.get("date")


def extract_article_html(page):
    # Try common Substack content containers
    selectors = [
        "div.post-body",
        "div.body.markup",
        "div[data-testid='post-body']",
        "main",
        "div.pencraft",
        "article",
    ]

    for sel in selectors:
        els = page.query_selector_all(sel)
        if els:
            # Join all matching blocks
            parts = []
            for el in els:
                html = el.inner_html()
                if html and html.strip():
                    parts.append(html)
            if parts:
                return "\n\n".join(parts)

    # Fallback: whole body
    return page.inner_html("body")


def build_reader_html(article_html: str, title: str, author: str | None, date: str | None):
    header_bits = []

    if title:
        header_bits.append(f'<h1 class="article-title">{title}</h1>')

    meta_line = []
    if author:
        meta_line.append(author)
    if date:
        meta_line.append(date)

    if meta_line:
        header_bits.append(
            f'<div class="article-meta">{" · ".join(meta_line)}</div>'
        )

    header_html = "\n".join(header_bits)

    return f"""
<!DOCTYPE html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>{title}</title>
    <style>
      :root {{
        color-scheme: light;
      }}
      body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
        max-width: 1000px;
        margin: 40px auto;
        padding: 0 24px 48px;
        background: #ffffff;
        color: #111111;
        line-height: 1.6;
        font-size: 16px;
      }}
      .article-title {{
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 8px;
      }}
      .article-meta {{
        font-size: 14px;
        color: #666666;
        margin-bottom: 32px;
      }}
      h1, h2, h3, h4 {{
        font-weight: 600;
        line-height: 1.3;
        margin-top: 28px;
        margin-bottom: 12px;
      }}
      h2 {{
        font-size: 24px;
      }}
      h3 {{
        font-size: 20px;
      }}
      p {{
        margin: 0 0 14px 0;
      }}
      ul, ol {{
        margin: 0 0 16px 24px;
      }}
      li {{
        margin-bottom: 6px;
      }}
      img {{
        max-width: 100%;
        height: auto;
        display: block;
        margin: 18px auto;
      }}
      pre {{
        background: #f5f5f5;
        padding: 12px 14px;
        border-radius: 6px;
        overflow-x: auto;
        font-family: "Fira Code", Menlo, Consolas, monospace;
        font-size: 13px;
        line-height: 1.5;
        margin: 18px 0;
      }}
      code {{
        font-family: "Fira Code", Menlo, Consolas, monospace;
        font-size: 13px;
      }}
      a {{
        color: #0b63ce;
        text-decoration: none;
      }}
      a:hover {{
        text-decoration: underline;
      }}
      blockquote {{
        border-left: 3px solid #dddddd;
        padding-left: 12px;
        margin-left: 0;
        color: #555555;
      }}
      hr {{
        border: none;
        border-top: 1px solid #e0e0e0;
        margin: 24px 0;
      }}
      /* Remove obvious Substack UI remnants if they sneak in */
      [data-testid*="comments"],
      [data-testid*="discussion"],
      [data-testid*="subscribe"],
      footer {{
        display: none !important;
      }}
    </style>
  </head>
  <body>
    {header_html}
    {article_html}
  </body>
</html>
    """.strip()

def init_profile(url: str):
    print(f"[init] Launching persistent context at '{PROFILE_DIR}'...")
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
        )

        page = browser.new_page()
        page.set_viewport_size({"width": 1200, "height": 800})

        print(f"[init] Opening: {url}")
        page.goto(url, wait_until="networkidle")

        print(
            "\n[init] In the browser window:\n"
            "  1. Log in to Substack if needed.\n"
            "  2. Dismiss any popups.\n"
            "  3. Scroll through the article once.\n"
            "  4. Close the browser window when you're done.\n"
        )
        input("[init] Press Enter here AFTER you close the browser window...")

        browser.close()
        print("[init] Profile initialized. Future runs will reuse this state.")


def url_to_pdf(url: str, output_path: str):
    output_file = Path(output_path)

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=True,
        )
        page = browser.new_page()
        page.set_viewport_size({"width": 1200, "height": 800})

        print(f"[run] Loading page: {url}")
        page.goto(url, wait_until="networkidle")

        print("[run] Extracting article metadata...")
        title, author, date = extract_article_metadata(page)

        print("[run] Extracting article HTML...")
        article_html = extract_article_html(page)

        print("[run] Building reader-mode HTML...")
        reader_html = build_reader_html(article_html, title, author, date)

        print("[run] Rendering reader-mode page in a fresh tab...")
        reader_page = browser.new_page()
        reader_page.set_viewport_size({"width": 1200, "height": 800})
        reader_page.set_content(reader_html, wait_until="load")

        print(f"[run] Generating PDF: {output_file}")
        reader_page.pdf(
            path=str(output_file),
            format="A4",
            print_background=True,
            margin={"top": "20mm", "bottom": "20mm", "left": "15mm", "right": "15mm"},
            scale=0.9,
        )

        browser.close()
        print("[run] Done.")


def main():
    parser = argparse.ArgumentParser(
        description="Convert Substack articles into clean reader-mode PDFs using a persistent profile."
    )
    parser.add_argument("url", nargs="?", help="Substack article URL")
    parser.add_argument("output", nargs="?", help="Output PDF path, e.g., article.pdf")
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize persistent profile (log in / dismiss popups once).",
    )

    args = parser.parse_args()

    if args.init:
        if not args.url:
            print("Usage for init: python substack_pdf.py --init <url>")
            return
        init_profile(args.url)
    else:
        if not args.url or not args.output:
            print("Usage: python substack_pdf.py <url> <output.pdf>")
            return
        url_to_pdf(args.url, args.output)


if __name__ == "__main__":
    main()