"""Results tables and figures from data/panel_ipo.csv and data/panel_events.csv.

Usage:
    .venv\\Scripts\\python src\\analysis.py

Writes research/results.md and figures/*.png. Runs with whatever columns exist, so it works before
and after the LLM extraction step (cornerstone features appear once data/extract/... is filled).
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402

os.makedirs("figures", exist_ok=True)
OUT = []


def say(s=""):
    OUT.append(s)
    print(s)


def pct(x):
    return "" if pd.isna(x) else f"{100 * x:.1f}%"


def mean_test(x: pd.Series, clusters: pd.Series) -> tuple[float, float, int]:
    """Mean with standard errors clustered by calendar group (events in the same week share shocks)."""
    d = pd.DataFrame({"y": x, "g": clusters}).dropna()
    if len(d) < 5:
        return np.nan, np.nan, len(d)
    fit = smf.ols("y ~ 1", d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d["g"])[0]})
    return fit.params["Intercept"], fit.tvalues["Intercept"], len(d)


def coef_table(fit, names: list[str]) -> str:
    rows = ["| variable | coef | t | p |", "|---|---|---|---|"]
    for n in names:
        if n in fit.params:
            rows.append(f"| {n} | {fit.params[n]:.4f} | {fit.tvalues[n]:.2f} | {fit.pvalues[n]:.3f} |")
    rows.append(f"\nN = {int(fit.nobs)}, R² = {fit.rsquared:.3f}")
    return "\n".join(rows)


p = pd.read_csv("data/panel_ipo.csv", dtype={"code": str})
ev = pd.read_csv("data/panel_events.csv", dtype={"code": str})
p["listing_year"] = pd.to_datetime(p["listing_date"]).dt.year
p["event_week"] = pd.to_datetime(p["event_day"]).dt.to_period("W").astype(str)
p["broke_issue"] = (p["ret_1d"] < 0).astype(float).where(p["ret_1d"].notna())
has_extraction = p["extracted"].any()

say("# Results")
say()
say(f"Sample: {len(p)} HKEX Main Board IPOs with allotment-results announcements, 2023-01 to 2026-11. "
    f"First-day returns available for {p['ret_1d'].notna().sum()}; lock-up event windows for "
    f"{p['car_m10_p10'].notna().sum()}.")
say(f"Cornerstone data from LLM extraction: {'yes' if has_extraction else 'not yet (pending API key)'}; "
    f"lock-up dates: {p['lockup_source'].value_counts().to_dict()}.")
say()

# ---------------------------------------------------------------- 1. sample by year
say("## 1. Sample by listing year")
g = p.groupby("listing_year")
t1 = pd.DataFrame({
    "IPOs": g.size(),
    "A+H": g["a_plus_h"].sum(),
    "18A biotech (-B)": g["suffix_B"].sum(),
    "mean 1D return": g["ret_1d"].mean().map(pct),
    "median 1D return": g["ret_1d"].median().map(pct),
    "broke issue on day 1": g["broke_issue"].mean().map(pct),
})
if has_extraction:
    t1["with cornerstones"] = g["has_cornerstone"].mean().map(pct)
    t1["median cornerstone % of offer"] = g["cs_pct_offer"].median().map(lambda v: "" if pd.isna(v) else f"{v:.1f}%")
say(t1.to_markdown())
say()

# ---------------------------------------------------------------- 2. first day, reform split
say("## 2. First-day returns before and after the 2025-08-04 reform")
for lab, sub in [("before", p[p["post_reform"] == False]), ("after", p[p["post_reform"] == True])]:  # noqa: E712
    x = sub["ret_1d"].dropna()
    say(f"- Listed {lab} the reform: n={len(x)}, mean {pct(x.mean())}, median {pct(x.median())}, "
        f"broke issue {pct((x < 0).mean())}")
fig, ax = plt.subplots(figsize=(7, 4))
for lab, sub, col in [("before reform", p[p["post_reform"] == False], "#4C72B0"),  # noqa: E712
                      ("after reform", p[p["post_reform"] == True], "#DD8452")]:  # noqa: E712
    ax.hist(sub["ret_1d"].dropna().clip(-0.6, 3), bins=40, alpha=0.6, label=f"{lab} (n={sub['ret_1d'].notna().sum()})",
            color=col)
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("First-day return (clipped at -60% and +300%)")
ax.set_ylabel("Number of IPOs")
ax.set_title("HK IPO first-day returns, before vs after the Aug 2025 reform")
ax.legend()
fig.tight_layout()
fig.savefig("figures/first_day_returns_reform.png", dpi=150)
say("![first-day returns](../figures/first_day_returns_reform.png)")
say()

# ---------------------------------------------------------------- 3. lock-up event study
say("## 3. Around the cornerstone lock-up release")
say("Abnormal return = stock daily return minus Hang Seng Index return. Day 0 = first trading day the "
    "cornerstone shares may be sold. t-statistics cluster events by calendar week.")
say()
say("| window | mean CAR | t (week-clustered) | N |")
say("|---|---|---|---|")
for col, lab in [("car_m20_m1", "[-20, -1]"), ("car_m5_p5", "[-5, +5]"), ("car_m10_p10", "[-10, +10]"),
                 ("car_0_p5", "[0, +5]"), ("car_p1_p20", "[+1, +20]")]:
    m, t, n = mean_test(p[col], p["event_week"])
    say(f"| {lab} | {pct(m)} | {t:.2f} | {n} |")
say()
path = ev.groupby("rel_day")["ar"].agg(["mean", "count"])
path = path[path["count"] >= 0.8 * path["count"].max()]
cum = path["mean"].cumsum()
cum = cum - cum.loc[-21] if -21 in cum.index else cum
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(cum.index, 100 * cum.values, color="#C44E52", lw=2, label="all events")
if has_extraction and p["cs_pct_total_shares"].notna().sum() > 30:
    q = p.dropna(subset=["cs_pct_total_shares", "car_m10_p10"])
    cut = q["cs_pct_total_shares"].median()
    for lab, codes, col in [("cornerstone stake above median", q[q["cs_pct_total_shares"] > cut]["code"], "#8172B2"),
                            ("cornerstone stake below median", q[q["cs_pct_total_shares"] <= cut]["code"], "#55A868")]:
        pth = ev[ev["code"].isin(codes)].groupby("rel_day")["ar"].mean()
        pth = pth.loc[path.index.min(): path.index.max()]
        c_ = pth.cumsum()
        c_ = c_ - c_.loc[-21] if -21 in c_.index else c_  # same normalisation as the main line
        ax.plot(c_.index, 100 * c_.values, lw=1.4, ls="--", color=col, label=lab)
ax.axvline(0, color="black", lw=0.8)
ax.axhline(0, color="grey", lw=0.5)
ax.set_xlabel("Trading days relative to cornerstone lock-up release (day 0)")
ax.set_ylabel("Cumulative abnormal return (%), 0 at day -21")
ax.set_title("Prices drift down into the 6-month cornerstone release")
ax.legend()
fig.tight_layout()
fig.savefig("figures/lockup_car_path.png", dpi=150)
say("![lock-up CAR path](../figures/lockup_car_path.png)")
say()
for lab, sub in [("listed before reform", p[p["post_reform"] == False]),  # noqa: E712
                 ("listed after reform", p[p["post_reform"] == True])]:  # noqa: E712
    m, t, n = mean_test(sub["car_m10_p10"], sub["event_week"])
    say(f"- {lab}: CAR[-10,+10] {pct(m)} (t={t:.2f}, N={n})")
say()
say("**Placebo check.** The same 21-day window around dates with no cornerstone unlock (listing + 4 months and "
    "listing + 8 months). If those show a similar drop, the release result is just general post-IPO drift.")
say()
say("| window | mean CAR[-10,+10] | t (week-clustered) | N |")
say("|---|---|---|---|")
for col, lab in [("placebo4m_car_m10_p10", "listing + 4 months (placebo)"), ("car_m10_p10", "cornerstone release"),
                 ("placebo8m_car_m10_p10", "listing + 8 months (placebo)")]:
    if col in p:
        m, t, n = mean_test(p[col], p["event_week"].where(p[col].notna()).fillna(p["listing_date"]))
        say(f"| {lab} | {pct(m)} | {t:.2f} | {n} |")
say()

# ---------------------------------------------------------------- 4. cross-section (needs extraction)
if has_extraction:
    say("## 4. What explains the size of the release-window drop?")
    q = p.copy()
    q["log_proceeds"] = np.log(q["proceeds_hkd_m"])
    q["runup"] = q["ret_offer_to_m21"].clip(-1, 5)
    q["post_reform"] = q["post_reform"].astype(float)
    for c in ["a_plus_h", "suffix_B"]:
        q[c] = q[c].astype(float)
    xs = ["cs_pct_total_shares", "share_state", "share_strategic_industry_corporate", "share_related",
          "share_foreign", "runup", "log_proceeds", "post_reform", "a_plus_h", "suffix_B"]
    d = q.dropna(subset=["car_m10_p10"] + xs)
    if len(d) > 40:
        fit = smf.ols("car_m10_p10 ~ " + " + ".join(xs), d).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(d["event_week"])[0]})
        say("Dependent variable: CAR[-10,+10]. Standard errors clustered by event week.")
        say()
        say(coef_table(fit, xs))
        say()
        # Same regression on the release CAR minus the same stock's own placebo CARs: removes stock-specific
        # drift (e.g. small caps drifting down against the large-cap Hang Seng at all times).
        q["excess_car"] = q["car_m10_p10"] - q[["placebo4m_car_m10_p10", "placebo8m_car_m10_p10"]].mean(axis=1)
        d2 = q.dropna(subset=["excess_car"] + xs)
        if len(d2) > 40:
            m_, t_, n_ = mean_test(d2["excess_car"], d2["event_week"])
            say(f"Placebo-adjusted release effect (release CAR minus the stock's own average placebo CAR): "
                f"mean {pct(m_)} (t={t_:.2f}, N={n_}).")
            say()
            fit2 = smf.ols("excess_car ~ " + " + ".join(xs), d2).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(d2["event_week"])[0]})
            say("Dependent variable: placebo-adjusted CAR. Standard errors clustered by event week.")
            say()
            say(coef_table(fit2, xs))
            say()
            # Cornerstones buy at the offer price, so the run-up is their paper gain going into the release.
            say("**By cornerstones' paper gain** (price 21 trading days before release vs offer price):")
            say()
            b = q.dropna(subset=["car_m10_p10", "ret_offer_to_m21"]).copy()
            b["gain_group"] = pd.cut(b["ret_offer_to_m21"], [-1, 0, 0.5, 100],
                                     labels=["below offer (cornerstones under water)", "0 to +50%", "above +50%"])
            say("| paper gain | N | mean CAR[-10,+10] | mean placebo-adjusted |")
            say("|---|---|---|---|")
            for lab, g_ in b.groupby("gain_group", observed=True):
                say(f"| {lab} | {len(g_)} | {pct(g_['car_m10_p10'].mean())} | {pct(g_['excess_car'].mean())} |")
            say()
    say("## 5. What explains first-day returns?")
    q["log_hk_multiple"] = np.log1p(q["hk_multiple"])
    xs1 = ["cs_pct_offer", "share_state", "share_strategic_industry_corporate", "share_related", "waiver_pct_offer",
           "log_hk_multiple", "log_proceeds", "post_reform", "a_plus_h", "suffix_B"]
    d1 = q.dropna(subset=["ret_1d"] + xs1)
    if len(d1) > 40:
        d1 = d1.assign(ret_1d_w=d1["ret_1d"].clip(-0.5, 2.0))
        fit1 = smf.ols("ret_1d_w ~ " + " + ".join(xs1), d1).fit(cov_type="HC1")
        say("Dependent variable: first-day return (winsorized at -50% / +200%). Robust standard errors.")
        say()
        say(coef_table(fit1, xs1))
        say()

# ---------------------------------------------------------------- 6. robustness of the release drop
INK, INK2, GRID, AXIS, BLUE, ORANGE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#f47230"


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


if "car_mm_m10_p10" in p:
    say("## 6. Robustness of the release-window drop")
    say("Same events, different choices. 'Clean' drops events with a Yahoo/Capital IQ first-day price conflict, "
        "a share split inside the window, or more than one lock-up end date among the cornerstones (tranches). "
        "Market model: alpha and beta estimated on trading days [-120, -31] before the release.")
    say()
    r = p[p["car_m10_p10"].notna()].copy()
    r["excess_car"] = r["car_m10_p10"] - r[["placebo4m_car_m10_p10", "placebo8m_car_m10_p10"]].mean(axis=1)
    r["clean"] = ~(r["price_conflict"].fillna(False).astype(bool) | r["split_in_window"].fillna(False).astype(bool)
                   | (r["n_lockup_dates"].fillna(1) > 1))
    lo, hi = r["car_m10_p10"].quantile([0.01, 0.99])
    say("| specification | N | mean CAR[-10,+10] | t (week-clustered) | median | share negative |")
    say("|---|---|---|---|---|---|")
    for lab, x in [("Baseline: stock minus Hang Seng", r["car_m10_p10"]),
                   ("Winsorized at 1% / 99%", r["car_m10_p10"].clip(lo, hi)),
                   ("Clean sample", r["car_m10_p10"].where(r["clean"])),
                   ("Beta-adjusted (stock minus beta x index)", r["car_beta_m10_p10"]),
                   ("Market model (alpha + beta)", r["car_mm_m10_p10"]),
                   ("Placebo-adjusted (minus own placebo CARs)", r["excess_car"]),
                   ("Placebo-adjusted, clean sample", r["excess_car"].where(r["clean"]))]:
        m, t, n = mean_test(x, r["event_week"])
        xs_ = x.dropna()
        say(f"| {lab} | {n} | {pct(m)} | {t:.2f} | {pct(xs_.median())} | {(xs_ < 0).mean():.0%} |")
    say()
    say("Note: the full market model is shown only here. Its alpha is estimated on the months just before the "
        "release, so for stocks that ran up it subtracts that momentum and mechanically deepens the measured drop "
        "for high-gain deals. The beta-adjusted version below avoids this.")
    say()
    say(f"Clean sample keeps {int(r['clean'].sum())} of {len(r)} events "
        f"({int(r['price_conflict'].fillna(False).astype(bool).sum())} price conflicts, "
        f"{int(r['split_in_window'].fillna(False).astype(bool).sum())} splits in window, "
        f"{int((r['n_lockup_dates'].fillna(1) > 1).sum())} with several lock-up dates).")
    say()
    say("**Paper-gain split under each specification** (mean CAR[-10,+10]):")
    say()
    r["gain_group"] = pd.cut(r["ret_offer_to_m21"], [-1, 0, 0.5, 100],
                             labels=["below offer", "0 to +50%", "above +50%"])
    say("| paper gain | N | baseline | beta-adjusted | placebo-adjusted | placebo-adjusted, clean |")
    say("|---|---|---|---|---|---|")
    for lab, g_ in r.groupby("gain_group", observed=True):
        say(f"| {lab} | {len(g_)} | {pct(g_['car_m10_p10'].mean())} | {pct(g_['car_beta_m10_p10'].mean())} | "
            f"{pct(g_['excess_car'].mean())} | {pct(g_.loc[g_['clean'], 'excess_car'].mean())} |")
    say()
    say("**Run-up coefficient under each specification** (regression of the window CAR on the run-up from the "
        "offer price, with log proceeds, post-reform, A+H and -B controls; week-clustered t):")
    say()
    r["runup"] = r["ret_offer_to_m21"].clip(-1, 5)
    r["log_proceeds"] = np.log(r["proceeds_hkd_m"])
    for c in ["post_reform", "a_plus_h", "suffix_B"]:
        r[c] = r[c].astype(float)
    say("| dependent variable | sample | coef on run-up | t | N |")
    say("|---|---|---|---|---|")
    for dep, lab in [("car_m10_p10", "baseline CAR"), ("excess_car", "placebo-adjusted CAR"),
                     ("car_beta_m10_p10", "beta-adjusted CAR")]:
        for sample_lab, d_ in [("all", r), ("clean", r[r["clean"]])]:
            d_ = d_.dropna(subset=[dep, "runup", "log_proceeds"])
            f_ = smf.ols(f"{dep} ~ runup + log_proceeds + post_reform + a_plus_h + suffix_B", d_).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(d_["event_week"])[0]})
            say(f"| {lab} | {sample_lab} | {f_.params['runup']:.3f} | {f_.tvalues['runup']:.2f} | {int(f_.nobs)} |")
    say()

    # ------------------------------------------------------------ 7. trading volume around the release
    if "abn_vol_0" in r and r["abn_vol_0"].notna().sum() > 30:
        say("## 7. Trading volume around the release")
        say("Abnormal volume = daily shares traded divided by the stock's median over trading days [-60, -21]. "
            "Medians, because a few illiquid stocks have near-zero baseline volume.")
        say()
        say("| window | median abnormal volume | share of events above 1x | share above 2x | N |")
        say("|---|---|---|---|---|")
        for col, lab in [("abn_vol_m5_m1", "days [-5, -1]"), ("abn_vol_0", "day 0 (first day shares may be sold)"),
                         ("abn_vol_0_p2", "days [0, +2]")]:
            x = r[col].dropna()
            say(f"| {lab} | {x.median():.2f}x | {(x > 1).mean():.0%} | {(x > 2).mean():.0%} | {len(x)} |")
        say()
        say("| paper gain | N | median abnormal volume, days [0, +2] | share above 2x |")
        say("|---|---|---|---|")
        for lab, g_ in r.groupby("gain_group", observed=True):
            x = g_["abn_vol_0_p2"].dropna()
            say(f"| {lab} | {len(x)} | {x.median():.2f}x | {(x > 2).mean():.0%} |")
        say()
        evv = ev.merge(r[["code", "ret_offer_to_m21"]], on="code")
        evv = evv[evv["rel_day"].between(-20, 20)]
        fig, ax = plt.subplots(figsize=(7, 4))
        for lab, sub, col in [("cornerstones in the money", evv[evv["ret_offer_to_m21"] > 0], ORANGE),
                              ("cornerstones under water", evv[evv["ret_offer_to_m21"] <= 0], BLUE)]:
            med = sub.groupby("rel_day")["abn_volume"].median()
            n_ev = sub["code"].nunique()
            ax.plot(med.index, med.values, color=col, lw=2, label=f"{lab} ({n_ev} IPOs)")
            peak = med.loc[0]
            right = col == ORANGE  # under-water label goes left of day 0 so it does not sit on its own line
            ax.annotate(f"{peak:.1f}x", (0, peak), xytext=(6 if right else -6, 0), textcoords="offset points",
                        color=INK, fontsize=9, va="center", ha="left" if right else "right")
        ax.axvline(0, color=AXIS, lw=1)
        ax.axhline(1, color=AXIS, lw=1, ls=":")
        style(ax)
        ax.set_xlabel("Trading days relative to cornerstone lock-up release (day 0)", color=INK2)
        ax.set_ylabel("Median volume / pre-release median", color=INK2)
        ax.set_title("Volume jumps on the release day, more when cornerstones are in the money",
                     color=INK, fontsize=11, loc="left")
        ax.legend(frameon=False, fontsize=8, labelcolor=INK2, loc="upper right")
        ax.set_xlim(-20, 20)
        fig.tight_layout()
        fig.savefig("figures/lockup_volume_path.png", dpi=150)
        say("![volume around release](../figures/lockup_volume_path.png)")
        say()

open("research/results.md", "w", encoding="utf-8").write("\n".join(OUT))
