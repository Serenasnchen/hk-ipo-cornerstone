"""Locate the CORNERSTONE INVESTORS chapter in an HKEX prospectus PDF.

HK prospectuses print the chapter name as a running header or footer on every
page of the chapter (layouts differ by printer), so we keep pages whose first
or last few lines contain "CORNERSTONE INVESTORS".

Usage:
    .venv\\Scripts\\python src\\cornerstone_section.py path\\to\\prospectus.pdf
"""
import re
import sys

import pymupdf


def cornerstone_pages(pdf_path: str) -> list[tuple[int, str]]:
    doc = pymupdf.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        lines = text.strip().splitlines()
        edges = "\n".join(lines[:4] + lines[-4:]).upper()
        # chapter titles vary: "CORNERSTONE INVESTORS", "CORNERSTONE INVESTOR", "CORNERSTONE PLACING"
        if re.search(r"^\s*(THE )?CORNERSTONE (INVESTORS?|PLACING)\s*$", edges, re.M):
            pages.append((i + 1, text))  # 1-based page numbers, as a reader would cite them
    return pages


if __name__ == "__main__":
    for num, text in cornerstone_pages(sys.argv[1]):
        print(f"===== PDF page {num} =====")
        print(text)
