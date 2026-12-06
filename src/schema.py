"""Extraction schema for HKEX allotment-results announcements.

One JSON object per IPO. The same schema is used for:
  - gold labels (data/gold/<code>.json), written by careful manual reading
  - model outputs (data/extract/<model>/<code>.json)

The JSON Schema below is written by hand so it works both with structured outputs on single
requests and inside Message Batches. Pydantic models mirror it for validation.
"""
from typing import Literal, Optional

from pydantic import BaseModel

RELATIONSHIPS = [
    "existing_shareholder_or_associate",
    "customer_or_supplier",
    "connected_client_of_underwriter",
    "director_employee_or_connected_person",
    "other",
]


class Cornerstone(BaseModel):
    name: str
    shares_allocated: Optional[int]
    pct_of_offer_shares: Optional[float]
    pct_of_total_issued_shares_after: Optional[float]
    existing_shareholder_or_associate: Optional[bool]
    lockup_end_date: str
    source_page: int


class WaiverAllottee(BaseModel):
    name: str
    shares_allocated: Optional[int]
    pct_of_offer_shares: Optional[float]
    relationship: str
    relationship_category: Literal[
        "existing_shareholder_or_associate",
        "customer_or_supplier",
        "connected_client_of_underwriter",
        "director_employee_or_connected_person",
        "other",
    ]
    is_also_cornerstone: bool
    source_page: int


class AllotmentExtraction(BaseModel):
    offer_price_hkd: Optional[float]
    offer_shares_total: Optional[int]
    hk_public_offer_subscription_multiple: Optional[float]
    international_offer_subscription_multiple: Optional[float]
    reallocation_or_clawback_triggered: Optional[bool]
    number_of_international_placees: Optional[int]
    has_cornerstone_investors: bool
    cornerstones: list[Cornerstone]
    cornerstone_total_pct_of_offer_shares: Optional[float]
    waiver_allottees: list[WaiverAllottee]
    top1_placee_pct_of_offer_shares: Optional[float]
    top25_placees_pct_of_offer_shares: Optional[float]
    notes: str


def _n(t: str) -> dict:
    return {"type": [t, "null"]}


# ---------------------------------------------------------------------------
# Task 2: who are the cornerstone investors? (from the prospectus cornerstone chapter)
# ---------------------------------------------------------------------------
INVESTOR_TYPES = [
    "sovereign_or_national_state_fund",
    "local_government_or_soe_platform",
    "strategic_industry_corporate",
    "asset_manager_long_only",
    "hedge_fund",
    "private_equity_or_vc",
    "insurance",
    "broker_or_bank_affiliate",
    "family_office_or_individual",
    "other_or_unclear",
]
DOMICILES = ["mainland_china", "hong_kong_or_macau", "singapore", "other_asia", "middle_east",
             "north_america", "europe", "other", "unknown"]


class InvestorProfile(BaseModel):
    name: str
    investor_type: Literal[
        "sovereign_or_national_state_fund", "local_government_or_soe_platform", "strategic_industry_corporate",
        "asset_manager_long_only", "hedge_fund", "private_equity_or_vc", "insurance", "broker_or_bank_affiliate",
        "family_office_or_individual", "other_or_unclear",
    ]
    ultimate_parent: Optional[str]
    domicile: Literal["mainland_china", "hong_kong_or_macau", "singapore", "other_asia", "middle_east",
                      "north_america", "europe", "other", "unknown"]
    related_to_issuer: Optional[bool]
    relationship_note: Optional[str]
    investment_amount_text: Optional[str]
    evidence: str
    source_page: Optional[int]


class CornerstoneChapter(BaseModel):
    has_cornerstone_chapter: bool
    investors: list[InvestorProfile]
    lockup_months: Optional[float]
    notes: str


