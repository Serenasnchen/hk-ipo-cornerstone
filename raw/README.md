# raw/ — original downloads (do not edit)

| File | Source | Downloaded | How |
|---|---|---|---|
| `capiq/2026-11-18_capiq_hk_ipo_screen.xls` | S&P Capital IQ, Transaction Screening (Yale license) | 2026-11-18 | Exported manually by Sining. Criteria: IPO Exchange = SEHK; Public Offerings Offer Date 2023-01-01 to 2026-11-18; Transaction Status = Closed or Effective. 310 transactions. Currency: HKD, historical rate. |

| `literature/2026-11-18_ssrn-7374679_yang_cornerstone_lockup.pdf` | SSRN working paper 7374679 (Yang 2026) | 2026-11-18 | Downloaded by Sining in a browser |
| `prospectus/<ticker>/` | HKEXnews prospectuses | 2026-11-18 | `src/hkex.py` |
| `hkex/<ticker>/` | HKEXnews allotment-results announcements | 2026-11-18 | `src/hkex.py` |
| `yahoo/2026-11-18_yahoo_daily_close.csv` | Yahoo Finance daily closes, 310 tickers + ^HSI | 2026-11-18 | `src/prices.py` |
| `yahoo/2026-11-18_yahoo_daily_close_universe.csv` | Yahoo Finance daily closes (unadjusted), 372-IPO universe + ^HSI, 2023-01-01 to 2026-11-18 | 2026-11-18 | `src/prices.py` (used by `src/build_panel.py`) |
| `yahoo/2026-11-18_yahoo_splits.csv` | Yahoo Finance split / bonus-share events for the universe | 2026-11-18 | `src/build_panel.py` (`load_splits`) |
| `yahoo/2026-12-02_yahoo_daily_volume_universe.csv` | Yahoo Finance daily volume, same symbols, 2023-01-01 to 2026-11-18 (end fixed to match the closes) | 2026-12-02 | `src/prices.py --field volume --end 2026-11-19` |

Capital IQ data is licensed. Do not publish or share it.
