"""Read the CSV exported from review/hand_check.html and turn it into results.

1. Gold documents that were checked completely -> corrected copies in data/gold_verified/<code>.json
   (the original AI-drafted labels in data/gold/ are kept unchanged).
2. Extra documents (Haiku output checked directly) -> human-verified accuracy of Haiku 5.5.
3. Investor types (blind human labels) -> accuracy of Opus 5.5 and Haiku 5.5 against the human label.
Writes research/eval_handcheck.md. Then re-score the four models on the verified gold set with
    .venv\\Scripts\\python src\\evaluate.py --gold data\\gold_verified <models...>

Usage:
    .venv\\Scripts\\python src\\apply_hand_check.py review\\hand_check_results.csv [--out-gold DIR] [--report PATH]

Correction syntax typed in the page:
    scalar rows:      the correct value (number, true/false, or "none")
    cornerstone rows: "shares=1234500; pct=9.22; lockup=2025-07-08; name=..." or "remove"
    waiver rows:      "category=connected_client; name=..." or "remove"
    missing boxes:    one per line, "name; shares; pct; lockup" (cornerstones) or "name; category" (waivers)
"""
import argparse
import copy
import json
import os
import re

import pandas as pd

from evaluate import name_score

HAIKU = "anthropic__claude-haiku-5.5"
OPUS = "anthropic__claude-opus-5.5"
CS_KEYS = {"name": "name", "shares": "shares_allocated", "pct": "pct_of_offer_shares", "pct_of_offer": "pct_of_offer_shares",
           "lockup": "lockup_end_date", "page": "source_page", "source_page": "source_page"}
MIN_SECONDS = 60  # a document confirmed less than a minute after the previous one is not counted as checked
WA_KEYS = {"name": "name", "category": "relationship_category"}


def parse_value(s: str):
    s = s.strip().replace(",", "")
    if s.lower().strip("()") in ("", "none", "null", "n/a"):
        return None
    if s.lower() in ("true", "yes"):
        return True
    if s.lower() in ("false", "no"):
        return False
    try:
        f = float(s.rstrip("%"))
        return int(f) if f.is_integer() and "." not in s else f
    except ValueError:
        return s


