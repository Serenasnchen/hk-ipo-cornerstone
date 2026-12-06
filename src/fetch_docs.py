"""Download allotment-results PDFs (and optionally prospectuses) for every IPO in the universe,
and save their text for extraction.

Usage:
    .venv\\Scripts\\python src\\fetch_docs.py allotment data\\universe_hkex.csv
    .venv\\Scripts\\python src\\fetch_docs.py prospectus data\\universe_hkex.csv

Outputs:
    raw/hkex/<code>/<file>.pdf               original PDFs (never edited)
    data/text/allotment/<code>.txt           page-tagged text: "=== page N ===" markers
    data/text/cornerstone/<code>.txt         cornerstone chapter of the prospectus only
    data/docs_<kind>.csv                     status per stock
"""
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pymupdf

import cornerstone_section
import hkex


def page_text(pdf_path: str) -> str:
    doc = pymupdf.open(pdf_path)
    return "".join(f"\n=== page {i + 1} ===\n" + p.get_text() for i, p in enumerate(doc))


SKIP_PARTS = re.compile(r"(identification|beneficiary owner|despatch|collection of share|refund)", re.I)


def multi_file_parts(index_link: str) -> list[tuple[str, str]]:
    """A 'Multi-Files' filing links to an .htm index of several PDFs (Cover, Summary, applicant lists...).
    Return (title, absolute link) for the parts that are not applicant lists."""
    html = hkex._get(hkex.BASE + index_link).decode("utf-8", "replace")
    base = index_link.rsplit("/", 1)[0]
    parts = []
    for m in re.finditer(r'<a[^>]*href="([^"]+\.pdf)"[^>]*>(.*?)</a>', html, re.S | re.I):
        title = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
        if not SKIP_PARTS.search(title):
            parts.append((title, f"{base}/{m.group(1)}"))
    return parts


def fetch_allotment(row) -> dict:
    code = str(row.stock_code).zfill(5)
    out = f"data/text/allotment/{code}.txt"
    try:
        if row.file_link.lower().endswith(".htm"):
            texts, pdfs = [], []
            for title, link in multi_file_parts(row.file_link):
                pdf = hkex.download(link, f"raw/hkex/{code}/{link.split('/')[-1]}")
                pdfs.append(pdf)
                texts.append(f"\n##### part: {title} #####\n" + page_text(pdf))
            text, pdf = "".join(texts), ";".join(pdfs)
        else:
            pdf = hkex.download(row.file_link, f"raw/hkex/{code}/{row.file_link.split('/')[-1]}")
            text = page_text(pdf)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        return {"stock_code": code, "status": "ok", "pdf": pdf, "text": out}
    except Exception as e:  # keep going; record the failure
        return {"stock_code": code, "status": f"error: {type(e).__name__}: {e}"}


def find_prospectus(code: str, announce_date: str) -> str | None:
    """Prospectus = the 'Offer for Subscription' listing document published up to 30 days before allotment results."""
    sid = hkex.stock_id(code)["stockId"]
    end = pd.Timestamp(announce_date)
    start = end - pd.Timedelta(days=30)
    t1, g, t2 = hkex.OFFER_FOR_SUBSCRIPTION
    res = hkex.search(sid, start.strftime("%Y%m%d"), end.strftime("%Y%m%d"), t1code=t1, t2Gcode=g, t2code=t2) or []
    if not res:  # fall back to any listing document
        res = [r for r in (hkex.search(sid, start.strftime("%Y%m%d"), end.strftime("%Y%m%d"), t1code="30000") or [])
               if r.get("FILE_LINK", "").lower().endswith(".pdf")]
    res = [r for r in res if r.get("FILE_LINK", "").lower().endswith(".pdf")]
    return res[-1]["FILE_LINK"] if res else None  # earliest (results are newest first)


def fetch_prospectus(row) -> dict:
    code = str(row.stock_code).zfill(5)
    out = f"data/text/cornerstone/{code}.txt"
    if os.path.exists(out):
        return {"stock_code": code, "status": "ok (cached)", "text": out}
    try:
        link = find_prospectus(code, str(row.announce_date))
        if not link:
            return {"stock_code": code, "status": "no prospectus found"}
        pdf = hkex.download(link, f"raw/prospectus/{code}/{link.split('/')[-1]}")
        pages = cornerstone_section.cornerstone_pages(pdf)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write("".join(f"\n=== page {n} ===\n{t}" for n, t in pages))
        return {"stock_code": code, "status": "ok" if pages else "no cornerstone chapter", "pdf": pdf,
                "text": out, "n_pages": len(pages)}
    except Exception as e:
        return {"stock_code": code, "status": f"error: {type(e).__name__}: {e}"}


if __name__ == "__main__":
    kind, universe = sys.argv[1], sys.argv[2]
    u = pd.read_csv(universe, dtype={"stock_code": str})
    fn = fetch_allotment if kind == "allotment" else fetch_prospectus
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(fn, u.itertuples()))
    r = pd.DataFrame(results)
    r.to_csv(f"data/docs_{kind}.csv", index=False)
    print(r["status"].str.split(":").str[0].value_counts().to_dict())
