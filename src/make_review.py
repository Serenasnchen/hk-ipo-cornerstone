"""Build review/hand_check.html: a local page for checking extractions by hand against the source PDFs.

Part A (allotment announcements):
  - the 20 gold IPOs: check the gold labels themselves (they were drafted by AI);
  - 15 more IPOs from the full run (stratified by year, fixed seed): check Haiku 5.5's output directly.
Part B (optional, investor types): blind-label every cornerstone investor in 10 prospectus chapters drawn from
  the 40-chapter Opus-vs-Haiku comparison sample. Model labels are not shown.

The page saves progress in the browser (localStorage) and exports a CSV, which src/apply_hand_check.py reads.

Usage:
    .venv\\Scripts\\python src\\make_review.py
"""
import html
import json
import os
import random

import pandas as pd

HAIKU = "anthropic__claude-haiku-5.5"
OPUS = "anthropic__claude-opus-5.5"
EXTRA_SAMPLE = "data/gold/handcheck_extra_sample.csv"
TYPE_SAMPLE = "data/gold/handcheck_type_sample.csv"
OUT = "review/hand_check.html"
SEED = 1710
HKEX = "https://www1.hkexnews.hk"

SCALARS = [
    ("offer_price_hkd", "Final offer price (HKD)"),
    ("offer_shares_total", "Total offer shares (before over-allotment)"),
    ("hk_public_offer_subscription_multiple", "HK public offer: times subscribed"),
    ("international_offer_subscription_multiple", "International offer: times subscribed"),
    ("reallocation_or_clawback_triggered", "Reallocation / clawback triggered"),
    ("number_of_international_placees", "Number of international placees"),
    ("has_cornerstone_investors", "Has cornerstone investors"),
    ("cornerstone_total_pct_of_offer_shares", "Cornerstones' total % of offer shares (stated total row)"),
    ("top1_placee_pct_of_offer_shares", "Top-1 placee, % of offer shares"),
    ("top25_placees_pct_of_offer_shares", "Top-25 placees, % of offer shares"),
]
INVESTOR_TYPES = [
    "sovereign_or_national_state_fund", "local_government_or_soe_platform", "strategic_industry_corporate",
    "asset_manager_long_only", "hedge_fund", "private_equity_or_vc", "insurance", "broker_or_bank_affiliate",
    "family_office_or_individual", "other_or_unclear",
]


def load(path):
    return json.load(open(path, encoding="utf-8"))


def pick_extra(universe: pd.DataFrame, gold: set) -> pd.DataFrame:
    if os.path.exists(EXTRA_SAMPLE):
        return pd.read_csv(EXTRA_SAMPLE, dtype={"stock_code": str})
    rng = random.Random(SEED)
    rows = []
    pool = universe[~universe.stock_code.isin(gold)].copy()
    pool["year"] = pool.announce_date.str[:4]
    for year, n in [("2023", 4), ("2024", 4), ("2025", 4), ("2026", 3)]:
        codes = sorted(c for c in pool[pool.year == year].stock_code
                       if os.path.exists(f"data/extract/allotment/{HAIKU}/{c}.json"))
        rows += rng.sample(codes, n)
    out = universe[universe.stock_code.isin(rows)][["stock_code", "stock_name", "announce_date"]]
    out.to_csv(EXTRA_SAMPLE, index=False)
    return out


def pick_types() -> list[str]:
    if os.path.exists(TYPE_SAMPLE):
        return pd.read_csv(TYPE_SAMPLE, dtype={"stock_code": str}).stock_code.tolist()
    codes = pd.read_csv("data/gold/profiles_compare_sample.csv", dtype={"stock_code": str}).stock_code.tolist()
    codes = [c for c in codes if os.path.exists(f"data/extract/profiles/{OPUS}/{c}.json")
             and load(f"data/extract/profiles/{OPUS}/{c}.json").get("investors")]
    chosen = sorted(random.Random(SEED).sample(sorted(codes), 10))
    pd.DataFrame({"stock_code": chosen}).to_csv(TYPE_SAMPLE, index=False)
    return chosen


