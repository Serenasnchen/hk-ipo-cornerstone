"""Preliminary event study: price moves around the 6-month cornerstone lock-up expiry.

Usage:
    .venv\\Scripts\\python src\\lockup_event.py data\\hk_ipo_capiq.csv raw\\yahoo\\2026-11-18_yahoo_daily_close.csv data\\ipo_panel_capiq.csv

For each IPO:
  listing_date   first Yahoo trading day after the Capital IQ offer (pricing) date
  ret_1d_yahoo   first close / offer price - 1
  expiry_day     first trading day on/after listing_date + 6 calendar months
  car_m10_p10    market-adjusted return (stock minus Hang Seng) from 10 trading days
                 before to 10 trading days after expiry_day
  car_m5_p5      same, +/- 5 trading days
  pre_m20_m1     market-adjusted return over the 20 trading days before expiry

This is a first look, not a final specification: no risk adjustment beyond the index,
and Capital IQ's investor count is only a rough proxy for cornerstone line-ups.
"""
import sys

import numpy as np
import pandas as pd

R1 = "Equity Offering Values - 1 Day Return (%)"
PX = "Price Per Share (HKD, Historical rate)"
REFORM = pd.Timestamp("2025-08-04")  # HKEX IPO price-discovery reform: listing documents published on/after this date


def window_return(series: pd.Series, i0: int, i1: int) -> float:
    if i0 < 0 or i1 >= len(series):
        return np.nan
    return series.iloc[i1] / series.iloc[i0] - 1


def build_panel(ipos: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    wide = prices.pivot_table(index="date", columns="symbol", values="close").sort_index()
    wide.index = pd.to_datetime(wide.index)
    hsi = wide["^HSI"].dropna()
    rows = []
    for _, r in ipos.iterrows():
        sym = str(r["ticker"]).lstrip("0").zfill(4) + ".HK"
        rec = {"ticker": r["ticker"], "issuer": r["Target/Issuer"], "offer_date": r["offer_date"],
               "offer_price": r[PX], "ret_1d_capiq": r[R1] / 100 if pd.notna(r[R1]) else np.nan,
               "n_investors_capiq": r["n_investors"], "industry": r["Primary Industry [Target/Issuer]"]}
        if sym not in wide:
            rows.append(rec | {"note": "no Yahoo data"})
            continue
        s = wide[sym].dropna()
        s = s[s.index > pd.Timestamp(r["offer_date"])]
        if s.empty:
            rows.append(rec | {"note": "no trading after offer date"})
            continue
        listing = s.index[0]
        rec |= {"listing_date": listing.date().isoformat(), "ret_1d_yahoo": s.iloc[0] / r[PX] - 1,
                "post_reform": listing >= REFORM}
        expiry_target = listing + pd.DateOffset(months=6)
        after = s.index[s.index >= expiry_target]
        if len(after) == 0 or after[0] - expiry_target > pd.Timedelta(days=10):
            rows.append(rec | {"note": "lock-up not yet expired"})
            continue
        k = s.index.get_loc(after[0])
        m = hsi.reindex(s.index).ffill()
        rec |= {
            "expiry_day": after[0].date().isoformat(),
            "ret_to_expiry": s.iloc[k] / r[PX] - 1,
            "car_m10_p10": window_return(s, k - 10, k + 10) - window_return(m, k - 10, k + 10),
            "car_m5_p5": window_return(s, k - 5, k + 5) - window_return(m, k - 5, k + 5),
            "pre_m20_m1": window_return(s, k - 20, k - 1) - window_return(m, k - 20, k - 1),
        }
        rows.append(rec)
    return pd.DataFrame(rows)


def summarize(p: pd.DataFrame) -> None:
    def line(label, g, col):
        x = g[col].dropna()
        if len(x):
            print(f"  {label:32s} n={len(x):3d} mean={x.mean():7.1%} median={x.median():7.1%} share<0={np.mean(x < 0):5.1%}")

    has = p["ret_1d_yahoo"].notna() & p["ret_1d_capiq"].notna()
    diff = (p.loc[has, "ret_1d_yahoo"] - p.loc[has, "ret_1d_capiq"]).abs()
    print(f"First-day return, Yahoo vs Capital IQ: {int((diff < 0.005).sum())}/{int(has.sum())} agree within 0.5pp;"
          f" {int((diff >= 0.005).sum())} differ")
    print("\nFirst-day return (Yahoo):")
    line("all", p, "ret_1d_yahoo")
    line("listed before reform", p[p.post_reform == False], "ret_1d_yahoo")
    line("listed after reform", p[p.post_reform == True], "ret_1d_yahoo")
    print("\nAround 6-month lock-up expiry (market-adjusted):")
    for col in ["pre_m20_m1", "car_m5_p5", "car_m10_p10"]:
        line(col, p, col)
    print("\nAround expiry, by Capital IQ investor count (rough proxy):")
    line("0 investors listed", p[p.n_investors_capiq == 0], "car_m10_p10")
    line("1-4", p[p.n_investors_capiq.between(1, 4)], "car_m10_p10")
    line("5+", p[p.n_investors_capiq >= 5], "car_m10_p10")
    print("\nReturn from offer price to expiry day:")
    line("all", p, "ret_to_expiry")


if __name__ == "__main__":
    ipos = pd.read_csv(sys.argv[1], dtype={"ticker": str})
    prices = pd.read_csv(sys.argv[2])
    panel = build_panel(ipos, prices)
    panel.to_csv(sys.argv[3], index=False)
    print(f"panel: {len(panel)} IPOs -> {sys.argv[3]}\n")
    summarize(panel)
