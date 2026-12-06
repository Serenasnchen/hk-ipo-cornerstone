"""Minimal OpenRouter client (OpenAI-compatible chat completions API) for JSON extraction.

The course provides an OpenRouter key (Lab 4, https://fund.som.chat/account/tokens). Put it in .env:
    OPENROUTER_API_KEY=sk-or-...
"""
import json
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
BASE = "https://openrouter.ai/api/v1"


def _headers() -> dict:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set (add it to .env)")
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
            "X-Title": "CPSC1710 HK IPO cornerstone project"}


def key_info() -> dict:
    """Budget and usage of the current key (no model call, no cost)."""
    r = requests.get(f"{BASE}/key", headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.json().get("data", {})


def complete_json(model: str, system: str, user: str, schema: dict, effort: str = "medium",
                  max_tokens: int = 16000, retries: int = 3) -> tuple[dict, dict]:
    """One chat completion constrained to `schema`. Returns (parsed JSON, usage dict incl. cost in USD)."""
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "extraction", "strict": True, "schema": schema}},
        "reasoning": {"effort": effort},
        "usage": {"include": True},
        "provider": {"require_parameters": True},  # only route to providers that support structured outputs
    }
    last = None
    for attempt in range(retries):
        try:
            r = requests.post(f"{BASE}/chat/completions", headers=_headers(), json=body, timeout=600)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                time.sleep(10 * (attempt + 1))
                continue
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
            d = r.json()
            if "error" in d:
                raise RuntimeError(f"API error: {str(d['error'])[:300]}")
            choice = d["choices"][0]
            if choice.get("finish_reason") == "length":
                raise RuntimeError("hit max_tokens")
            content = choice["message"]["content"] or ""
            content = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            u = d.get("usage", {}) or {}
            usage = {"model_served": d.get("model"), "input_tokens": u.get("prompt_tokens"),
                     "output_tokens": u.get("completion_tokens"), "cost_usd": u.get("cost")}
            return json.loads(content), usage
        except (requests.RequestException, json.JSONDecodeError) as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed after {retries} attempts: {last}")