def main():
    universe = pd.read_csv("data/universe_hkex.csv", dtype={"stock_code": str})
    docs = pd.read_csv("data/docs_allotment.csv", dtype={"stock_code": str}).set_index("stock_code")
    pros = pd.read_csv("data/docs_prospectus.csv", dtype={"stock_code": str}).set_index("stock_code")
    meta = universe.drop_duplicates("stock_code").set_index("stock_code")
    gold = sorted(f[:-5] for f in os.listdir("data/gold") if f.endswith(".json"))
    extra = pick_extra(universe, set(gold)).stock_code.tolist()

    part_a = []
    for kind, codes in [("gold", gold), ("extra", extra)]:
        for code in codes:
            lab = load(f"data/gold/{code}.json") if kind == "gold" else load(f"data/extract/allotment/{HAIKU}/{code}.json")
            local = docs.loc[code, "pdf"] if code in docs.index else ""
            part_a.append({
                "code": code, "name": meta.loc[code, "stock_name"], "date": meta.loc[code, "announce_date"],
                "set": kind,
                "source": "gold label (AI-drafted)" if kind == "gold" else "Haiku 5.5 output (full run)",
                "local": "../" + str(local).replace("\\", "/") if local else "",
                "online": HKEX + meta.loc[code, "file_link"],
                "text": open(f"data/text/allotment/{code}.txt", encoding="utf-8").read(),
                "scalars": [{"field": f, "label": lbl, "value": lab.get(f)} for f, lbl in SCALARS],
                "cornerstones": [{k: c.get(k) for k in ("name", "shares_allocated", "pct_of_offer_shares",
                                                        "lockup_end_date", "source_page")} for c in lab["cornerstones"]],
                "waivers": [{k: w.get(k) for k in ("name", "relationship_category", "relationship", "source_page")}
                            for w in lab["waiver_allottees"]],
            })

    part_b = []
    for code in pick_types():
        o = load(f"data/extract/profiles/{OPUS}/{code}.json")
        h_path = f"data/extract/profiles/{HAIKU}/{code}.json"
        h = load(h_path) if os.path.exists(h_path) else {"investors": []}
        h_ev = {inv["name"]: inv.get("evidence") for inv in h.get("investors", [])}
        pdf = pros.loc[code, "pdf"] if code in pros.index else ""
        part_b.append({
            "code": code, "name": meta.loc[code, "stock_name"],
            "local": "../" + str(pdf).replace("\\", "/") if pdf else "",
            "text": open(f"data/text/cornerstone/{code}.txt", encoding="utf-8").read(),
            "investors": [{"name": inv["name"], "amount": inv.get("investment_amount_text"),
                           "page": inv.get("source_page"),
                           "quotes": [q for q in (inv.get("evidence"), h_ev.get(inv["name"])) if q]}
                          for inv in o["investors"]],
        })

    os.makedirs("review", exist_ok=True)
    page = TEMPLATE.replace("__DATA__", json.dumps({"a": part_a, "b": part_b, "types": INVESTOR_TYPES},
                                                   ensure_ascii=False).replace("</", "<\\/"))
    open(OUT, "w", encoding="utf-8").write(page)
    n_items = sum(len(d["scalars"]) + len(d["cornerstones"]) + len(d["waivers"]) for d in part_a)
    print(f"{len(part_a)} documents ({n_items} items) + {len(part_b)} chapters "
          f"({sum(len(c['investors']) for c in part_b)} investors) -> {OUT}")


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Hand check: HK IPO cornerstone extraction</title>
<style>
 body{font:14px/1.45 -apple-system,Segoe UI,Arial,sans-serif;margin:0;background:#f6f7f9;color:#1d2330}
 header{position:sticky;top:0;background:#1f4e9c;color:#fff;padding:10px 20px;z-index:5;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
 header b{font-size:16px} header button{background:#fff;color:#1f4e9c;border:0;border-radius:4px;padding:6px 12px;font-weight:600;cursor:pointer}
 main{max-width:1100px;margin:0 auto;padding:16px 20px 80px}
 .intro{background:#fff;border:1px solid #dde2ea;border-radius:6px;padding:12px 16px;margin-bottom:16px}
 .doc{background:#fff;border:1px solid #dde2ea;border-radius:6px;margin:14px 0;padding:12px 16px}
 .doc h3{margin:0 0 4px} .meta{color:#5a6475;font-size:13px;margin-bottom:8px}
 .meta a{margin-right:12px}
 table{border-collapse:collapse;width:100%;margin:6px 0 10px} td,th{border-bottom:1px solid #eef0f4;padding:4px 6px;text-align:left;vertical-align:top}
 th{font-size:12px;color:#5a6475;font-weight:600}
 .val{font-family:Consolas,monospace}
 .vb button{border:1px solid #c5ccd8;background:#fff;border-radius:4px;width:30px;height:26px;cursor:pointer;margin-right:2px}
 .vb button.on.ok{background:#2e8b57;color:#fff;border-color:#2e8b57}
 .vb button.on.bad{background:#c0392b;color:#fff;border-color:#c0392b}
 .vb button.on.unsure{background:#d68910;color:#fff;border-color:#d68910}
 tr.ok td{background:#f1faf4} tr.bad td{background:#fdf1f0} tr.unsure td{background:#fff8ea}
 input.fix{width:100%;box-sizing:border-box;font:13px Consolas,monospace;display:none}
 tr.bad input.fix,tr.unsure input.fix{display:block}
 textarea{width:100%;box-sizing:border-box;font:13px Consolas,monospace;min-height:34px}
 details{margin-top:6px} details pre{white-space:pre-wrap;max-height:420px;overflow:auto;background:#f6f7f9;padding:8px;font-size:12px}
 .done{color:#2e8b57;font-weight:600} .todo{color:#c0392b}
 .small{font-size:12px;color:#5a6475} h2{margin-top:28px}
 select{font-size:13px}
</style></head><body>
<header><b>Hand check</b><span id="prog"></span><button onclick="exportCsv()">Export CSV</button>
<span class="small" style="color:#dfe6f3">Progress is saved in this browser automatically.</span></header>
<main>
<div class="intro">
<p><b>What to do.</b> Open each document (local PDF link; the online HKEXnews link is a backup). For every row, click
<b>&#10003;</b> only after comparing the value with the PDF, <b>&#10007;</b> if it is wrong (then type the correct value in the box), or
<b>?</b> if you cannot tell. For cornerstone rows, write corrections like <code>shares=1234500; lockup=2025-07-08</code>.
Add any cornerstone or waiver allottee that is <b>missing</b> in the box under each table.
When you are done (or want to stop), click <b>Export CSV</b> and save the file as
<code>review/hand_check_results.csv</code>.</p>
<p class="small">Part A: the first 20 documents are the gold set (labels drafted by AI, now verified by you). The next 15
are checked directly against Haiku 5.5's output. Do the 20 gold documents first; the 15 extra are a bonus.
Part B (optional): pick the investor type for each cornerstone investor from the prospectus. Model labels are hidden on
purpose, so your labels are independent.</p>
</div>
<h2>Part A: allotment results announcements</h2><div id="a"></div>
<h2>Part B (optional): investor types, blind labels</h2><div id="b"></div>
</main>
<script>
const D = __DATA__;
const KEY = "hkipo_handcheck_v1";
const S = JSON.parse(localStorage.getItem(KEY) || "{}");
const save = () => { localStorage.setItem(KEY, JSON.stringify(S)); progress(); };
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const show = v => v === null || v === undefined || v === "" ? "(none)" : (typeof v === "number" ? v.toLocaleString("en-US", {maximumFractionDigits: 4}) : String(v));
const ITEMS = [];

function row(id, cells, shown) {
  ITEMS.push({id, shown});
  const st = S[id] || {};
  return `<tr id="r-${esc(id)}" class="${st.v || ""}">${cells}
    <td class="vb" style="white-space:nowrap">${["ok","bad","unsure"].map(v =>
      `<button class="${v} ${st.v === v ? "on" : ""}" onclick="mark('${esc(id)}','${v}')">${{ok:"&#10003;",bad:"&#10007;",unsure:"?"}[v]}</button>`).join("")}
    <input class="fix" placeholder="correct value / comment" value="${esc(st.fix || "")}" oninput="fix('${esc(id)}',this.value)"></td></tr>`;
}
function mark(id, v) {
  S[id] = S[id] || {}; S[id].v = S[id].v === v ? "" : v; S[id].t = new Date().toISOString();
  const tr = document.getElementById("r-" + id); tr.className = S[id].v;
  tr.querySelectorAll(".vb button").forEach(b => b.classList.toggle("on", b.classList.contains(S[id].v)));
  save();
}
function fix(id, val) { S[id] = S[id] || {}; S[id].fix = val; save(); }
function note(id, val) { S[id] = {v: val ? "note" : "", fix: val}; save(); }
function allOk(code) {
  ITEMS.filter(it => it.id.startsWith(code + "|") && !(S[it.id] && S[it.id].v)).forEach(it => mark(it.id, "ok"));
}
function resetDoc(code) {
  if (!confirm("Clear all checks and notes for " + code + "?")) return;
  Object.keys(S).filter(k => k.startsWith(code + "|")).forEach(k => delete S[k]);
  save(); location.reload();
}
function pdf(local, page) { return local ? `${local}${local.endsWith(".pdf") && page ? "#page=" + page : ""}` : ""; }

let a = "";
D.a.forEach((d, i) => {
  a += `<div class="doc" id="doc-${d.code}"><h3>${i + 1}. ${esc(d.code)} ${esc(d.name)}</h3>
  <div class="meta">${esc(d.date)} &middot; checking: <b>${esc(d.source)}</b> &middot;
  ${d.local ? `<a href="${esc(d.local)}" target="_blank">open local document</a>` : ""}
  <a href="${esc(d.online)}" target="_blank">HKEXnews (online)</a>
  <button onclick="allOk('${d.code}')">Mark all unchecked rows in this document &#10003;</button>
  <button onclick="resetDoc('${d.code}')">Reset this document</button>
  <span id="dp-${d.code}" class="small"></span></div>
  <table><tr><th>Field</th><th>Shown value</th><th style="width:230px">Your check</th></tr>`;
  d.scalars.forEach(s => a += row(`${d.code}|scalar|${s.field}`, `<td>${esc(s.label)}</td><td class="val">${esc(show(s.value))}</td>`, s.value ?? ""));
  a += `</table><b>Cornerstone investors</b> <span class="small">(${d.cornerstones.length} listed)</span>
  <table><tr><th>Name</th><th>Shares</th><th>% of offer</th><th>Lock-up ends</th><th>Page</th><th style="width:230px">Your check</th></tr>`;
  d.cornerstones.forEach((c, j) => a += row(`${d.code}|cs|${j}`,
    `<td>${esc(c.name)}</td><td class="val">${esc(show(c.shares_allocated))}</td><td class="val">${esc(show(c.pct_of_offer_shares))}</td>
     <td class="val">${esc(show(c.lockup_end_date))}</td><td>${c.source_page ? `<a href="${esc(pdf(d.local, c.source_page))}" target="_blank">p.${c.source_page}</a>` : ""}</td>`,
    `${c.name} | ${c.shares_allocated} | ${c.pct_of_offer_shares} | ${c.lockup_end_date}`));
  a += `</table><textarea placeholder="Missing cornerstones (one per line: name; shares; % of offer; lock-up end date)" oninput="note('${d.code}|cs_missing',this.value)">${esc((S[d.code + "|cs_missing"] || {}).fix || "")}</textarea>
  <b>Waiver / consent allottees</b> <span class="small">(${d.waivers.length} listed; placees allotted under an HKEX waiver or consent)</span>
  <table><tr><th>Name</th><th>Category</th><th>Stated relationship</th><th>Page</th><th style="width:230px">Your check</th></tr>`;
  d.waivers.forEach((w, j) => a += row(`${d.code}|wa|${j}`,
    `<td>${esc(w.name)}</td><td class="val">${esc(show(w.relationship_category))}</td><td class="small">${esc(w.relationship)}</td>
     <td>${w.source_page ? `<a href="${esc(pdf(d.local, w.source_page))}" target="_blank">p.${w.source_page}</a>` : ""}</td>`,
    `${w.name} | ${w.relationship_category}`));
  a += `</table><textarea placeholder="Missing waiver allottees (one per line: name; category)" oninput="note('${d.code}|wa_missing',this.value)">${esc((S[d.code + "|wa_missing"] || {}).fix || "")}</textarea>
  <textarea placeholder="Other notes on this document" oninput="note('${d.code}|note',this.value)">${esc((S[d.code + "|note"] || {}).fix || "")}</textarea>
  <details><summary class="small">Show extracted text (for Ctrl+F; tables can be scrambled, so trust the PDF)</summary><pre>${esc(d.text)}</pre></details></div>`;
});
document.getElementById("a").innerHTML = a;

let b = "";
D.b.forEach((c, i) => {
  b += `<div class="doc" id="doc-${c.code}"><h3>B${i + 1}. ${esc(c.code)} ${esc(c.name)}</h3>
  <div class="meta">${c.local ? `<a href="${esc(c.local)}" target="_blank">open prospectus</a>` : ""} <span id="dp-${c.code}" class="small"></span></div>
  <table><tr><th>Investor</th><th>Amount</th><th>Page</th><th>Quotes from the chapter</th><th style="width:250px">Your label</th></tr>`;
  c.investors.forEach((inv, j) => {
    const id = `${c.code}|type|${j}`; ITEMS.push({id, shown: inv.name, part: "b"});
    const st = S[id] || {};
    b += `<tr id="r-${esc(id)}"><td>${esc(inv.name)}</td><td class="small">${esc(inv.amount || "")}</td>
      <td>${inv.page ? `<a href="${esc(pdf(c.local, inv.page))}" target="_blank">p.${inv.page}</a>` : ""}</td>
      <td class="small">${inv.quotes.map(q => "&ldquo;" + esc(q) + "&rdquo;").join("<br>")}</td>
      <td><select onchange="S['${esc(id)}']={v:this.value,t:new Date().toISOString()};save()"><option value="">choose...</option>
      ${D.types.concat(["cannot_tell"]).map(t => `<option ${st.v === t ? "selected" : ""}>${t}</option>`).join("")}</select></td></tr>`;
  });
  b += `</table><details><summary class="small">Show chapter text</summary><pre>${esc(c.text)}</pre></details></div>`;
});
document.getElementById("b").innerHTML = b;

function progress() {
  const done = it => S[it.id] && S[it.id].v;
  const a = ITEMS.filter(it => !it.part), b = ITEMS.filter(it => it.part === "b");
  const docsDone = D.a.filter(d => a.filter(it => it.id.startsWith(d.code + "|")).every(done)).length;
  document.getElementById("prog").innerHTML =
    `Part A: ${a.filter(done).length}/${a.length} rows, ${docsDone}/${D.a.length} documents complete &middot; Part B: ${b.filter(done).length}/${b.length}`;
  D.a.forEach(d => { const its = a.filter(it => it.id.startsWith(d.code + "|")); const n = its.filter(done).length;
    document.getElementById("dp-" + d.code).innerHTML = n === its.length ? '<span class="done">complete</span>' : `<span class="todo">${n}/${its.length}</span>`; });
}
progress();

function exportCsv() {
  const q = s => '"' + String(s ?? "").replace(/"/g, '""') + '"';
  const lines = [["item_id", "part", "set", "shown_value", "verdict", "correction_or_comment", "checked_at"].join(",")];
  const setOf = code => (D.a.find(d => d.code === code) || {}).set || "types";
  ITEMS.forEach(it => { const st = S[it.id] || {};
    lines.push([it.id, it.part || "a", setOf(it.id.split("|")[0]), it.shown, st.v || "", st.fix || "", st.t || ""].map(q).join(",")); });
  Object.keys(S).filter(k => /\|(cs_missing|wa_missing|note)$/.test(k) && S[k].fix).forEach(k =>
    lines.push([k, "a", setOf(k.split("|")[0]), "", "note", S[k].fix, ""].map(q).join(",")));
  const blob = new Blob(["﻿" + lines.join("\n")], {type: "text/csv"});
  const link = document.createElement("a"); link.href = URL.createObjectURL(blob); link.download = "hand_check_results.csv"; link.click();
}
</script></body></html>
"""

if __name__ == "__main__":
    main()
