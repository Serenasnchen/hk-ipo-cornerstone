# Literature, regulation and competitors (2026-11-18)

Agent-authored (Claude subagent web research). Findings for papers come from abstracts unless noted. Verify the full text before citing a specific number.

## 1. Academic literature

### Cornerstone investors in Hong Kong (peer-reviewed)
| Paper | Finding (from abstract) |
|---|---|
| McGuinness (2012), *Applied Financial Economics* 22(18) — [link](https://ideas.repec.org/a/taf/apfiec/v22y2012i18p1529-1551.html) | HK IPOs 2005–09: cornerstone agreements somewhat positively linked to initial returns |
| McGuinness (2014), *Pacific-Basin Finance Journal* 27 — [link](https://ideas.repec.org/a/eee/pacfin/v27y2014icp138-162.html) | Cornerstone presence, size, number and lock-up length go with higher early valuations and post-listing earnings growth (certification/signalling) |
| McGuinness (2019), *JRFM* 12(3) — [link](https://econpapers.repec.org/RePEc:gam:jjrfmx:v:12:y:2019:i:3:p:114-:d:245085) | Drivers of cornerstone participation: bank loans, board/family ties, political connections |
| Suen (2025/26), *Asia-Pacific Journal of Financial Studies* 55(1) — [link](https://onlinelibrary.wiley.com/doi/10.1111/ajfs.70007) | "New economy" HK IPOs: cornerstones narrow the price range; corporate-VC cornerstones lower underpricing |
| Espenlaub et al. (2016), *Journal of Corporate Finance* 41 — [link](https://ideas.repec.org/a/eee/corfin/v41y2016icp139-155.html) | More committed anchors with longer lock-ups → IPOs survive longer |
| Seth et al. (2019), *Financial Management* 48(1) — [link](https://ideas.repec.org/a/bla/finmgt/v48y2019i1p159-186.html) | India (anchor investors): anchors lower underpricing; reputable anchors predict higher returns up to lock-up expiry |

### Lock-up expiry
| Paper | Finding |
|---|---|
| Field & Hanka (2001), *Journal of Finance* 56(2) — [link](https://ideas.repec.org/a/bla/jfinan/v56y2001i2p471-500.html) | US: about −1.5% three-day abnormal return at expiry; volume +40%; larger for VC-backed firms |
| Brav & Gompers (2003), *Review of Financial Studies* 16(1) — [link](https://econpapers.repec.org/RePEc:oup:rfinst:v:16:y:2003:i:1:p:1-29) | Lock-ups as a commitment device against moral hazard |
| Brau, Lambson & McQueen (2005), *JFQA* 40(3) — [link](https://econpapers.repec.org/RePEc:cup:jfinqa:v:40:y:2005:i:03:p:519-530_00) | Lock-ups as a quality signal |
| Goergen, Mazouz & Yin (2010), *Pacific-Basin Finance Journal* 18(5) — [link](https://ideas.repec.org/a/eee/pacfin/v18y2010i5p442-459.html) | **Hong Kong**: lock-in expiry raises volume and spreads but no significant price effect. Not cornerstone-specific; older sample |
| Ofek & Richardson (2000), NYU working paper — [link](https://ideas.repec.org/p/fth/nystfi/99-054.html) | −1% to −3% at expiry; downward-sloping demand |

### Closest recent work (not peer-reviewed)
- **SEBI (Aug 2026), "Exit Behaviour of Anchor Investors"**, 242 Indian IPOs — [link](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1786626639410.pdf). Anchors sold about 17% by T+90 and 51% by T+365. When anchors sold more than 10%, the mean price impact around the 30-day unlock was −3.5%. Closest design to ours.
- **Yang (2026), SSRN 7374679**, "Calendar Congestion and Trading Responses: Cornerstone Lock-up Expirations in Hong Kong IPOs". Read in full; see `2026-11-18_review_yang_ssrn_7374679.md`. It studies event-day **trading volume** under calendar congestion (226 events, 2022–25). Price is tested only as the absolute return in an interaction. It **does not contradict** our signed price-drift result; it is a complementary working paper.
- Zhao (2022), Manchester MPhil thesis, 872 HK IPOs: cornerstones reduce underpricing; strategic investors do better than financial ones — [link](https://research.manchester.ac.uk/en/studentTheses/cornerstone-investors-in-hong-kong-initial-public-offerings-marke/).
- Goldman Sachs via Reuters (Jul 2026): a record US$274bn of HK locked-up shares will be released over 12 months; prices have historically dipped 4–7% within 3–6 months of release — [link](https://www.zawya.com/en/capital-markets/equities/record-wave-of-ipo-lock-up-shares-to-hit-hong-kong-market-iaa06qik).

## 2. Regulation
**2025 HKEX IPO price-discovery reform** — [conclusions](https://www.hkex.com.hk/News/Market-Consultations/2016-to-Present/December-2024-Optimise-IPO-Price/Conclusions-Aug-2025?sc_lang=en), [release](https://www.hkex.com.hk/News/Regulatory-Announcements/2025/2508012news?sc_lang=en):
- Announced 2025-08-01; **effective 2025-08-04** for listing documents published on or after that date. Our scripts now use 2025-08-04.
- Bookbuilding tranche: at least 40% of initial offer shares, and cornerstone shares do not count toward it. This implies a cornerstone cap of about 55% (Mechanism A) or 50% (Mechanism B).
- Public tranche:
  - Old rule: 10%, with clawback to 30/40/50%.
  - Mechanism A: 5%, with clawback to 15/25/35%.
  - Mechanism B: 10–60%, no clawback.
  - Chapter 18C issuers keep the old mechanism.
- **Cornerstone 6-month lock-up kept.** A staggered release (50% at 3 months) was proposed and rejected.
- New tiered public-float rules; the ongoing regime has applied since 2026-01-01.

**2026:**
- Dec 2025: SFC/HKEX joint letter to sponsors about falling application quality.
- 2026-01-30: SFC circular ordering sponsor reviews; some application vetting suspended.
- 2026-10-13: SFC circular on undisclosed funding or guaranteed returns to "designated investors" and hidden beneficial owners. Allotment-results announcements must now confirm there are no side arrangements ([Davis Polk](https://www.davispolk.com/insights/client-update/hong-kong-sfc-recognises-sponsor-progress-sharpens-its-focus-ipo-misconduct)).
- Context: about a quarter of 2026 HK deals were not completed, the highest share since 2008 (Bloomberg, 2026-11-05).

## 3. Competitors / existing tools
- **Paid terminals** (Capital IQ, iFinD, Wind) carry cornerstone lists and unlock statistics. Our check shows Capital IQ's list mixes cornerstones with other disclosed placees.
- **Free sites:** hkipotool.com lists cornerstones per deal; etnet/First Shanghai publishes a schedule of cornerstone lock-up expiries.
- **AI tools:**
  - IPO-Mine (arXiv 2026) splits about 109k US filings into sections.
  - A Bundesbank LLM pipeline extracts data from bilingual prospectuses.
  - Wizpresso checks HK prospectuses for sponsors.
  - **No tool found that extracts HK cornerstone terms with an LLM.**

**What this project adds:**
1. An open, investor-level panel for 2023–26 with an investor-type taxonomy.
2. Measured extraction accuracy against hand labels.
3. Actual lock-up end dates from the allotment results instead of an assumed 6 months.
4. A cornerstone-specific expiry event study with recent data; the HK evidence so far is from 2010 and not cornerstone-specific.
5. The 2025 reform as a regime break.

## 4. Data notes that change the design
- The **allotment-results announcement** has the final cornerstone allocation and **"last day subject to the lock-up undertakings"** for each cornerstone. It also has the public over-subscription multiple, whether the clawback was triggered, international demand, placee concentration (top 1/5/10/25), and placees allotted with waivers or consents.
  - Final numbers and lock-up dates should come from this announcement.
  - The prospectus gives investor descriptions (who they are and what type).
- Prospectus percentage tables repeat across price, upsize-option and over-allotment scenarios, up to 12 numbers per investor. That is a known trap for extraction.
- Other pitfalls:
  - Chinese text can extract garbled.
  - A+H issuers report percentages of H shares as well as of total shares.
  - Cornerstones can also take shares as ordinary placees.
  - Some deals have delayed-delivery arrangements.
