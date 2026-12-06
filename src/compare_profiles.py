"""Agreement between two models on the investor-profile task (no gold labels yet).

Usage:
    .venv\\Scripts\\python src\\compare_profiles.py anthropic/claude-opus-5.5 anthropic/claude-haiku-5.5

Writes research/eval_profiles.md and data/eval/profile_disagreements.csv.
"""
import json
import os
import sys

import pandas as pd

from evaluate import name_score


def load(model: str, code: str) -> dict | None:
    p = f"data/extract/profiles/{model.replace('/', '__')}/{code}.json"
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


if __name__ == "__main__":
    a_model, b_model = sys.argv[1], sys.argv[2]
    codes = pd.read_csv("data/gold/profiles_compare_sample.csv", dtype={"stock_code": str})["stock_code"]
    rows, n_a, n_b, matched, type_agree, rel_agree, dom_agree = [], 0, 0, 0, 0, 0, 0
    for code in codes:
        a, b = load(a_model, code), load(b_model, code)
        if not a or not b:
            continue
        ia, ib = a["investors"], b["investors"]
        n_a += len(ia)
        n_b += len(ib)
        used = set()
        for x in ia:
            best = max(((j, name_score(x["name"], y["name"])) for j, y in enumerate(ib) if j not in used),
                       key=lambda t: t[1], default=(None, 0))
            if best[0] is None or best[1] < 0.8:
                rows.append({"code": code, "issue": f"only in {a_model}", "name": x["name"]})
                continue
            used.add(best[0])
            y = ib[best[0]]
            matched += 1
            type_agree += x["investor_type"] == y["investor_type"]
            rel_agree += x["related_to_issuer"] == y["related_to_issuer"]
            dom_agree += x["domicile"] == y["domicile"]
            if x["investor_type"] != y["investor_type"]:
                rows.append({"code": code, "issue": "type differs", "name": x["name"],
                             a_model: x["investor_type"], b_model: y["investor_type"], "evidence_a": x["evidence"]})
        for j, y in enumerate(ib):
            if j not in used:
                rows.append({"code": code, "issue": f"only in {b_model}", "name": y["name"]})
    os.makedirs("data/eval", exist_ok=True)
    dis = pd.DataFrame(rows)
    dis.to_csv("data/eval/profile_disagreements.csv", index=False)
    types = dis[dis["issue"] == "type differs"] if len(dis) else dis
    pair_counts = (types.groupby([a_model, b_model]).size().sort_values(ascending=False).head(8)
                   if len(types) else pd.Series(dtype=int))
    lines = [
        "# Investor profiles: agreement between models", "",
        f"Sample: {len(codes)} prospectus cornerstone chapters (random). No human gold labels yet, so this measures "
        f"agreement, not accuracy.", "",
        f"- Investors found: {a_model} {n_a}, {b_model} {n_b}; matched by name: {matched}",
        f"- investor_type agreement: {type_agree}/{matched} ({type_agree / max(matched, 1):.0%})",
        f"- related_to_issuer agreement: {rel_agree}/{matched} ({rel_agree / max(matched, 1):.0%})",
        f"- domicile agreement: {dom_agree}/{matched} ({dom_agree / max(matched, 1):.0%})", "",
        "Most common type disagreements:", "", pair_counts.to_markdown() if len(pair_counts) else "(none)", "",
        "All disagreements: `data/eval/profile_disagreements.csv`.",
    ]
    open("research/eval_profiles.md", "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))