def parse_pairs(s: str, keys: dict) -> dict | None:
    out = {}
    for part in re.split(r";", s):
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        k = k.strip().lower()
        if k not in keys:
            return None
        field = keys[k]
        v = v.strip()
        if field == "pct_of_offer_shares" and " " in v:  # "(none) with a comment" -> keep the value part
            v = v.split()[0].rstrip(";,")
        out[field] = v if field in ("name", "lockup_end_date", "relationship_category") else parse_value(v)
    return out or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out-gold", default="data/gold_verified")
    ap.add_argument("--report", default="research/eval_handcheck.md")
    args = ap.parse_args()

    df = pd.read_csv(args.csv, dtype=str, encoding="utf-8-sig").fillna("")
    df["code"] = df.item_id.str.split("|").str[0]
    df["kind"] = df.item_id.str.split("|").str[1]
    manual, lines = [], ["# Hand check of the extraction (Sining, against the source PDFs)", ""]

    # ---- 0. which documents count as checked ----
    # The page records when each row was last clicked. A document counts as checked when its last click came at
    # least MIN_SECONDS after the previous document's last click (time to open and read the PDF), or when it has a
    # correction or an "unsure" mark. Documents confirmed faster are reported as "confirmed in bulk" and left out
    # of every accuracy number below.
    a = df[df.part == "a"]
    rows_a = a[a.verdict != "note"].copy()
    rows_a["t"] = pd.to_datetime(rows_a.checked_at, errors="coerce")
    last = rows_a.groupby("code").t.max().dropna().sort_values()
    spent = last.diff().dt.total_seconds()
    flagged = set(rows_a[rows_a.verdict.isin(["bad", "unsure"])].code)
    complete_all = {c for c, g in rows_a.groupby("code") if (g.verdict != "").all()}
    explicit = set()
    if "review_method" in rows_a.columns:
        explicit = set(rows_a[rows_a.review_method == "source_document_individual_review"].code)
    counted = {c for c in complete_all if c in flagged or c in explicit or
               (pd.notna(spent.get(c)) and spent[c] >= MIN_SECONDS)}
    bulk = sorted(complete_all - counted)
    a = a[a.code.isin(counted) | (a.set == "types")]

    # ---- 1. gold documents ----
    gold_rows = a[(a.set == "gold") & (a.verdict != "note")]
    complete = sorted(c for c in counted if c in set(gold_rows.code))
    if os.path.isdir(args.out_gold):  # rebuild from scratch so no stale "verified" file survives
        for f in os.listdir(args.out_gold):
            if f.endswith(".json"):
                os.remove(os.path.join(args.out_gold, f))
    os.makedirs(args.out_gold, exist_ok=True)
    changes = []
    lines += [f"Rule: a document counts as checked if it has review_method=source_document_individual_review, "
              f"if at least {MIN_SECONDS} seconds passed since the previous document was finished, or if it has "
              "a correction or an 'unsure' mark.", "",
              f"- Counted as checked: {len(counted)} documents ({', '.join(sorted(counted)) or 'none'}).",
              f"- Confirmed in bulk, not counted: {len(bulk)} documents ({', '.join(bulk) or 'none'}).", ""]
    for code in complete:
        g = json.load(open(f"data/gold/{code}.json", encoding="utf-8"))
        new = copy.deepcopy(g)
        drop_cs, drop_wa = set(), set()
        for _, r in a[(a.code == code)].iterrows():
            kind, fix = r.kind, r.correction_or_comment.strip()
            if r.verdict == "bad":
                if kind == "scalar":
                    field = r.item_id.split("|")[2]
                    new[field] = parse_value(fix)
                    changes.append((code, field, g.get(field), new[field]))
                elif kind in ("cs", "wa"):
                    i = int(r.item_id.split("|")[2])
                    if fix.lower() == "remove":
                        (drop_cs if kind == "cs" else drop_wa).add(i)
                        changes.append((code, f"{kind}[{i}] removed", r.shown_value, None))
                        continue
                    upd = parse_pairs(fix, CS_KEYS if kind == "cs" else WA_KEYS)
                    if upd is None:
                        manual.append((code, r.item_id, fix))
                        continue
                    target = new["cornerstones" if kind == "cs" else "waiver_allottees"][i]
                    for k, v in upd.items():
                        changes.append((code, f"{kind}[{i}].{k}", target.get(k), v))
                        target[k] = v
            elif r.verdict == "note" and fix and kind in ("cs_missing", "wa_missing"):
                for ln in [x for x in fix.splitlines() if x.strip()]:
                    parts = [p.strip() for p in ln.split(";")]
                    if kind == "cs_missing" and len(parts) >= 4:
                        new["cornerstones"].append({"name": parts[0], "shares_allocated": parse_value(parts[1]),
                                                    "pct_of_offer_shares": parse_value(parts[2]),
                                                    "pct_of_total_issued_shares_after": None,
                                                    "existing_shareholder_or_associate": None,
                                                    "lockup_end_date": parts[3], "source_page": 0})
                    elif kind == "wa_missing" and len(parts) >= 2:
                        new["waiver_allottees"].append({"name": parts[0], "is_also_cornerstone": False,
                                                        "relationship": "", "relationship_category": parts[1],
                                                        "source_page": 0})
                    else:
                        manual.append((code, r.item_id, ln))
                        continue
                    changes.append((code, f"added via {kind}", None, parts[0]))
        new["cornerstones"] = [c for i, c in enumerate(new["cornerstones"]) if i not in drop_cs]
        new["waiver_allottees"] = [w for i, w in enumerate(new["waiver_allottees"]) if i not in drop_wa]
        json.dump(new, open(f"{args.out_gold}/{code}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    n_gold = df[(df.part == "a") & (df.set == "gold")].code.nunique()
    unsure = gold_rows[gold_rows.verdict == "unsure"]
    lines += ["## 1. Gold set (labels first drafted by AI)", "",
              f"- Documents counted as checked: **{len(complete)} of {n_gold}** (copied with corrections to `{args.out_gold}/`).",
              f"- Rows checked: {int((gold_rows.verdict != '').sum())}; marked wrong: {int((gold_rows.verdict == 'bad').sum())}; "
              f"unsure: {len(unsure)}.",
              f"- Corrections applied: {len(changes)}.", ""]
    if changes:
        lines += ["| Document | What | AI-drafted label | Corrected |", "|---|---|---|---|"]
        cell = lambda x: str(x).replace("|", "/")
        lines += [f"| {c} | {w} | {cell(o)} | {cell(n)} |" for c, w, o, n in changes] + [""]

    # ---- 2. extra documents: Haiku output checked directly ----
    ex = a[(a.set == "extra") & (a.verdict.isin(["ok", "bad", "unsure"]))]
    lines += ["## 2. Haiku 5.5 output checked directly (documents outside the gold set)", ""]
    if len(ex):
        tab = []
        for kind, label in [("scalar", "Deal-level fields"), ("cs", "Cornerstone rows (name, shares, %, lock-up)"),
                            ("wa", "Waiver-allottee rows (precision)")]:
            sub = ex[(ex.kind == kind) & (ex.verdict != "unsure")]
            if len(sub):
                tab.append(f"| {label} | {int((sub.verdict == 'ok').sum())}/{len(sub)} ({(sub.verdict == 'ok').mean():.0%}) |")
        notes = a[(a.set == "extra") & (a.verdict == "note")]
        miss_cs = sum(len([x for x in t.splitlines() if x.strip()]) for t in notes[notes.kind == "cs_missing"].correction_or_comment)
        miss_wa = sum(len([x for x in t.splitlines() if x.strip()]) for t in notes[notes.kind == "wa_missing"].correction_or_comment)
        lines += [f"Documents with at least one check: {ex.code.nunique()}.", "", "| Item | Correct |", "|---|---|"] + tab + [
            "", f"- Cornerstones the model missed: {miss_cs}. Waiver allottees the model missed: {miss_wa}.", ""]
    else:
        lines += ["Not checked yet.", ""]

    # ---- 3. investor types ----
    b = df[(df.part == "b") & (df.verdict != "")]
    lines += ["## 3. Investor types (blind human labels)", ""]
    if len(b):
        rows = []
        for _, r in b.iterrows():
            i = int(r.item_id.split("|")[2])
            o = json.load(open(f"data/extract/profiles/{OPUS}/{r.code}.json", encoding="utf-8"))["investors"]
            hp = f"data/extract/profiles/{HAIKU}/{r.code}.json"
            h = json.load(open(hp, encoding="utf-8"))["investors"] if os.path.exists(hp) else []
            # Haiku may spell the name differently: match leniently, as in evaluate.py
            best = max(h, key=lambda x: name_score(x["name"], o[i]["name"]), default=None)
            h_lab = best["investor_type"] if best and name_score(best["name"], o[i]["name"]) >= 0.8 else "(not found)"
            # Fallback: both models list investors in chapter order; with equal counts, take the same position when
            # the names still overlap (e.g. Haiku used the defined short name "Shangrao High-speed Industrial").
            if h_lab == "(not found)" and len(h) == len(o) and name_score(h[i]["name"], o[i]["name"]) >= 0.4:
                h_lab = h[i]["investor_type"]
            rows.append({"code": r.code, "investor": r.shown_value, "human": r.verdict,
                         "opus": o[i]["investor_type"], "haiku": h_lab})
        t = pd.DataFrame(rows)
        t.to_csv("data/eval/handcheck_types.csv", index=False)
        lab = t[t.human != "cannot_tell"]
        tb = pd.to_datetime(b.checked_at, errors="coerce").sort_values()
        lines += ["Labels were chosen without seeing either model's label, from the chapter text and the two models' "
                  f"evidence quotes (median {tb.diff().dt.total_seconds().median():.0f} s per investor). Opus's "
                  "quotes tend to be more informative, which may favour Opus somewhat.", ""]
        lines += [f"Investors labelled: {len(t)} in {t.code.nunique()} chapters ({len(t) - len(lab)} marked 'cannot tell').", "",
                  "| Model | Agrees with human label |", "|---|---|",
                  f"| Opus 5.5 | {(lab.opus == lab.human).sum()}/{len(lab)} ({(lab.opus == lab.human).mean():.0%}) |",
                  f"| Haiku 5.5 | {(lab.haiku == lab.human).sum()}/{len(lab)} ({(lab.haiku == lab.human).mean():.0%}) |",
                  ]
        casc = lab.apply(lambda r: r.opus if r.haiku in ("other_or_unclear", "(not found)") else r.haiku, axis=1)
        # same rule as the full run (data/cascade_profiles_codes.csv): escalate a chapter when Haiku's own output
        # has at least one "other_or_unclear" investor
        esc = {c for c in lab.code.unique() if any(
            x["investor_type"] == "other_or_unclear" for x in json.load(open(
                f"data/extract/profiles/{HAIKU}/{c}.json", encoding="utf-8")).get("investors", []))}
        casc_ch = lab.apply(lambda r: r.opus if r.code in esc else r.haiku, axis=1)
        lines += [f"| Cascade, per investor (Haiku; Opus where Haiku says unclear or misses the investor) | "
                  f"{(casc == lab.human).sum()}/{len(lab)} ({(casc == lab.human).mean():.0%}) |",
                  f"| Cascade, per chapter (Opus for the whole chapter if Haiku answers 'unclear' for anyone; "
                  f"{len(esc)} of {lab.code.nunique()} chapters escalated) | "
                  f"{(casc_ch == lab.human).sum()}/{len(lab)} ({(casc_ch == lab.human).mean():.0%}) |",
                  "", f"Haiku's {(lab.haiku != lab.human).sum()} disagreements: "
                  f"{((lab.haiku != lab.human) & (lab.haiku == 'other_or_unclear')).sum()} 'other_or_unclear', "
                  f"{(lab.haiku == '(not found)').sum()} investors missing from its list, "
                  f"{((lab.haiku != lab.human) & ~lab.haiku.isin(['other_or_unclear', '(not found)'])).sum()} a different type.",
                  "", "Row-level detail: `data/eval/handcheck_types.csv`.", ""]
    else:
        lines += ["Not labelled yet.", ""]

    if manual:
        lines += ["## Corrections that need a manual fix (syntax not recognised)", ""]
        lines += [f"- {c} `{i}`: {f}" for c, i, f in manual]
    open(args.report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
