# Investor profiles: agreement between models

Sample: 40 prospectus cornerstone chapters (random). No human gold labels yet, so this measures agreement, not accuracy.

- Investors found: anthropic/claude-opus-5.5 258, anthropic/claude-haiku-5.5 258; matched by name: 249
- investor_type agreement: 197/249 (79%)
- related_to_issuer agreement: 240/249 (96%)
- domicile agreement: 180/249 (72%)

Most common type disagreements:

|                                                                      |   0 |
|:---------------------------------------------------------------------|----:|
| ('hedge_fund', 'other_or_unclear')                                   |  10 |
| ('private_equity_or_vc', 'other_or_unclear')                         |   7 |
| ('strategic_industry_corporate', 'other_or_unclear')                 |   6 |
| ('asset_manager_long_only', 'other_or_unclear')                      |   4 |
| ('family_office_or_individual', 'private_equity_or_vc')              |   3 |
| ('hedge_fund', 'broker_or_bank_affiliate')                           |   3 |
| ('asset_manager_long_only', 'broker_or_bank_affiliate')              |   2 |
| ('strategic_industry_corporate', 'local_government_or_soe_platform') |   2 |

All disagreements: `data/eval/profile_disagreements.csv`.