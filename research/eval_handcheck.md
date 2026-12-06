# Hand check of the extraction (Sining, against the source PDFs)

Rule: a document counts as checked if it has review_method=source_document_individual_review, if at least 60 seconds passed since the previous document was finished, or if it has a correction or an 'unsure' mark.

- Counted as checked: 35 documents (00600, 01191, 01318, 01519, 02147, 02271, 02373, 02396, 02431, 02438, 02451, 02460, 02509, 02519, 02559, 02560, 02570, 02593, 02610, 02613, 02643, 02671, 02714, 03355, 03636, 06228, 06681, 06802, 06883, 09669, 09860, 09885, 09917, 09930, 09973).
- Confirmed in bulk, not counted: 0 documents (none).

## 1. Gold set (labels first drafted by AI)

- Documents counted as checked: **20 of 20** (copied with corrections to `data/gold_verified/`).
- Rows checked: 402; marked wrong: 1; unsure: 0.
- Corrections applied: 1.

| Document | What | AI-drafted label | Corrected |
|---|---|---|---|
| 01191 | cs[0].pct_of_offer_shares | 16.33 | None |

## 2. Haiku 5.5 output checked directly (documents outside the gold set)

Documents with at least one check: 15.

| Item | Correct |
|---|---|
| Deal-level fields | 150/150 (100%) |
| Cornerstone rows (name, shares, %, lock-up) | 80/81 (99%) |
| Waiver-allottee rows (precision) | 86/96 (90%) |

- Cornerstones the model missed: 0. Waiver allottees the model missed: 0.

## 3. Investor types (blind human labels)

Labels were chosen without seeing either model's label, from the chapter text and the two models' evidence quotes (median 8 s per investor). Opus's quotes tend to be more informative, which may favour Opus somewhat.

Investors labelled: 67 in 10 chapters (0 marked 'cannot tell').

| Model | Agrees with human label |
|---|---|
| Opus 5.5 | 63/67 (94%) |
| Haiku 5.5 | 50/67 (75%) |
| Cascade, per investor (Haiku; Opus where Haiku says unclear or misses the investor) | 58/67 (87%) |
| Cascade, per chapter (Opus for the whole chapter if Haiku answers 'unclear' for anyone; 6 of 10 chapters escalated) | 61/67 (91%) |

Haiku's 17 disagreements: 9 'other_or_unclear', 3 investors missing from its list, 5 a different type.

Row-level detail: `data/eval/handcheck_types.csv`.

