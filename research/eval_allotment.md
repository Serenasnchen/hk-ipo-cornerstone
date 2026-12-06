# Allotment extraction: accuracy against gold labels

Gold set: 20 IPOs in `data/gold/` (stratified, 5 per year 2023-2026).

|                                           | anthropic/claude-opus-5.5   | google/gemini-3.5-flash   | anthropic/claude-haiku-5.5   | deepseek/deepseek-v4-flash   |
|:------------------------------------------|:----------------------------|:--------------------------|:-----------------------------|:-----------------------------|
| document_extracted                        | 20/20 (100%)                | 19/20 (95%)               | 20/20 (100%)                 | 20/20 (100%)                 |
| offer_price_hkd                           | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| offer_shares_total                        | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| hk_public_offer_subscription_multiple     | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| international_offer_subscription_multiple | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| reallocation_or_clawback_triggered        | 19/20 (95%)                 | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| number_of_international_placees           | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| has_cornerstone_investors                 | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| cornerstone_total_pct_of_offer_shares     | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| top1_placee_pct_of_offer_shares           | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| top25_placees_pct_of_offer_shares         | 20/20 (100%)                | 19/19 (100%)              | 20/20 (100%)                 | 20/20 (100%)                 |
| cornerstone_found (recall)                | 97/97 (100%)                | 81/81 (100%)              | 97/97 (100%)                 | 97/97 (100%)                 |
| cornerstone_not_invented (precision)      | 97/97 (100%)                | 81/81 (100%)              | 97/97 (100%)                 | 97/97 (100%)                 |
| cornerstone.shares_allocated              | 97/97 (100%)                | 81/81 (100%)              | 97/97 (100%)                 | 97/97 (100%)                 |
| cornerstone.pct_of_offer_shares           | 96/97 (99%)                 | 80/81 (99%)               | 97/97 (100%)                 | 96/97 (99%)                  |
| cornerstone.lockup_end_date               | 97/97 (100%)                | 81/81 (100%)              | 97/97 (100%)                 | 97/97 (100%)                 |
| cornerstone.existing_shareholder          | 97/97 (100%)                | 81/81 (100%)              | 91/97 (94%)                  | 91/97 (94%)                  |
| waiver_allottee_found (recall)            | 104/105 (99%)               | 85/88 (97%)               | 91/105 (87%)                 | 98/105 (93%)                 |
| waiver_allottee_not_invented (precision)  | 104/105 (99%)               | 85/88 (97%)               | 91/92 (99%)                  | 98/105 (93%)                 |
| waiver_allottee.category                  | 104/104 (100%)              | 84/85 (99%)               | 91/91 (100%)                 | 91/98 (93%)                  |

- anthropic/claude-opus-5.5: 20 documents extracted; average cost per document $0.1230
- google/gemini-3.5-flash: 19 documents extracted; average cost per document $0.0665
- anthropic/claude-haiku-5.5: 20 documents extracted; average cost per document $0.0035
- deepseek/deepseek-v4-flash: 20 documents extracted; average cost per document $0.0021

Every mismatch is listed in `data/eval/errors_<model>.csv`.

## Caveats

- **The gold labels were written by Claude subagents reading each document**, not yet by a person. Claude models may get an advantage from that. Sining is checking a subset by hand; until then, read these numbers as agreement with a careful reader, not as accuracy against a human.
- Names are matched leniently: defined short names ('CICC FT' = 'CICC Financial Trading Limited'), prefixes and bracketed aliases count as the same entity.
- Waiver allottees are the least well-defined field. Gold labellers differed on whether to repeat every cornerstone allotted under an existing-shareholder waiver (01519). Some misses come from that rule rather than from reading errors.
- `existing_shareholder`: gold sets false when the text calls the investor an 'Independent Third Party'. Smaller models often return null there instead.