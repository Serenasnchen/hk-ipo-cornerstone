"""Compare model extractions of allotment announcements with the gold labels.

Usage:
    .venv\\Scripts\\python src\\evaluate.py claude-opus-5-5 claude-haiku-5-5

Writes research/eval_allotment.md (summary table) and data/eval/errors_<model>.csv (every mismatch).
"""
import difflib
import json
import os
import re
import sys

import pandas as pd

GOLD = "data/gold"
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}

SCALARS = {  # field -> tolerance (relative for numbers unless noted)
    "offer_price_hkd": ("rel", 0.001),
    "offer_shares_total": ("rel", 0.0),
    "hk_public_offer_subscription_multiple": ("rel", 0.005),
    "international_offer_subscription_multiple": ("rel", 0.005),
    "reallocation_or_clawback_triggered": ("eq", None),
    "number_of_international_placees": ("rel", 0.0),
    "has_cornerstone_investors": ("eq", None),
    "cornerstone_total_pct_of_offer_shares": ("abs", 0.05),
    "top1_placee_pct_of_offer_shares": ("abs", 0.05),
    "top25_placees_pct_of_offer_shares": ("abs", 0.05),
}


def norm(name: str) -> str:
    s = name.lower()
    s = re.sub(r"\(.*?\)", " ", s)  # drop bracketed Chinese names / notes
    s = re.sub(r"\b(co|company|ltd|limited|inc|llc|lp|l\.p\.|plc|the)\b", " ", s)
    return re.sub(r"[^a-z0-9]", "", s)


def acronym(name: str) -> str:
    """'CICC Financial Trading Limited' -> 'ciccft'. Documents often define short names like 'CICC FT'."""
    words = re.sub(r"\(.*?\)", " ", name).replace("&", " ").split()
    stop = {"co", "co.", "co.,", "company", "ltd", "ltd.", "limited", "inc", "inc.", "the", "of", "and", "pte.", "pte"}
    out = [w if w.isupper() and len(w) > 1 else w[0] for w in words if w.lower().strip(",.") not in stop]
    return re.sub(r"[^a-z0-9]", "", "".join(out).lower())


def name_score(a: str, b: str) -> float:
    """1.0 for clear matches (same normalized name, one is a prefix of the other, or a defined short name /
    acronym), otherwise the plain string similarity."""
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    short, long_ = sorted([na, nb], key=len)
    if len(short) >= 4 and long_.startswith(short):
        return 1.0
    if len(short) >= 3 and (short == acronym(b if nb == long_ else a) or short == acronym(a if na == long_ else b)):
        return 1.0
    inner = re.findall(r"\((.*?)\)", a + " " + b)  # e.g. 'OmniVision HK (WILL semiconductor Limited)'
    if any(norm(x) and norm(x) in (na, nb) or norm(x) and (norm(x) == nb or norm(x) == na) for x in inner):
        return 1.0
    return difflib.SequenceMatcher(None, na, nb).ratio()


def same(a, b, kind, tol) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if kind == "eq":
        return a == b
    if kind == "abs":
        return abs(float(a) - float(b)) <= tol
    return abs(float(a) - float(b)) <= tol * max(abs(float(b)), 1e-9)


def match_lists(gold: list, pred: list, key="name"):
    """Greedy name matching; returns list of (g, p) pairs, unmatched gold, unmatched pred."""
    pairs, used = [], set()
    for g in gold:
        best, score = None, 0.0
        for j, p in enumerate(pred):
            if j in used:
                continue
            r = name_score(g[key], p[key])
            if r > score:
                best, score = j, r
        if best is not None and score >= 0.8:
            pairs.append((g, pred[best]))
            used.add(best)
    matched_g = {id(g) for g, _ in pairs}
    return pairs, [g for g in gold if id(g) not in matched_g], [p for j, p in enumerate(pred) if j not in used]


def mdir(model: str) -> str:
    return f"data/extract/allotment/{model.replace('/', '__').replace(':', '_')}"