PROFILE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "has_cornerstone_chapter": {"type": "boolean"},
        "investors": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "investor_type": {"type": "string", "enum": INVESTOR_TYPES},
                    "ultimate_parent": _n("string"),
                    "domicile": {"type": "string", "enum": DOMICILES},
                    "related_to_issuer": _n("boolean"),
                    "relationship_note": _n("string"),
                    "investment_amount_text": _n("string"),
                    "evidence": {"type": "string"},
                    "source_page": _n("integer"),
                },
                "required": ["name", "investor_type", "ultimate_parent", "domicile", "related_to_issuer",
                             "relationship_note", "investment_amount_text", "evidence", "source_page"],
            },
        },
        "lockup_months": _n("number"),
        "notes": {"type": "string"},
    },
    "required": ["has_cornerstone_chapter", "investors", "lockup_months", "notes"],
}

PROFILE_INSTRUCTIONS = """You read the "Cornerstone Investors" chapter of a Hong Kong IPO prospectus
(text with "=== page N ===" markers, page numbers are PDF pages) and describe each cornerstone investor.

For each cornerstone investor, in the order the chapter introduces them:
- name: the investor's English legal name as written.
- investor_type: classify by what the chapter says about the investor's business. Pick one:
  * sovereign_or_national_state_fund: sovereign wealth funds, national pension/social security funds, central-government investment platforms.
  * local_government_or_soe_platform: investment vehicles owned by a provincial/city/district government, state-owned asset commission, development zone or local SOE group (including local "guidance funds").
  * strategic_industry_corporate: an operating company (or its investment arm) in the issuer's industry or value chain, e.g. a customer, supplier or industry peer, investing for strategic reasons.
  * asset_manager_long_only: mutual funds, QDII products, pension or wealth managers investing client money long-only.
  * hedge_fund: hedge funds and multi-strategy or absolute-return funds.
  * private_equity_or_vc: private equity, venture capital, growth funds.
  * insurance: insurance companies or their asset managers.
  * broker_or_bank_affiliate: proprietary/investment arms of securities firms or banks, including vehicles managed by a broker for its clients (e.g. a QDII/asset-management scheme run by a securities firm).
  * family_office_or_individual: family offices, holding vehicles of individuals.
  * other_or_unclear: none of the above fits, or the chapter does not say.
  If a vehicle is managed by an asset manager on behalf of a sovereign or state client, classify by the ultimate client when the chapter says so.
- ultimate_parent: the ultimate controlling entity or person if stated, else null.
- domicile: where the investor or its ultimate parent is based.
- related_to_issuer: true if the chapter says the investor is an existing shareholder, a close associate of one, a customer, supplier or business partner of the issuer; false if it says the investor is an independent third party with no such relationship; null if unclear.
- relationship_note: short description of any relationship, else null.
- investment_amount_text: the subscription amount as stated (e.g. "US$20 million", "HK$156 million"), else null.
- evidence: a short quote or paraphrase (max 200 characters) from the chapter that supports the investor_type.
- source_page: page where the investor's description starts.
lockup_months: the lock-up period for cornerstone investors in months, as stated (usually 6). null if not stated.
has_cornerstone_chapter: false if the text contains no cornerstone investor chapter (then investors = []).
notes: anything ambiguous, else empty string.
Use only the text. Do not guess facts that are not in the chapter.
"""


JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "offer_price_hkd": _n("number"),
        "offer_shares_total": _n("integer"),
        "hk_public_offer_subscription_multiple": _n("number"),
        "international_offer_subscription_multiple": _n("number"),
        "reallocation_or_clawback_triggered": _n("boolean"),
        "number_of_international_placees": _n("integer"),
        "has_cornerstone_investors": {"type": "boolean"},
        "cornerstones": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "shares_allocated": _n("integer"),
                    "pct_of_offer_shares": _n("number"),
                    "pct_of_total_issued_shares_after": _n("number"),
                    "existing_shareholder_or_associate": _n("boolean"),
                    "lockup_end_date": {"type": "string"},
                    "source_page": {"type": "integer"},
                },
                "required": ["name", "shares_allocated", "pct_of_offer_shares", "pct_of_total_issued_shares_after",
                             "existing_shareholder_or_associate", "lockup_end_date", "source_page"],
            },
        },
        "cornerstone_total_pct_of_offer_shares": _n("number"),
        "waiver_allottees": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "shares_allocated": _n("integer"),
                    "pct_of_offer_shares": _n("number"),
                    "relationship": {"type": "string"},
                    "relationship_category": {"type": "string", "enum": RELATIONSHIPS},
                    "is_also_cornerstone": {"type": "boolean"},
                    "source_page": {"type": "integer"},
                },
                "required": ["name", "shares_allocated", "pct_of_offer_shares", "relationship",
                             "relationship_category", "is_also_cornerstone", "source_page"],
            },
        },
        "top1_placee_pct_of_offer_shares": _n("number"),
        "top25_placees_pct_of_offer_shares": _n("number"),
        "notes": {"type": "string"},
    },
    "required": [
        "offer_price_hkd", "offer_shares_total", "hk_public_offer_subscription_multiple",
        "international_offer_subscription_multiple", "reallocation_or_clawback_triggered",
        "number_of_international_placees", "has_cornerstone_investors", "cornerstones",
        "cornerstone_total_pct_of_offer_shares", "waiver_allottees", "top1_placee_pct_of_offer_shares",
        "top25_placees_pct_of_offer_shares", "notes",
    ],
}

INSTRUCTIONS = """You extract data from a Hong Kong Stock Exchange "allotment results" announcement for an IPO.
The announcement text is given with "=== page N ===" markers. Return one JSON object that follows the schema.

Rules:
- Use only what the document states. If a field is not stated, use null. Never guess.
- Percentages are numbers in percent units: "23.50%" -> 23.5.
- Share counts are integers without commas.
- offer_price_hkd: the final offer price per share in HKD.
- offer_shares_total: final number of offer shares under the global offering, before any exercise of the over-allotment option. If an offer size adjustment option was exercised, include it.
- hk_public_offer_subscription_multiple / international_offer_subscription_multiple: the stated "times" over-subscribed (e.g. "subscribed 96.16 times" -> 96.16). For a range like "approximately 644.25 times" use 644.25.
- reallocation_or_clawback_triggered: true if offer shares were reallocated from the international offering to the Hong Kong public offering (clawback), false if the document says no reallocation, null if not stated.
- cornerstones: every investor listed as a cornerstone investor, in the order listed. Use the English legal name as written (keep "Limited", "Co., Ltd." etc.).
  * shares_allocated, pct_of_offer_shares, pct_of_total_issued_shares_after: the figures in the cornerstone table. If several percentage columns exist, pct_of_total_issued_shares_after is the percentage of the company's total issued share capital (all classes) after the global offering, assuming the over-allotment option is not exercised.
  * existing_shareholder_or_associate: from the table column or text if stated, else null.
  * lockup_end_date: the last day the cornerstone's shares are subject to lock-up, as YYYY-MM-DD, if stated (often in a "lock-up undertakings" table). Else "" (empty string). If the cornerstone's shares are released in several tranches with different dates, use the EARLIEST date and describe the tranches in notes.
  * source_page: page number where the cornerstone table row appears (0 if unclear).
- has_cornerstone_investors: false only if the document states there are no cornerstone investors or no cornerstone section exists.
- cornerstone_total_pct_of_offer_shares: the stated total row; if no total row is stated, null.
- waiver_allottees: placees who were allotted shares under a waiver or consent from the Stock Exchange (for example "allottees with waivers/consents obtained", "placees with the consent under paragraph 5(2)", connected clients, existing shareholders or their close associates). Include cornerstone investors that also appear there and set is_also_cornerstone accordingly. relationship: the stated relationship text, shortened ("" if not stated). relationship_category: pick the closest category. source_page: page of the row (0 if unclear).
- top1 / top25 placees pct_of_offer_shares: from the placee concentration table ("subscription as % of offer shares", assuming the over-allotment option is not exercised). Null if absent.
- notes: one or two short sentences on anything ambiguous (e.g. scenario tables, missing totals). Empty string if nothing.
"""
