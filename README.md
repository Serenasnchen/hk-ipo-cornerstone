# Do star cornerstone line-ups still protect Hong Kong IPOs?

**Using LLMs to turn 372 Hong Kong IPO filings into a dataset, and what it shows about the six-month cornerstone lock-up.**

Sining Chen · CPSC 1710 final project, Yale University, Fall 2026 ·
[Slides (PDF)](presentation/Sining_Chen_Final_Presentation_v2.pdf) · [Slides (PowerPoint)](presentation/Sining_Chen_Final_Presentation_v2.pptx) ·
[Full results tables](research/results.md)

> **In one sentence:** LLMs read 658 HKEX documents for 372 IPOs (2023–2026) for about US$20 of API cost. A small
> model matched a frontier model on hand-checked facts at 1/35 of the cost. The resulting dataset shows that prices
> fall around the cornerstone lock-up release, mainly when the cornerstones are sitting on a paper gain.

| 372 | 658 | 81 / 81 | −5.6% |
|:---:|:---:|:---:|:---:|
| HKEX Main Board IPOs, Jan 2023 – Nov 2026 | PDF documents read by LLMs | cornerstone facts right in 15 hand-checked IPOs (small model) | return around the lock-up release beyond normal post-IPO drift |

**Contents:** [1. Introduction](#1-introduction) · [2. Methods](#2-methods) · [3. Results](#3-results) ·
[4. Discussion](#4-discussion) · [5. Reproduce](#5-reproduce) · [6. Code map](#6-code-map) ·
[7. Data, licensing and AI use](#7-data-licensing-and-ai-use)

---

## 1. Introduction

### Background
In Hong Kong IPOs, **cornerstone investors** are large investors who agree before the offering to buy a fixed
allocation of shares at the offer price. Their names are disclosed in the prospectus and are a big part of the
marketing: a "star" line-up signals that serious investors back the deal. In return they accept a **six-month
lock-up**. When it ends (the "release"), they are free to sell.

### Why it matters
- Hong Kong had the world's largest IPO market in 2025. By 2026 many deals traded below their offer price, and the
  financial press began asking whether cornerstones still certify quality or simply exit after six months.
- The facts needed to answer this are public but locked in PDFs. Cornerstone tables, lock-up dates and "waiver"
  allottees are scattered across hundreds of announcements in inconsistent layouts. Commercial databases are
  incomplete: Capital IQ misses about 68 A+H listings and mixes cornerstones with other disclosed placees. There is no
  open dataset with exact release dates.
- Prior work does not answer the question. US studies find about −1% to −3% at lock-up expiry (Field & Hanka 2001;
  Brav & Gompers 2003). The older Hong Kong study finds no significant price effect and is not cornerstone-specific
  (Goergen, Mazouz & Yin 2010). A 2026 working paper (Yang) studies release-day *volume* for Hong Kong cornerstones,
  not signed price drift or investor identity.

This is the kind of problem LLMs are good at: high-volume, semi-structured extraction that is too tedious for a person
and too irregular for hand-written rules. Here **the LLM is the measuring instrument**, so most of the work is showing
that the instrument can be trusted.

### Objectives
1. **Extraction:** can an LLM reliably extract cornerstone details (name, shares, % of offer, lock-up end date,
   investor type) from HKEX filings? What does it cost, and does model size matter?
2. **Release:** do prices fall around the six-month release, beyond the normal drift of newly listed stocks?
3. **Cross-section:** in which deals is the fall larger: bigger stakes, certain investor types, or deals where the
   cornerstones are sitting on a gain?
4. **Reform:** did the August 2025 HKEX IPO reform change any of this?

---

## 2. Methods

### 2.1 Pipeline

```mermaid
flowchart LR
    A["HKEXnews search"] --> B["372 allotment-results announcements<br/>+ 286 prospectus cornerstone chapters"]
    B --> C["Page-tagged text"]
    C --> D["LLM with a strict JSON schema<br/>(OpenRouter)"]
    D --> E["Validated JSON<br/>with a page reference on every row"]
    E --> F["Evaluation: gold set, hand check,<br/>blind investor-type labels"]
    E --> G["IPO panel + Yahoo prices and volume"]
    G --> H["Event study around<br/>each extracted release date"]
```

### 2.2 Data
- **Universe:** 372 HKEX Main Board IPOs listed January 2023 to November 2026 (68 / 65 / 114 / 125 per year),
  built from HKEXnews allotment-results announcements, including A+H listings. The yearly counts match the census in
  Yang (2026).
- **Documents:** the allotment-results announcement for all 372 IPOs, and the "Cornerstone Investors" chapter of the
  prospectus for 286 of them, found automatically by its running header. The other 86 IPOs have no cornerstones.
- **Prices and volume:** Yahoo Finance daily closes and volume, with the Hang Seng Index as the benchmark. First-day
  returns were cross-checked against Capital IQ (Yale license; not published here).

### 2.3 LLM extraction
Two tasks, each with a strict JSON schema, validated with Pydantic:
- **Allotment announcement →** about 15 deal-level fields (offer price, offer shares, Hong Kong and international
  over-subscription, number of placees, placee concentration) plus two lists: the cornerstones (name, shares, % of
  offer, % of total shares, lock-up end date) and the placees allotted shares under HKEX waivers.
- **Prospectus cornerstone chapter →** each cornerstone's investor type (sovereign or state fund, local-government
  or SOE platform, strategic/industry corporate, long-only asset manager, hedge fund, PE/VC, insurer, broker or bank
  affiliate, ...) with an evidence quote.

The system prompt defines every field and the edge cases: return null instead of guessing; take the earliest date when
lock-ups are released in tranches; attach a page reference to every row so each value can be traced back to the PDF;
answer "other_or_unclear" rather than force an investor type.

**Example** (IPO 00600, page 6 of the allotment announcement). The PDF table comes out of text extraction scrambled,
one cell per line:

```
WILL semiconductor Limited
("OmniVision HK") Note 2 and Note 3
9,678,300
9.22%
1.65%
Yes
```

What the model returns (Claude Haiku 5.5, from `data/extract/allotment/anthropic__claude-haiku-5.5/00600.json`):

```json
{
  "name": "WILL semiconductor Limited",
  "shares_allocated": 9678300,
  "pct_of_offer_shares": 9.22,
  "pct_of_total_issued_shares_after": 1.65,
  "existing_shareholder_or_associate": true,
  "lockup_end_date": "2026-08-09",
  "source_page": 6
}
```

### 2.4 Evaluation
- **Four models on a 20-IPO gold set** (stratified by year): Claude Opus 5.5, Gemini 3.5 Flash, Claude Haiku 5.5 and
  DeepSeek V4 Flash. The gold labels were drafted by AI and then checked by hand against all 20 PDFs.
- **Direct hand check** of Haiku's output on 15 further IPOs.
- **Investor types:** 67 blind human labels in 10 prospectus chapters, chosen without seeing either model's label.
- **Cascade:** Haiku reads every chapter, and Opus re-reads only the chapters where Haiku answers "other_or_unclear".
- Field-level accuracy with lenient name matching. The billed cost of every API call is recorded.

### 2.5 Event study
- **Day 0** is the first trading day the cornerstone shares may be sold, taken from the actual lock-up end date in
  each allotment announcement (286 IPOs).
- **Abnormal return** = stock daily return minus Hang Seng Index return. The main window is trading days [−10, +10].
  t-statistics cluster events by calendar week, because several releases often fall in the same week.
- **Placebo windows** at listing + 4 months and + 8 months, when nothing unlocks. The **placebo-adjusted** effect is
  each stock's release-window return minus its own average placebo-window return, which removes general post-IPO drift.
- **Cross-section:** regressions of the window return on stake size, investor-type shares, the run-up from the offer
  price (the cornerstones' paper gain), deal size, post-reform, A+H and biotech (-B) indicators.
- **Robustness:** winsorizing, beta adjustment, a market model, and a "clean" sample without price conflicts, splits
  inside the window or tranche lock-ups.
- **Abnormal volume** = daily shares traded divided by the stock's median over trading days [−60, −21].

---

## 3. Results

### 3.1 For facts, a small model is enough
20-IPO gold set, checked by hand against the PDFs ([details](research/eval_allotment_verified.md)):

| | Opus 5.5 | Gemini 3.5 Flash | Haiku 5.5 | DeepSeek V4 Flash |
|---|---|---|---|---|
| Deal-level fields | 95–100% | 100% (19 of 20 docs) | 100% | 100% |
| Cornerstone names / shares / lock-up dates | 100% | 100% | 100% | 100% |
| Waiver-allottee recall | 99% | 97% | 87% | 93% |
| Cost per document | $0.123 | $0.067 | $0.0035 | $0.0021 |

- Haiku matches Opus on the table facts at about 1/35 of the cost, so the full run used Haiku: about US$2.2 for all
  658 documents.
- Checking the AI-drafted gold labels against all 20 PDFs found **one correction in 402 fields**. The AI drafter had
  taken one cornerstone's "% of offer" from the waiver table; the rule says to use the cornerstone table, which has no
  such column. Haiku made the same slip.
- On 15 more IPOs checked by hand ([details](research/eval_handcheck.md)), Haiku got **150/150 deal-level fields**
  and **81/81 cornerstone names, shares, percentages and lock-up dates** right (one page reference was off by one).
  Its one weak spot is the *category* of waiver allottees: 10 of 96 rows were wrong, all cornerstones labelled as
  existing shareholders.

### 3.2 For judgement, model size matters, and the cascade saves less than expected
Investor type against 67 blind human labels ([details](research/eval_handcheck.md)):

| Approach | Agrees with human | Cost per chapter |
|---|---|---|
| Haiku 5.5 alone | 75% | ~$0.003 |
| Cascade: Haiku first, Opus re-reads the chapters where Haiku answers "unclear" | 91% | ~$0.057 |
| Opus 5.5 alone | 94% | ~$0.074 |

Most of Haiku's misses are "unclear" answers rather than wrong types, which is what makes the cascade work. It saves
only about 23%, not half, because the chapters Haiku finds hard are also the longest: Opus cost $0.106 per escalated
chapter vs $0.074 on a random one. The dataset uses the cascade (Opus labels for 152 of 283 chapters).

### 3.3 Prices fall into the release, beyond normal drift
Cumulative abnormal return (stock minus Hang Seng) over trading days [−10, +10] ([details](research/results.md)):

| Window | Mean CAR | t (week-clustered) | N |
|---|---|---|---|
| Listing + 4 months (placebo, nothing unlocks) | −2.1% | −1.36 | 220 |
| **Cornerstone release** | **−7.8%** | **−3.48** | **215** |
| Listing + 8 months (placebo, nothing unlocks) | −2.0% | −1.38 | 198 |
| Release minus each stock's own placebo drift | −5.6% | −2.19 | 215 |

The drop holds when outliers are winsorized (−7.9%), with a beta adjustment (−7.9%) and in a clean sample without data
problems (−8.1%, N = 202).

![Cumulative abnormal return around the cornerstone lock-up release](figures/lockup_car_path.png)

### 3.4 The drop comes when cornerstones sit on a gain
Cornerstones buy at the offer price, so the stock's rise since the IPO is their paper gain (measured 21 trading days
before the release):

| Cornerstones' paper gain | N | Mean CAR [−10, +10] | Beyond own placebo drift |
|---|---|---|---|
| Below offer (under water) | 98 | −6.9% | −1.2% |
| 0 to +50% | 60 | −6.7% | −4.6% |
| Above +50% | 57 | −10.4% | −14.2% |

Trading volume tells the same story. On release day the median stock trades **1.8×** its normal volume: **2.5×** when
the cornerstones are in the money and **1.4×** when they are under water.

![Abnormal trading volume around the release](figures/lockup_volume_path.png)

### 3.5 First-day returns and the 2025 reform
- After the 4 August 2025 HKEX reform, first-day returns rose: median 1.5% → 13.4%, mean 8.5% → 45.9%. The share of
  IPOs breaking issue on day one fell slightly, from 32.8% to 29.0%.
- The release drop did not change: −7.6% for IPOs listed before the reform (N = 134) vs −8.1% after (N = 81).
- Hong Kong retail over-subscription is the strongest predictor of the first-day return. A+H listings have first-day
  returns about 17 percentage points lower (p = 0.02).

![First-day returns before vs after the reform](figures/first_day_returns_reform.png)

---

## 4. Discussion

### What I trust, and what I don't
- **Extracted facts: trustworthy.** Names, share counts, percentages and lock-up dates were checked by hand against
  35 filings, and every value carries a page reference. The known weak spot is the category of waiver allottees.
- **Investor types: usable but noisy.** The human benchmark is small (67 investors in 10 chapters), and the labels were
  made with the help of the models' evidence quotes. Opus's quotes are more informative, which may favour Opus.
- **The release drop: robust.** It survives placebo windows, winsorizing, beta adjustment and a clean sample. About 6
  of the 7.8 points are specific to the release.
- **The paper-gain pattern: suggestive.** It appears in the group means under every specification, but the continuous
  run-up coefficient is significant only after placebo adjustment. It is consistent with profit-taking at the release,
  but it is an association, not proof of cause.

### What I pruned
- **Stake size** looked important at first (larger cornerstone stakes, smaller drops; p = 0.008), but the effect
  disappears once each stock's own drift is removed (p = 0.23). It was general drift, not a release effect.
- **Investor type** (state funds, strategic investors, foreign investors) is not significant once drift is removed,
  and the type labels are too noisy to support strong claims.
- **The 2025 reform** changed the first day, not the release. It remains a descriptive result.

### Caveats
- One market and a short period: 372 IPOs from 2023 to November 2026, and only 81 release events after the reform.
- Prices come from Yahoo Finance, which revises history and has split and bonus-share artifacts. The clean sample,
  which drops 13 events with price conflicts, splits in the window or tranche lock-ups, gives the same result.
- When cornerstones are released in tranches, the earliest date is used (8 events).
- 9 escalated chapters keep Haiku's investor types, because the course API budget for December ran out.
- The A+H flag is a simple text rule and finds 37 A+H listings, fewer than the roughly 68 expected, so the A+H
  coefficients should be read with care.
- One person (the author) did all the hand checks.

### Broader implications
- **For IPO investors and issuers:** a star cornerstone line-up does not protect a stock at the release. The release is
  a predictable date, and the pressure concentrates in deals where cornerstones have a large paper gain.
- **For AI in financial research:** when AI is the measuring instrument, evaluating the instrument is the real work. A
  cheap model is enough for facts; judgement calls need a larger model. Routing by difficulty helps, but the hard cases
  are also the expensive ones, so the savings are smaller than a simple estimate suggests.

### Future work
- Tighten the waiver-category rule, Haiku's one weak spot.
- Tranche-level release dates instead of the earliest date.
- A larger human-labelled set for investor types.
- A tracker of upcoming cornerstone releases that shows who is released and how far the stock trades above the offer
  price.

---

## 5. Reproduce

Tested on Windows 11 with Python 3.12.

```
git clone https://github.com/Serenasnchen/hk-ipo-cornerstone.git
cd hk-ipo-cornerstone
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

On macOS or Linux, use `.venv/bin/python` instead of `.venv\Scripts\python`.

**What is in the repository:** the IPO universe, the page-tagged document text (`data/text/`), every LLM output
(`data/extract/`), the gold labels and hand-check results, evaluation details and the derived event panel.
**What is not:** the original PDFs (about 4 GB; step 2 downloads them), raw Yahoo Finance price files (Yahoo's terms do
not allow redistribution; step 5 downloads them) and Capital IQ data (licensed).

For the LLM steps, create a file `.env` in the project root with `OPENROUTER_API_KEY=...` (any OpenRouter key).
Steps 4–6 do not need a key.

| Step | Command | Time / cost |
|---|---|---|
| 1. IPO universe from HKEXnews | `.venv\Scripts\python src\build_universe.py 2023-01-01 2026-11-18 data\universe_hkex.csv` | minutes |
| 2. Download announcements and prospectus chapters | `.venv\Scripts\python src\fetch_docs.py allotment data\universe_hkex.csv`<br>`.venv\Scripts\python src\fetch_docs.py prospectus data\universe_hkex.csv` | ~4 GB of PDFs |
| 3a. Extraction, full run | `.venv\Scripts\python src\extract_llm.py openrouter --task allotment --model anthropic/claude-haiku-5.5 --codes data\universe_hkex.csv`<br>`.venv\Scripts\python src\extract_llm.py openrouter --task profiles --model anthropic/claude-haiku-5.5 --codes data\universe_hkex.csv` | ~US$2.2 |
| 3a'. Cascade for investor types | `.venv\Scripts\python src\extract_llm.py openrouter --task profiles --model anthropic/claude-opus-5.5 --codes data\cascade_profiles_codes.csv` (the chapters where Haiku answered "other_or_unclear") | ~US$12 |
| 3b. Model comparison on the gold set | same commands with `--codes data\gold\gold_sample.csv` and `--model` = `anthropic/claude-opus-5.5`, `google/gemini-3.5-flash`, `deepseek/deepseek-v4-flash` | ~US$4 |
| 4. Evaluate | `.venv\Scripts\python src\evaluate.py anthropic/claude-opus-5.5 google/gemini-3.5-flash anthropic/claude-haiku-5.5 deepseek/deepseek-v4-flash`<br>`.venv\Scripts\python src\compare_profiles.py anthropic/claude-opus-5.5 anthropic/claude-haiku-5.5` | seconds |
| 4b. Hand check (optional) | `.venv\Scripts\python src\make_review.py`, open `review/hand_check.html`, export the CSV, then `.venv\Scripts\python src\apply_hand_check.py review\hand_check_results.csv` and `.venv\Scripts\python src\evaluate.py --gold data\gold_verified <models>` | a few hours of reading |
| 5. Prices and volume | `.venv\Scripts\python src\prices.py data\universe_hkex.csv raw\yahoo\<date>_yahoo_daily_close_universe.csv --end 2026-11-19`<br>`.venv\Scripts\python src\prices.py data\universe_hkex.csv raw\yahoo\<date>_yahoo_daily_volume_universe.csv --field volume --end 2026-11-19` | minutes |
| 6. Panel and analysis | `.venv\Scripts\python src\build_panel.py --model anthropic/claude-haiku-5.5 --profile-model cascade`<br>`.venv\Scripts\python src\analysis.py` | minutes |

Notes:
- `src/build_panel.py` reads the price files named at the top of the file (`PRICES`, `SPLITS`, `VOLUME`). Set them to
  the files you downloaded in step 5. The split file is downloaded automatically if it is missing.
- Yahoo revises history, so a new download can shift the numbers slightly from those reported here.
- Capital IQ is optional. It was used only to cross-check first-day returns; without it the pipeline uses Yahoo.

---

## 6. Code map

| File | What it does |
|---|---|
| `src/hkex.py`, `src/build_universe.py` | HKEXnews title search for allotment-results announcements, month by month; keeps the first filing per Main Board stock |
| `src/fetch_docs.py`, `src/cornerstone_section.py` | download each announcement (including 2023 multi-file filings) and find the "Cornerstone Investors" chapter of each prospectus by its running header |
| `src/schema.py` | the two extraction tasks: a strict JSON schema plus a system prompt that defines each field and the edge cases |
| `src/openrouter.py`, `src/extract_llm.py` | API calls through OpenRouter with structured outputs; the billed cost of every call goes to `usage.csv` |
| `src/evaluate.py`, `src/compare_profiles.py` | field-level accuracy with lenient name matching; agreement between models |
| `src/make_review.py`, `src/apply_hand_check.py` | the hand-check page and the import of its results |
| `src/prices.py` | Yahoo Finance prices and volume for the universe plus the Hang Seng Index |
| `src/build_panel.py`, `src/analysis.py` | listing dates, first-day returns, event windows around the extracted release date, placebo windows, market model, abnormal volume, tables and figures |

| Folder | Contents |
|---|---|
| `src/` | code |
| `data/` | IPO universe, document text (`text/`), LLM outputs (`extract/`), gold labels (`gold/`, `gold_verified/`), evaluation details (`eval/`), event panel |
| `raw/` | provenance of the original downloads (`raw/README.md`); the files themselves are not committed |
| `research/` | results tables, evaluations, literature notes |
| `figures/` | charts |
| `review/` | hand-check page and results |
| `presentation/` | 5-minute talk: `Sining_Chen_Final_Presentation_v2.pptx` (speaker notes hold the script) and a PDF copy, built by `build_slides_v2.js` with pptxgenjs |

---

## 7. Data, licensing and AI use

- **Code:** MIT License (see `LICENSE`).
- **Data:** the extracted tables are derived from public HKEXnews filings and are shared for research and teaching.
  The original documents belong to their issuers and HKEX. No Capital IQ data or raw Yahoo Finance files are included.
- **AI use:** code, analysis and this report were drafted with Claude (Anthropic) via Claude Code under the direction
  of Sining Chen; final review by the author. The LLM extraction ran through OpenRouter with the course API key.
- Academic analysis only, not investment advice.

**References.** Brav & Gompers (2003), *Review of Financial Studies*; Field & Hanka (2001), *Journal of Finance*;
Goergen, Mazouz & Yin (2010), *Pacific-Basin Finance Journal*; Yang (2026), SSRN working paper 7374679. More in
[research/literature.md](research/literature.md).
