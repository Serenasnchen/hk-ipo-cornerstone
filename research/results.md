# Results

Sample: 372 HKEX Main Board IPOs with allotment-results announcements, 2023-01 to 2026-11. First-day returns available for 372; lock-up event windows for 215.
Cornerstone data from LLM extraction: yes; lock-up dates: {'allotment announcement': 286, 'assumed listing + 6 months': 86}.

## 1. Sample by listing year
|   listing_year |   IPOs |   A+H |   18A biotech (-B) | mean 1D return   | median 1D return   | broke issue on day 1   | with cornerstones   | median cornerstone % of offer   |
|---------------:|-------:|------:|-------------------:|:-----------------|:-------------------|:-----------------------|:--------------------|:--------------------------------|
|           2023 |     68 |     0 |                  7 | 3.8%             | 0.9%               | 33.8%                  | 67.6%               | 34.0%                           |
|           2024 |     65 |     1 |                  4 | 9.6%             | 2.1%               | 36.9%                  | 70.8%               | 31.6%                           |
|           2025 |    114 |    10 |                 16 | 35.4%            | 14.3%              | 25.4%                  | 77.2%               | 29.3%                           |
|           2026 |    125 |    26 |                 11 | 41.7%            | 11.6%              | 31.2%                  | 84.8%               | 38.6%                           |

## 2. First-day returns before and after the 2025-08-04 reform
- Listed before the reform: n=186, mean 8.5%, median 1.5%, broke issue 32.8%
- Listed after the reform: n=186, mean 45.9%, median 13.4%, broke issue 29.0%
![first-day returns](../figures/first_day_returns_reform.png)

## 3. Around the cornerstone lock-up release
Abnormal return = stock daily return minus Hang Seng Index return. Day 0 = first trading day the cornerstone shares may be sold. t-statistics cluster events by calendar week.

| window | mean CAR | t (week-clustered) | N |
|---|---|---|---|
| [-20, -1] | -6.7% | -3.76 | 220 |
| [-5, +5] | -4.8% | -2.93 | 218 |
| [-10, +10] | -7.8% | -3.48 | 215 |
| [0, +5] | -2.7% | -2.24 | 218 |
| [+1, +20] | -3.9% | -2.54 | 211 |

![lock-up CAR path](../figures/lockup_car_path.png)

- listed before reform: CAR[-10,+10] -7.6% (t=-2.87, N=134)
- listed after reform: CAR[-10,+10] -8.1% (t=-1.97, N=81)

**Placebo check.** The same 21-day window around dates with no cornerstone unlock (listing + 4 months and listing + 8 months). If those show a similar drop, the release result is just general post-IPO drift.

| window | mean CAR[-10,+10] | t (week-clustered) | N |
|---|---|---|---|
| listing + 4 months (placebo) | -2.1% | -1.36 | 220 |
| cornerstone release | -7.8% | -3.48 | 215 |
| listing + 8 months (placebo) | -2.0% | -1.38 | 198 |

## 4. What explains the size of the release-window drop?
Dependent variable: CAR[-10,+10]. Standard errors clustered by event week.

| variable | coef | t | p |
|---|---|---|---|
| cs_pct_total_shares | 0.0184 | 2.67 | 0.008 |
| share_state | -0.1253 | -1.65 | 0.099 |
| share_strategic_industry_corporate | -0.1275 | -1.78 | 0.076 |
| share_related | 0.0693 | 1.01 | 0.315 |
| share_foreign | -0.1276 | -1.77 | 0.076 |
| runup | -0.0445 | -1.66 | 0.097 |
| log_proceeds | 0.0291 | 1.38 | 0.168 |
| post_reform | -0.0343 | -0.71 | 0.480 |
| a_plus_h | -0.1071 | -1.55 | 0.122 |
| suffix_B | -0.0153 | -0.27 | 0.788 |

N = 212, R² = 0.093

