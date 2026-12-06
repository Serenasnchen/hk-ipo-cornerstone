"""Small helpers for public HKEXnews endpoints.

- stock_id(code):        HKEXnews internal stockId for a listed stock code
- listing_documents():   listing-document filings (prospectuses etc.) for a stock
- download(url, path):   save a filing PDF
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en"}
BASE = "https://www1.hkexnews.hk"


def _get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def stock_id(code: str) -> dict:
    """Return {'stockId', 'code', 'name'} for an HKEX stock code like '2681'."""
    code = code.zfill(5)
    url = f"{BASE}/search/prefix.do?&callback=callback&lang=EN&type=A&name={code}&market=SEHK"
    txt = _get(url).decode("utf-8", "replace")
    payload = json.loads(re.search(r"callback\((.*)\);?\s*$", txt, re.S).group(1))
    for s in payload.get("stockInfo", []):
        if s.get("code") == code:
            return {"stockId": s["stockId"], "code": s["code"], "name": s.get("name", "")}
    raise LookupError(f"no HKEXnews stockId for {code}")


# Document category codes (from https://www1.hkexnews.hk/ncms/script/eds/tiertwo_e.json)
ALLOTMENT_RESULTS = ("10000", "5", "15100")      # Announcements and Notices > New Listings > Allotment Results
OFFER_FOR_SUBSCRIPTION = ("30000", "-1", "30700")  # Listing Documents > Offer for Subscription (prospectuses)


def search(stock: int, from_date: str, to_date: str, t1code: str = "-2", title: str = "", rows: int = 200,
           t2Gcode: str = "-2", t2code: str = "-2") -> list:
    """Title search on HKEXnews. Dates as YYYYMMDD. Use stock=-1 with category codes for a market-wide search."""
    q = {
        "sortDir": "0", "sortByOptions": "DateTime", "category": "0", "market": "SEHK",
        "stockId": str(stock), "documentType": "-1", "fromDate": from_date, "toDate": to_date,
        "title": title, "searchType": "1", "t1code": t1code, "t2Gcode": t2Gcode, "t2code": t2code,
        "rowRange": str(rows), "lang": "E",
    }
    url = f"{BASE}/search/titleSearchServlet.do?" + urllib.parse.urlencode(q)
    d = json.loads(_get(url))
    res = d.get("result")
    return json.loads(res) if isinstance(res, str) else (res or [])


def download(file_link: str, path: str) -> str:
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = _get(BASE + file_link if file_link.startswith("/") else file_link, timeout=180)
    with open(path, "wb") as f:
        f.write(data)
    time.sleep(0.5)  # be polite to the server
    return path
