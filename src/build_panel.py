"""Build the analysis panel: one row per IPO, joining
   - the HKEX universe (data/universe_hkex.csv)
   - LLM extractions of allotment announcements and prospectus cornerstone chapters
   - Yahoo daily closes (split-unadjusted here) and the Hang Seng Index
   - Capital IQ first-day prices as a cross-check (licensed; optional)

Usage:
    .venv\\Scripts\\python src\\build_panel.py --model claude-opus-5-5

Output: data/panel_ipo.csv and data/panel_events.csv (daily abnormal returns around lock-up expiry).
"""
import argparse
import glob
import json
import os
import re

import numpy as np
import pandas as pd
import yfinance as yf

PRICES = "raw/yahoo/2026-11-18_yahoo_daily_close_universe.csv"
SPLITS = "raw/yahoo/2026-11-18_yahoo_splits.csv"
VOLUME = "raw/yahoo/2026-12-02_yahoo_daily_volume_universe.csv"  # optional; adds abnormal-volume measures
REFORM = pd.Timestamp("2025-08-04")
WINDOW = 30  # trading days on each side of the lock-up expiry for the event panel


def yahoo_symbol(code: str) -> str:
    return str(code).lstrip("0").zfill(4) + ".HK"


def load_splits(symbols: list[str]) -> pd.DataFrame:
    """Yahoo split/bonus-share events. Cached to raw/ because Yahoo can change history."""
    if os.path.exists(SPLITS):
        return pd.read_csv(SPLITS, parse_dates=["date"])
    rows = []
    for s in symbols:
        sp = yf.Ticker(s).splits
        for d, ratio in sp.items():
            rows.append({"symbol": s, "date": pd.Timestamp(d).tz_localize(None).normalize(), "ratio": float(ratio)})
    df = pd.DataFrame(rows, columns=["symbol", "date", "ratio"])
    df.to_csv(SPLITS, index=False)
    return df


def unadjusted(close: pd.Series, splits: pd.DataFrame) -> pd.Series:
    """Yahoo closes are split-adjusted backwards. Undo it so prices before a split are in the
    original share units and can be compared with the offer price."""
    out = close.copy()
    for _, sp in splits.iterrows():
        out[out.index < sp["date"]] *= sp["ratio"]
    return out


def listing_date(announce_time: str, trading_days: pd.DatetimeIndex) -> pd.Timestamp | None:
    t = pd.to_datetime(announce_time, format="%d/%m/%Y %H:%M")
    start = t.normalize() if t.hour < 9 else t.normalize() + pd.Timedelta(days=1)  # evening announcements list next day
    after = trading_days[trading_days >= start]
    return after[0] if len(after) else None


def read_json_dir(path: str) -> dict:
    return {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(f"{path}/*.json")
            if re.match(r"\d{5}\.json$", os.path.basename(f))}


def investor_features(profile: dict | None) -> dict:
    if not profile or not profile.get("investors"):
        return {"n_profiled": 0}
    inv = pd.DataFrame(profile["investors"])
    f = {"n_profiled": len(inv)}
    for t in ["sovereign_or_national_state_fund", "local_government_or_soe_platform", "strategic_industry_corporate",
              "asset_manager_long_only", "hedge_fund", "private_equity_or_vc", "insurance", "broker_or_bank_affiliate",
              "family_office_or_individual", "other_or_unclear"]:
        f[f"share_{t}"] = float((inv["investor_type"] == t).mean())
    f["share_state"] = f["share_sovereign_or_national_state_fund"] + f["share_local_government_or_soe_platform"]
    f["share_related"] = float((inv["related_to_issuer"] == True).mean())  # noqa: E712
    f["share_foreign"] = float((~inv["domicile"].isin(["mainland_china", "hong_kong_or_macau", "unknown"])).mean())
    f["lockup_months_stated"] = profile.get("lockup_months")
    return f


