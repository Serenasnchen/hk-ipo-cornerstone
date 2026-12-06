"""Download daily prices or volumes from Yahoo Finance for every IPO in the sample, plus the Hang Seng Index.

Usage:
    .venv\\Scripts\\python src\\prices.py data\\universe_hkex.csv raw\\yahoo\\<date>_yahoo_daily_close_universe.csv
    .venv\\Scripts\\python src\\prices.py data\\universe_hkex.csv raw\\yahoo\\<date>_yahoo_daily_volume_universe.csv --field volume --end 2026-11-19

The input CSV needs a `stock_code` (HKEX universe) or `ticker` (Capital IQ export) column.
Output: long CSV with columns date, symbol, <field> (close = unadjusted close in HKD; volume = shares traded).
"""
import argparse

import pandas as pd
import yfinance as yf

INDEX = "^HSI"


def yahoo_symbol(ticker: str) -> str:
    return str(ticker).lstrip("0").zfill(4) + ".HK"


def download(tickers: list[str], start: str, end: str | None = None, field: str = "close") -> pd.DataFrame:
    symbols = sorted({yahoo_symbol(t) for t in tickers if str(t).strip()}) + [INDEX]
    raw = yf.download(symbols, start=start, end=end, auto_adjust=False, progress=False, group_by="column",
                      threads=True)
    long = raw[field.capitalize()].stack().rename(field).reset_index()
    long.columns = ["date", "symbol", field]
    return long


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("codes")
    ap.add_argument("out")
    ap.add_argument("--field", default="close", choices=["close", "volume"])
    ap.add_argument("--start", default="2023-01-01")
    ap.add_argument("--end", default=None, help="exclusive end date, e.g. 2026-11-19 to stop at 18 Nov")
    a = ap.parse_args()
    ipos = pd.read_csv(a.codes, dtype=str)
    col = "stock_code" if "stock_code" in ipos else "ticker"
    out = download(ipos[col].tolist(), start=a.start, end=a.end, field=a.field)
    out.to_csv(a.out, index=False)
    print(f"{out['symbol'].nunique()} symbols, {len(out)} rows -> {a.out}")
