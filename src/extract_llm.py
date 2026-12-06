"""LLM extraction with Claude (structured outputs), two tasks:

  allotment  - allotment-results announcement -> offer facts, cornerstones, waiver allottees, placee concentration
  profiles   - prospectus cornerstone chapter -> who each cornerstone investor is (type, domicile, relationship)

Two back ends: OpenRouter with the course key (mode `openrouter`, model ids like "anthropic/claude-opus-5.5"),
or the Anthropic API directly (modes `run` / `submit` / `collect`, model ids like "claude-opus-5-5").

    .venv\\Scripts\\python src\\extract_llm.py openrouter --task allotment --model anthropic/claude-haiku-5.5 --codes data\\gold\\gold_sample.csv

Usage with the Anthropic API (the API key is read from .env):
    # synchronous, a few documents (pilot / gold set)
    .venv\\Scripts\\python src\\extract_llm.py run     --task allotment --model claude-opus-5-5 --codes data\\gold\\gold_sample.csv
    # Message Batches API (50% cheaper), all documents
    .venv\\Scripts\\python src\\extract_llm.py submit  --task allotment --model claude-opus-5-5 --codes data\\universe_hkex.csv
    .venv\\Scripts\\python src\\extract_llm.py collect --task allotment --model claude-opus-5-5 --batch <batch_id>

Outputs:
    data/extract/<task>/<model>/<code>.json   one validated JSON object per IPO
    data/extract/<task>/<model>/usage.csv     tokens per request (for cost reporting)
"""
import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import anthropic
import pandas as pd
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))
import schema  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

MAX_TOKENS = 16000
SERVER_FALLBACK_MODELS = {"claude-opus-5-5", "claude-sonnet-5-5"}  # Haiku has no server-side fallback

TASKS = {
    "allotment": {"instructions": schema.INSTRUCTIONS, "schema": schema.JSON_SCHEMA,
                  "model": schema.AllotmentExtraction, "text": "data/text/allotment/{code}.txt",
                  "label": "Announcement text"},
    "profiles": {"instructions": schema.PROFILE_INSTRUCTIONS, "schema": schema.PROFILE_SCHEMA,
                 "model": schema.CornerstoneChapter, "text": "data/text/cornerstone/{code}.txt",
                 "label": "Prospectus cornerstone chapter"},
}
TASK = "allotment"  # set from the command line


def model_dir_name(model: str) -> str:
    """'anthropic/claude-opus-5.5' -> 'anthropic__claude-opus-5.5' (folder-safe)."""
    return model.replace("/", "__").replace(":", "_")


def out_dir(model: str) -> str:
    d = os.path.join("data", "extract", TASK, model_dir_name(model))
    os.makedirs(d, exist_ok=True)
    return d


def read_codes(path: str) -> list[str]:
    df = pd.read_csv(path, dtype={"stock_code": str})
    return [c.zfill(5) for c in df["stock_code"]]


def request_params(model: str, code: str, effort: str) -> dict:
    t = TASKS[TASK]
    text = open(t["text"].format(code=code), encoding="utf-8").read()
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        # Shared instructions first, cached across requests (only effective above the model's minimum prefix).
        "system": [{"type": "text", "text": t["instructions"], "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": f"Stock code {code}. {t['label']}:\n\n{text}"}],
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": t["schema"]}},
    }


def has_text(code: str) -> bool:
    p = TASKS[TASK]["text"].format(code=code)
    return os.path.exists(p) and os.path.getsize(p) > 200