def model_dir(model: str) -> str:
    return model.replace("/", "__").replace(":", "_")


def build(model: str, profile_model: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    u = pd.read_csv("data/universe_hkex.csv", dtype={"stock_code": str})
    u["code"] = u["stock_code"].str.zfill(5)
    px = pd.read_csv(PRICES, parse_dates=["date"]).dropna(subset=["close"])
    wide = px.pivot_table(index="date", columns="symbol", values="close").sort_index()
    hsi = wide["^HSI"].dropna()
    vol = None
    if os.path.exists(VOLUME):
        v = pd.read_csv(VOLUME, parse_dates=["date"]).dropna(subset=["volume"])
        vol = v.pivot_table(index="date", columns="symbol", values="volume").sort_index()
    days = hsi.index
    splits = load_splits([yahoo_symbol(c) for c in u["code"]])
    allot = read_json_dir(f"data/extract/allotment/{model_dir(model)}")
    if profile_model == "cascade":
        # Small-model-first cascade: Haiku for every chapter, replaced by Opus where Opus was run (chapters where
        # Haiku answered "other_or_unclear" for at least one investor, plus the 40-chapter comparison sample).
        prof = read_json_dir("data/extract/profiles/anthropic__claude-haiku-5.5")
        prof |= read_json_dir("data/extract/profiles/anthropic__claude-opus-5.5")
    else:
        prof = read_json_dir(f"data/extract/profiles/{model_dir(profile_model or model)}")
    capiq = None
    if os.path.exists("data/hk_ipo_capiq.csv"):  # licensed cross-check; the pipeline runs without it
        c = pd.read_csv("data/hk_ipo_capiq.csv", dtype={"ticker": str})
        capiq = c.set_index(c["ticker"].str.zfill(5))

    rows, events = [], []
    for _, r in u.iterrows():
        code, sym = r["code"], yahoo_symbol(r["code"])
        a = allot.get(code, {})
        rec = {"code": code, "name": r["stock_name"], "announce_time": r["announce_time"],
               "suffix_B": bool(re.search(r"-B$", str(r["stock_name"]))),
               "suffix_P": bool(re.search(r"-P$", str(r["stock_name"]))),
               "suffix_W": bool(re.search(r"-W", str(r["stock_name"]))),
               "extracted": bool(a)}
        text = open(f"data/text/allotment/{code}.txt", encoding="utf-8").read()
        rec["a_plus_h"] = bool(re.search(r"(Shanghai|Shenzhen) Stock Exchange", text)) and "A Share" in text
        if a:
            cs = a.get("cornerstones") or []
            offer_shares = a.get("offer_shares_total")
            cs_shares = sum(c["shares_allocated"] or 0 for c in cs)
            rec |= {
                "offer_price": a.get("offer_price_hkd"), "offer_shares": offer_shares,
                "proceeds_hkd_m": (a.get("offer_price_hkd") or np.nan) * (offer_shares or np.nan) / 1e6,
                "hk_multiple": a.get("hk_public_offer_subscription_multiple"),
                "intl_multiple": a.get("international_offer_subscription_multiple"),
                "clawback": a.get("reallocation_or_clawback_triggered"),
                "n_placees": a.get("number_of_international_placees"),
                "has_cornerstone": a.get("has_cornerstone_investors"),
                "n_cornerstones": len(cs),
                "cs_pct_offer": a.get("cornerstone_total_pct_of_offer_shares")
                if a.get("cornerstone_total_pct_of_offer_shares") is not None
                else (100 * cs_shares / offer_shares if offer_shares and cs_shares else (0.0 if not cs else np.nan)),
                "cs_pct_total_shares": sum(c["pct_of_total_issued_shares_after"] or 0 for c in cs) if cs else 0.0,
                "n_waiver_allottees": len(a.get("waiver_allottees") or []),
                "waiver_pct_offer": sum((w["pct_of_offer_shares"] or 0) for w in (a.get("waiver_allottees") or [])
                                        if not w["is_also_cornerstone"]),
                "top1_pct": a.get("top1_placee_pct_of_offer_shares"),
                "top25_pct": a.get("top25_placees_pct_of_offer_shares"),
            }
            dates = sorted({c["lockup_end_date"] for c in cs if c.get("lockup_end_date")})
            rec["lockup_end_extracted"] = dates[0] if dates else None
            rec["n_lockup_dates"] = len(dates)  # >1: cornerstones released in tranches or on different dates
        rec |= investor_features(prof.get(code))
        if sym not in wide or pd.isna(rec.get("offer_price", np.nan)):
            if capiq is not None and code in capiq.index and pd.isna(rec.get("offer_price", np.nan)):
                rec["offer_price"] = capiq.loc[code, "Price Per Share (HKD, Historical rate)"]
        if sym not in wide:
            rows.append(rec | {"note": "no prices"})
            continue
        ld = listing_date(r["announce_time"], days)
        s = wide[sym].dropna()
        s = s[s.index >= ld] if ld is not None else s.iloc[0:0]
        if s.empty or pd.isna(rec.get("offer_price", np.nan)):
            rows.append(rec | {"note": "no listing-day price or offer price"})
            continue
        # Two price series: `s` (Yahoo as delivered, internally consistent across splits) for event-window
        # returns, and `s_un` (split-unadjusted) for returns measured from the offer price.
        sp = splits[splits["symbol"] == sym]
        s_un = unadjusted(s, sp[sp["date"] > s.index[0]])
        ret_yahoo = s_un.iloc[0] / rec["offer_price"] - 1
        rec |= {"listing_date": s.index[0].date().isoformat(), "post_reform": s.index[0] >= REFORM,
                "first_close_yahoo": s_un.iloc[0], "ret_1d_yahoo": ret_yahoo,
                "split_after_listing": bool(len(sp[sp["date"] > s.index[0]]))}
        # First-day return: Capital IQ where available (professional source), except its known artifact of
        # recording 0% for recent listings; otherwise Yahoo. Disagreements are flagged.
        ret_capiq = np.nan
        if capiq is not None and code in capiq.index:
            ret_capiq = capiq.loc[code, "Equity Offering Values - 1 Day Return (%)"] / 100
        rec["ret_1d_capiq"] = ret_capiq
        if pd.notna(ret_capiq) and not (ret_capiq == 0 and abs(ret_yahoo) > 0.005):
            rec["ret_1d"], rec["ret_1d_source"] = ret_capiq, "capiq"
        else:
            rec["ret_1d"], rec["ret_1d_source"] = ret_yahoo, "yahoo"
        rec["price_conflict"] = bool(pd.notna(ret_capiq) and ret_capiq != 0 and abs(ret_yahoo - ret_capiq) > 0.05)
        # lock-up expiry: shares become tradable the day after the last lock-up day
        if rec.get("lockup_end_extracted"):
            release = pd.Timestamp(rec["lockup_end_extracted"]) + pd.Timedelta(days=1)
            rec["lockup_source"] = "allotment announcement"
        else:
            release = s.index[0] + pd.DateOffset(months=6)
            rec["lockup_source"] = "assumed listing + 6 months"
        rec["release_date"] = release.date().isoformat()
        after = s.index[s.index >= release]
        if len(after) == 0 or after[0] - release > pd.Timedelta(days=10) or not rec.get("has_cornerstone", True):
            rows.append(rec | {"note": "release not yet reached" if len(after) == 0 else "no event"})
            continue
        k = s.index.get_loc(after[0])
        m = hsi.reindex(s.index).ffill()
        rs, rm = s.pct_change(), m.pct_change()
        ar = (rs - rm).iloc[max(1, k - WINDOW): k + WINDOW + 1]
        # Market model: alpha and beta estimated on trading days [-120, -31] before the release (skipping the
        # first 5 days after listing). Alpha captures the stock's own drift, beta its sensitivity to the index.
        est = pd.DataFrame({"rs": rs, "rm": rm}).iloc[max(5, k - 120): k - 30].dropna()
        beta = alpha = np.nan
        if len(est) >= 60 and est["rm"].var() > 0:
            beta = est["rs"].cov(est["rm"]) / est["rm"].var()
            alpha = est["rs"].mean() - beta * est["rm"].mean()
        # Abnormal volume: volume relative to the median of trading days [-60, -21].
        av = None
        if vol is not None and sym in vol:
            vs = vol[sym].reindex(s.index)
            base = vs.iloc[max(1, k - 60): k - 20].median()
            if pd.notna(base) and base > 0:
                av = vs / base
        for d, v in ar.items():
            j = s.index.get_loc(d)
            events.append({"code": code, "rel_day": j - k, "ar": v,
                           "ar_mm": rs.iloc[j] - alpha - beta * rm.iloc[j] if pd.notna(beta) else np.nan,
                           "abn_volume": av.iloc[j] if av is not None else np.nan})

        def car(a_, b_):
            if k + a_ < 1 or k + b_ >= len(s):
                return np.nan
            return float((rs - rm).iloc[k + a_: k + b_ + 1].sum())

        # Placebo windows: same calculation around listing + 4 and + 8 months, when no cornerstone shares unlock.
        # If prices fall just as much there, the "release" drop would only be general post-IPO drift.
        for months in (4, 8):
            pd_ = s.index[s.index >= s.index[0] + pd.DateOffset(months=months)]
            if len(pd_):
                kp = s.index.get_loc(pd_[0])
                if kp >= 10 and kp + 10 < len(s):
                    rec[f"placebo{months}m_car_m10_p10"] = float((rs - rm).iloc[kp - 10: kp + 11].sum())
        rec |= {"event_day": after[0].date().isoformat(), "car_m20_m1": car(-20, -1), "car_m5_p5": car(-5, 5),
                "car_m10_p10": car(-10, 10), "car_0_p5": car(0, 5), "car_p1_p20": car(1, 20),
                "ret_offer_to_m21": s_un.iloc[k - 21] / rec["offer_price"] - 1 if k >= 21 else np.nan,
                "beta": beta, "alpha": alpha,
                "car_beta_m10_p10": float((rs - beta * rm).iloc[k - 10: k + 11].sum())
                if pd.notna(beta) and k + 10 < len(s) else np.nan,
                "car_mm_m10_p10": float((rs - alpha - beta * rm).iloc[k - 10: k + 11].sum())
                if pd.notna(beta) and k + 10 < len(s) else np.nan,
                "abn_vol_0": av.iloc[k] if av is not None else np.nan,
                "abn_vol_0_p2": av.iloc[k: k + 3].mean() if av is not None and k + 2 < len(s) else np.nan,
                "abn_vol_m5_m1": av.iloc[k - 5: k].mean() if av is not None else np.nan,
                "split_in_window": bool(len(sp[(sp["date"] >= s.index[max(0, k - 20)]) &
                                                (sp["date"] <= s.index[min(len(s) - 1, k + 20)])]))}
        rows.append(rec)
    panel = pd.DataFrame(rows)
    ev = pd.DataFrame(events)
    panel.to_csv("data/panel_ipo.csv", index=False)
    ev.to_csv("data/panel_events.csv", index=False)
    return panel, ev


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="anthropic/claude-haiku-5.5", help="model used for allotment extraction")
    ap.add_argument("--profile-model", default=None,
                    help="model used for investor profiles (default: same); 'cascade' = Haiku, Opus where available")
    a = ap.parse_args()
    p, e = build(a.model, a.profile_model)
    print(f"panel {len(p)} IPOs; extracted {int(p['extracted'].sum())}; with event windows {int(p['car_m10_p10'].notna().sum())}")
    print(p["lockup_source"].value_counts(dropna=False).to_dict())
