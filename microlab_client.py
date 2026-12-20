"""Tiny client for the Micro-API Lab actors on Apify (run-sync, dataset items)."""
from __future__ import annotations

from typing import Any

import requests

APIFY_BASE = "https://api.apify.com/v2/acts"
ACTORS = {
    "web_to_markdown": "dealerstealer~html-to-markdown",
    "pdf_to_text": "dealerstealer~pdf-to-text-extractor",
    "validate_emails": "dealerstealer~email-validator-mx-check",
}
MAX_ITEMS = 25


class MicroLabError(RuntimeError):
    pass


def as_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        value = value.replace(",", "\n").split("\n")
    out = [str(v).strip() for v in value if str(v).strip()]
    return out[:MAX_ITEMS]


def run_actor(token: str, key: str, payload: dict, timeout: int = 240) -> list[dict]:
    if not token:
        raise MicroLabError("Apify API token is missing.")
    url = f"{APIFY_BASE}/{ACTORS[key]}/run-sync-get-dataset-items"
    try:
        resp = requests.post(
            url,
            params={"timeout": timeout - 20},
            json=payload,
            headers={"Authorization": f"Bearer {token}", "User-Agent": "microlab-dify/0.0.1"},
            timeout=timeout,
        )
    except requests.RequestException as e:
        raise MicroLabError(f"Network error calling Apify: {type(e).__name__}") from e
    if resp.status_code == 401:
        raise MicroLabError("Apify rejected the token (HTTP 401). Check it in Apify Console > Settings > API & Integrations.")
    if resp.status_code >= 400:
        raise MicroLabError(f"Apify returned HTTP {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    if not isinstance(data, list):
        raise MicroLabError("Unexpected response from Apify.")
    return data


def check_token(token: str) -> None:
    resp = requests.get("https://api.apify.com/v2/users/me",
                        headers={"Authorization": f"Bearer {token}"}, timeout=20)
    if resp.status_code != 200:
        raise MicroLabError(f"Token check failed (HTTP {resp.status_code}).")
