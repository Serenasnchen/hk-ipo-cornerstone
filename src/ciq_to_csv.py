"""Convert the Capital IQ transaction-screening export (.xls) into a clean CSV.

Usage:
    .venv\\Scripts\\python src\\ciq_to_csv.py raw\\capiq\\2026-11-18_capiq_hk_ipo_screen.xls data\\hk_ipo_capiq.csv

Output columns keep Capital IQ's names, plus a few derived fields:
    ticker      HKEX stock code, e.g. "6935"
    offer_date  ISO date of the public offering
    n_investors number of names in Capital IQ's "Buyers/Investors" field
"""
import csv
import re
import sys

import xlrd

HEADER_ROW = 7  # the export has a title block above the header


def convert(src: str, dst: str) -> int:
    wb = xlrd.open_workbook(src)
    sh = wb.sheet_by_name("Screening")
    header = [str(sh.cell_value(HEADER_ROW, c)).replace("\n", " ").strip() for c in range(sh.ncols)]

    rows = []
    for r in range(HEADER_ROW + 1, sh.nrows):
        values = []
        for c in range(sh.ncols):
            cell = sh.cell(r, c)
            v = cell.value
            if cell.ctype in (xlrd.XL_CELL_NUMBER, xlrd.XL_CELL_DATE) and "Date" in header[c] and 20000 < v < 60000:
                v = xlrd.xldate.xldate_as_datetime(v, wb.datemode).date().isoformat()
            values.append(str(v).replace("\n", " ").strip())
        row = dict(zip(header, values))
        if not row.get("CIQ Transaction ID", "").startswith("IQTR"):
            continue  # skip footer / blank rows
        m = re.search(r"SEHK:(\d+)", row.get("Issue Exchange:Ticker", "") or row.get("Exchange:Ticker", ""))
        row["ticker"] = m.group(1) if m else ""
        row["offer_date"] = row.get("Public Offerings Offer Date", "")
        investors = row.get("Buyers/Investors", "")
        row["n_investors"] = 0 if investors in ("", "-") else len([x for x in investors.split(";") if x.strip()])
        rows.append(row)

    fields = header + ["ticker", "offer_date", "n_investors"]
    with open(dst, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    n = convert(sys.argv[1], sys.argv[2])
    print(f"wrote {n} IPOs to {sys.argv[2]}")