def save(model: str, code: str, message, usage_rows: list) -> str:
    if message.stop_reason == "refusal":
        return "refusal"
    if message.stop_reason == "max_tokens":
        return "max_tokens"
    text = next((b.text for b in message.content if b.type == "text"), "")
    data = json.loads(text)
    TASKS[TASK]["model"].model_validate(data)  # raises if the shape is wrong
    with open(os.path.join(out_dir(model), f"{code}.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    u = message.usage
    usage_rows.append({"code": code, "model": message.model, "input_tokens": u.input_tokens,
                       "output_tokens": u.output_tokens,
                       "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
                       "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0})
    return "ok"


def append_usage(model: str, rows: list, mode: str) -> None:
    if not rows:
        return
    path = os.path.join(out_dir(model), "usage.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["mode"])
        if new:
            w.writeheader()
        for r in rows:
            w.writerow(r | {"mode": mode})


def run_sync(model: str, codes: list[str], effort: str, workers: int = 4) -> None:
    client = anthropic.Anthropic()
    usage_rows: list = []

    def one(code: str) -> tuple[str, str]:
        params = request_params(model, code, effort)
        try:
            if model in SERVER_FALLBACK_MODELS:
                msg = client.beta.messages.create(**params, betas=["server-side-fallback-2026-07-01"],
                                                  fallbacks="default")
            else:
                msg = client.messages.create(**params)
            return code, save(model, code, msg, usage_rows)
        except anthropic.RateLimitError:
            time.sleep(30)
            return code, "rate_limited"
        except (anthropic.APIStatusError, anthropic.APIConnectionError, json.JSONDecodeError, ValueError) as e:
            return code, f"error: {type(e).__name__}: {str(e)[:200]}"

    codes = [c for c in codes if has_text(c)]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, codes))
    append_usage(model, usage_rows, "sync")
    for code, status in results:
        if status != "ok":
            print(code, status)
    print(f"{sum(s == 'ok' for _, s in results)}/{len(results)} ok -> {out_dir(model)}")


def run_openrouter(model: str, codes: list[str], effort: str, workers: int = 6) -> None:
    """Same task through OpenRouter (course key). No batch API there, so run concurrently and skip
    documents that already have an output file (safe to re-run after interruptions)."""
    import openrouter

    t = TASKS[TASK]
    todo = [c for c in codes if has_text(c) and not os.path.exists(os.path.join(out_dir(model), f"{c}.json"))]
    usage_rows: list = []

    def one(code: str) -> tuple[str, str]:
        text = open(t["text"].format(code=code), encoding="utf-8").read()
        try:
            data, usage = openrouter.complete_json(model, t["instructions"],
                                                   f"Stock code {code}. {t['label']}:\n\n{text}", t["schema"], effort,
                                                   max_tokens=MAX_TOKENS)
            t["model"].model_validate(data)
        except Exception as e:  # record and continue; failures are retried on the next run
            return code, f"error: {type(e).__name__}: {str(e)[:200]}"
        with open(os.path.join(out_dir(model), f"{code}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        usage_rows.append({"code": code} | usage)
        return code, "ok"

    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, todo))
    append_usage(model, usage_rows, "openrouter")
    for code, status in results:
        if status != "ok":
            print(code, status)
    spent = sum((r.get("cost_usd") or 0) for r in usage_rows)
    print(f"{sum(s == 'ok' for _, s in results)}/{len(results)} ok -> {out_dir(model)}; cost this run ${spent:.3f}")


def submit_batch(model: str, codes: list[str], effort: str) -> None:
    client = anthropic.Anthropic()
    todo = [c for c in codes if has_text(c) and not os.path.exists(os.path.join(out_dir(model), f"{c}.json"))]
    requests = [Request(custom_id=f"ipo-{c}", params=MessageCreateParamsNonStreaming(**request_params(model, c, effort)))
                for c in todo]
    batch = client.messages.batches.create(requests=requests)
    with open(os.path.join(out_dir(model), f"batch_{batch.id}.json"), "w") as f:
        json.dump({"batch_id": batch.id, "n": len(requests), "effort": effort}, f)
    print(f"submitted {len(requests)} requests; batch id {batch.id}")


def collect_batch(model: str, batch_id: str) -> None:
    client = anthropic.Anthropic()
    batch = client.messages.batches.retrieve(batch_id)
    if batch.processing_status != "ended":
        print(f"status {batch.processing_status}; counts {batch.request_counts}")
        return
    usage_rows: list = []
    status: dict = {}
    for result in client.messages.batches.results(batch_id):
        code = result.custom_id.removeprefix("ipo-")
        if result.result.type == "succeeded":
            try:
                status[code] = save(model, code, result.result.message, usage_rows)
            except (json.JSONDecodeError, ValueError) as e:
                status[code] = f"invalid: {e}"
        else:
            status[code] = result.result.type
    append_usage(model, usage_rows, "batch")
    bad = {k: v for k, v in status.items() if v != "ok"}
    print(f"{len(status) - len(bad)}/{len(status)} ok; problems: {bad}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "submit", "collect", "openrouter"])
    ap.add_argument("--task", choices=list(TASKS), default="allotment")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--codes")
    ap.add_argument("--batch")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--max-tokens", type=int, default=MAX_TOKENS)
    a = ap.parse_args()
    TASK = a.task
    MAX_TOKENS = a.max_tokens
    if a.mode == "openrouter":
        run_openrouter(a.model, read_codes(a.codes), a.effort)
    elif a.mode == "run":
        run_sync(a.model, read_codes(a.codes), a.effort)
    elif a.mode == "submit":
        submit_batch(a.model, read_codes(a.codes), a.effort)
    else:
        collect_batch(a.model, a.batch)
