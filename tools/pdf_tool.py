# tools/pdf_tool.py

import fitz        # this is pymupdf — imported as fitz
import requests
import tempfile
import os


def extract_text_from_pdf(url: str) -> str:
    """
    Takes a PDF URL
    Downloads it, extracts text, returns as string
    """

    print(f"PDF Tool: Downloading {url[:60]}...")

    try:
        # step 1 — download the PDF
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # step 2 — save to a temporary file
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(response.content)
            tmp_path = tmp.name

        # step 3 — open with pymupdf and extract text
        doc = fitz.open(tmp_path)

        text = ""
        for page_num in range(min(len(doc), 10)):  # max 10 pages
            page = doc[page_num]
            text += page.get_text()

        doc.close()

        # step 4 — clean up temp file
        os.remove(tmp_path)

        print(f"PDF Tool: Extracted {len(text)} characters")
        return text.strip()

    except Exception as e:
        print(f"PDF Tool Error: {e}")
        return ""