Placebo-adjusted release effect (release CAR minus the stock's own average placebo CAR): mean -6.0% (t=-2.31, N=212).

Dependent variable: placebo-adjusted CAR. Standard errors clustered by event week.

| variable | coef | t | p |
|---|---|---|---|
| cs_pct_total_shares | 0.0092 | 1.20 | 0.231 |
| share_state | -0.0797 | -0.96 | 0.337 |
| share_strategic_industry_corporate | -0.1112 | -1.34 | 0.179 |
| share_related | 0.0116 | 0.13 | 0.893 |
| share_foreign | -0.1192 | -1.46 | 0.144 |
| runup | -0.0758 | -2.65 | 0.008 |
| log_proceeds | 0.0257 | 1.03 | 0.301 |
| post_reform | -0.0232 | -0.40 | 0.689 |
| a_plus_h | -0.0316 | -0.34 | 0.732 |
| suffix_B | -0.0547 | -0.73 | 0.467 |

N = 212, R² = 0.081

**By cornerstones' paper gain** (price 21 trading days before release vs offer price):

| paper gain | N | mean CAR[-10,+10] | mean placebo-adjusted |
|---|---|---|---|
| below offer (cornerstones under water) | 98 | -6.9% | -1.2% |
| 0 to +50% | 60 | -6.7% | -4.6% |
| above +50% | 57 | -10.4% | -14.2% |

## 5. What explains first-day returns?
Dependent variable: first-day return (winsorized at -50% / +200%). Robust standard errors.

| variable | coef | t | p |
|---|---|---|---|
| cs_pct_offer | -0.0028 | -1.47 | 0.142 |
| share_state | 0.0742 | 0.76 | 0.445 |
| share_strategic_industry_corporate | 0.0325 | 0.29 | 0.774 |
| share_related | 0.1386 | 1.29 | 0.198 |
| waiver_pct_offer | -0.0061 | -1.82 | 0.069 |
| log_hk_multiple | 0.0948 | 7.45 | 0.000 |
| log_proceeds | 0.0355 | 1.44 | 0.150 |
| post_reform | 0.0296 | 0.53 | 0.598 |
| a_plus_h | -0.1677 | -2.29 | 0.022 |
| suffix_B | 0.2061 | 2.02 | 0.044 |

N = 283, R² = 0.291

## 6. Robustness of the release-window drop
Same events, different choices. 'Clean' drops events with a Yahoo/Capital IQ first-day price conflict, a share split inside the window, or more than one lock-up end date among the cornerstones (tranches). Market model: alpha and beta estimated on trading days [-120, -31] before the release.

| specification | N | mean CAR[-10,+10] | t (week-clustered) | median | share negative |
|---|---|---|---|---|---|
| Baseline: stock minus Hang Seng | 215 | -7.8% | -3.48 | -4.8% | 60% |
| Winsorized at 1% / 99% | 215 | -7.9% | -3.65 | -4.8% | 60% |
| Clean sample | 202 | -8.1% | -3.90 | -5.0% | 60% |
| Beta-adjusted (stock minus beta x index) | 214 | -7.9% | -3.45 | -3.1% | 58% |
| Market model (alpha + beta) | 214 | -11.4% | -4.44 | -5.2% | 58% |
| Placebo-adjusted (minus own placebo CARs) | 215 | -5.6% | -2.19 | -1.9% | 54% |
| Placebo-adjusted, clean sample | 202 | -5.7% | -2.35 | -2.4% | 55% |

Note: the full market model is shown only here. Its alpha is estimated on the months just before the release, so for stocks that ran up it subtracts that momentum and mechanically deepens the measured drop for high-gain deals. The beta-adjusted version below avoids this.

Clean sample keeps 202 of 215 events (5 price conflicts, 2 splits in window, 8 with several lock-up dates).

**Paper-gain split under each specification** (mean CAR[-10,+10]):

| paper gain | N | baseline | beta-adjusted | placebo-adjusted | placebo-adjusted, clean |
|---|---|---|---|---|---|
| below offer | 98 | -6.9% | -7.0% | -1.2% | -0.7% |
| 0 to +50% | 60 | -6.7% | -6.3% | -4.6% | -6.7% |
| above +50% | 57 | -10.4% | -11.4% | -14.2% | -13.9% |

**Run-up coefficient under each specification** (regression of the window CAR on the run-up from the offer price, with log proceeds, post-reform, A+H and -B controls; week-clustered t):

| dependent variable | sample | coef on run-up | t | N |
|---|---|---|---|---|
| baseline CAR | all | -0.041 | -1.39 | 215 |
| baseline CAR | clean | -0.030 | -1.10 | 202 |
| placebo-adjusted CAR | all | -0.073 | -2.47 | 215 |
| placebo-adjusted CAR | clean | -0.060 | -1.98 | 202 |
| beta-adjusted CAR | all | -0.044 | -1.47 | 214 |
| beta-adjusted CAR | clean | -0.033 | -1.20 | 202 |

## 7. Trading volume around the release
Abnormal volume = daily shares traded divided by the stock's median over trading days [-60, -21]. Medians, because a few illiquid stocks have near-zero baseline volume.

| window | median abnormal volume | share of events above 1x | share above 2x | N |
|---|---|---|---|---|
| days [-5, -1] | 1.26x | 62% | 32% | 214 |
| day 0 (first day shares may be sold) | 1.82x | 72% | 47% | 214 |
| days [0, +2] | 1.92x | 76% | 49% | 214 |

| paper gain | N | median abnormal volume, days [0, +2] | share above 2x |
|---|---|---|---|
| below offer | 97 | 1.81x | 45% |
| 0 to +50% | 60 | 2.37x | 53% |
| above +50% | 57 | 1.80x | 49% |

![volume around release](../figures/lockup_volume_path.png)
