"""Build the IPO universe from HKEXnews: every Main Board allotment-results announcement for a new listing.

Usage:
    .venv\\Scripts\\python src\\build_universe.py 2023-01-01 2026-11-18 data\\universe_hkex.csv

An IPO is kept when its allotment-results title mentions the offer price or a global offering
(this drops rights issues, open offers and placings, which share the same category).
Output: one row per stock code with the announcement date and PDF link.
"""
import re
import sys

import pandas as pd

import hkex

KEEP = re.compile(r"(?:OFFER PRICE|GLOBAL OFFERING|HONG KONG PUBLIC OFFERING|SHARE OFFER|ALLOTMENT RESULTS)", re.I)
DROP = re.compile(r"(?:RIGHTS ISSUE|OPEN OFFER|GENERAL MANDATE|PLACING OF NEW|SHARE AWARD|BONUS|CONVERTIBLE|"
                  r"PREFERENCE|SCRIP|CLARIFICATION|SUPPLEMENTAL|CORRECTION|EXERCISE OF THE OVER-ALLOTMENT|"
                  r"STABILI[SZ]ATION|LAPSE OF THE OVER)", re.I)


def months(start: str, end: str):
    s = pd.Timestamp(start)
    e = pd.Timestamp(end)
    while s <= e:
        m_end = min(s + pd.offsets.MonthEnd(0), e)
        yield s.strftime("%Y%m%d"), m_end.strftime("%Y%m%d")
        s = m_end + pd.Timedelta(days=1)


def collect(start: str, end: str) -> pd.DataFrame:
    t1, g, t2 = hkex.ALLOTMENT_RESULTS
    rows = []
    for a, b in months(start, end):
        res = hkex.search(-1, a, b, t1code=t1, t2Gcode=g, t2code=t2, rows=500) or []
        if len(res) >= 500:
            raise RuntimeError(f"too many results in {a}-{b}; split the window")
        for r in res:
            rows.append({
                "announce_time": r.get("DATE_TIME"), "stock_code": r.get("STOCK_CODE", "").split("<br/>")[0],
                "stock_name": r.get("STOCK_NAME", "").split("<br/>")[0],
                "title": re.sub(r"\s+", " ", r.get("TITLE", "")), "file_link": r.get("FILE_LINK"),
                "file_info": r.get("FILE_INFO"),
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = collect(sys.argv[1], sys.argv[2])
    df["is_ipo"] = df["title"].str.contains(KEEP) & ~df["title"].str.contains(DROP)
    df["is_gem"] = df["stock_code"].str.zfill(5).str.startswith("08")  # GEM codes are 08xxx
    df["is_ipo"] &= ~df["is_gem"]
    ipo = df[df["is_ipo"]].copy()
    ipo["announce_date"] = pd.to_datetime(ipo["announce_time"], format="%d/%m/%Y %H:%M").dt.date
    # keep the first allotment-results announcement per stock (later ones are usually corrections or supplements)
    ipo = ipo.sort_values("announce_date").drop_duplicates("stock_code", keep="first")
    ipo.to_csv(sys.argv[3], index=False)
    print(f"all allotment-category filings: {len(df)}; IPO allotment results kept: {len(ipo)}")
    print(ipo.groupby(pd.to_datetime(ipo['announce_date']).dt.year).size().to_dict())
    print("titles dropped (sample):", df.loc[~df["is_ipo"], "title"].str[:60].value_counts().head(8).to_dict())