def evaluate(model: str) -> tuple[dict, list]:
    codes = [f[:-5] for f in os.listdir(GOLD) if f.endswith(".json")]
    tally: dict = {}
    errors = []

    def add(field, ok, code, g=None, p=None):
        t = tally.setdefault(field, [0, 0])
        t[0] += int(ok)
        t[1] += 1
        if not ok:
            errors.append({"code": code, "field": field, "gold": g, "pred": p})

    n_docs = 0
    for code in sorted(codes):
        gold = json.load(open(f"{GOLD}/{code}.json", encoding="utf-8"))
        path = f"{mdir(model)}/{code}.json"
        if not os.path.exists(path):
            add("document_extracted", False, code)
            continue
        n_docs += 1
        pred = json.load(open(path, encoding="utf-8"))
        add("document_extracted", True, code)
        for f, (kind, tol) in SCALARS.items():
            add(f, same(pred.get(f), gold.get(f), kind, tol), code, gold.get(f), pred.get(f))
        # cornerstones
        pairs, miss, extra = match_lists(gold["cornerstones"], pred["cornerstones"])
        for g in miss:
            add("cornerstone_found (recall)", False, code, g["name"], None)
        for g, _ in pairs:
            add("cornerstone_found (recall)", True, code)
        for p in extra:
            add("cornerstone_not_invented (precision)", False, code, None, p["name"])
        for _ in pairs:
            add("cornerstone_not_invented (precision)", True, code)
        for g, p in pairs:
            add("cornerstone.shares_allocated", same(p["shares_allocated"], g["shares_allocated"], "rel", 0.0), code,
                f"{g['name']}: {g['shares_allocated']}", p["shares_allocated"])
            add("cornerstone.pct_of_offer_shares", same(p["pct_of_offer_shares"], g["pct_of_offer_shares"], "abs", 0.05),
                code, f"{g['name']}: {g['pct_of_offer_shares']}", p["pct_of_offer_shares"])
            add("cornerstone.lockup_end_date", (p["lockup_end_date"] or "") == (g["lockup_end_date"] or ""), code,
                f"{g['name']}: {g['lockup_end_date']}", p["lockup_end_date"])
            add("cornerstone.existing_shareholder", p["existing_shareholder_or_associate"] == g["existing_shareholder_or_associate"],
                code, f"{g['name']}: {g['existing_shareholder_or_associate']}", p["existing_shareholder_or_associate"])
        # waiver allottees
        pairs, miss, extra = match_lists(gold["waiver_allottees"], pred["waiver_allottees"])
        for g in miss:
            add("waiver_allottee_found (recall)", False, code, g["name"], None)
        for p in extra:
            add("waiver_allottee_not_invented (precision)", False, code, None, p["name"])
        for g, p in pairs:
            add("waiver_allottee_found (recall)", True, code)
            add("waiver_allottee_not_invented (precision)", True, code)
            add("waiver_allottee.category", p["relationship_category"] == g["relationship_category"], code,
                f"{g['name']}: {g['relationship_category']}", p["relationship_category"])
    # cost
    cost = None
    up = f"{mdir(model)}/usage.csv"
    if os.path.exists(up):
        u = pd.read_csv(up)
        u = u[u.code.astype(str).str.zfill(5).isin(codes)].drop_duplicates("code", keep="last")
        if "cost_usd" in u and u["cost_usd"].notna().any():  # OpenRouter reports the billed cost
            return {"tally": tally, "n_docs": n_docs, "cost_per_doc": u["cost_usd"].mean()}, errors
    if os.path.exists(up) and model in PRICES:
        pin, pout = PRICES[model]
        disc = u["mode"].map({"batch": 0.5}).fillna(1.0)
        c = ((u.input_tokens + u.cache_creation_input_tokens * 1.25 + u.cache_read_input_tokens * 0.1) * pin
             + u.output_tokens * pout) / 1e6 * disc
        cost = c.mean()
    return {"tally": tally, "n_docs": n_docs, "cost_per_doc": cost}, errors


if __name__ == "__main__":
    models = sys.argv[1:]
    verified = False
    if models[:1] == ["--gold"]:
        GOLD, models, verified = models[1], models[2:], True
    n_gold = len([f for f in os.listdir(GOLD) if f.endswith(".json")])
    rows, summaries = {}, {}
    os.makedirs("data/eval", exist_ok=True)
    for m in models:
        res, errors = evaluate(m)
        summaries[m] = res
        pd.DataFrame(errors).to_csv(f"data/eval/{'verified_' if verified else ''}errors_{m.replace('/', '__').replace(':', '_')}.csv", index=False)
        for field, (ok, n) in res["tally"].items():
            rows.setdefault(field, {})[m] = f"{ok}/{n} ({ok / n:.0%})" if n else "-"
    table = pd.DataFrame(rows).T[models]
    title = "hand-verified gold labels" if verified else "gold labels"
    lines = [f"# Allotment extraction: accuracy against {title}", "",
             f"Gold set: {n_gold} IPOs in `{GOLD}/` (stratified, 5 per year 2023-2026).", "",
             table.to_markdown(), ""]
    for m in models:
        c = summaries[m]["cost_per_doc"]
        lines.append(f"- {m}: {summaries[m]['n_docs']} documents extracted; average cost per document "
                     f"{'n/a' if c is None else f'${c:.4f}'}")
    lines.append("\nEvery mismatch is listed in `data/eval/errors_<model>.csv`.")
    caveat = ("- These labels were first drafted by Claude subagents and then checked by Sining against the PDFs "
              "(`research/eval_handcheck.md`)." if verified else
              "- **The gold labels were written by Claude subagents reading each document**, not yet by a person. "
              "Claude models may get an advantage from that. Sining is checking a subset by hand; until then, "
              "read these numbers as agreement with a careful reader, not as accuracy against a human.")
    lines += ["", "## Caveats", "", caveat,
              "- Names are matched leniently: defined short names ('CICC FT' = 'CICC Financial Trading Limited'), "
              "prefixes and bracketed aliases count as the same entity.",
              "- Waiver allottees are the least well-defined field. Gold labellers differed on whether to repeat "
              "every cornerstone allotted under an existing-shareholder waiver (01519). Some misses come from that "
              "rule rather than from reading errors.",
              "- `existing_shareholder`: gold sets false when the text calls the investor an 'Independent Third "
              "Party'. Smaller models often return null there instead."]
    open(f"research/eval_allotment{'_verified' if verified else ''}.md", "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))
