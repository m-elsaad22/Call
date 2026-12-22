#!/usr/bin/env python3
"""Shared WordPress REST helpers for tanceq.com/lawyer (RuknConnect)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any


BASE = "https://tanceq.com/lawyer"
UA = "RuknConnect/1.0"
AUTH = ("admin", "VFpABweOrISFH2QOdQJsy0L2")


def _request(
    method: str,
    path: str,
    data: dict[str, Any] | None = None,
    retries: int = 5,
) -> tuple[int, Any]:
    url = path if path.startswith("http") else f"{BASE}{path}"
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
    headers = {
        "User-Agent": UA,
        "Accept": "application/json",
    }
    if body is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"

    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        # Basic auth
        import base64

        token = base64.b64encode(f"{AUTH[0]}:{AUTH[1]}".encode()).decode()
        req.add_header("Authorization", f"Basic {token}")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                code = resp.getcode()
                try:
                    return code, json.loads(raw) if raw else None
                except json.JSONDecodeError:
                    return code, raw
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else {"message": str(e)}
            except json.JSONDecodeError:
                payload = {"message": raw or str(e)}
            # Don't retry hard client errors except 429/408
            if e.code in (408, 429, 500, 502, 503, 504) or e.code == 0:
                last_err = e
                time.sleep(2 ** (attempt + 1))
                continue
            return e.code, payload
        except Exception as e:  # noqa: BLE001 — retry TLS/timeouts
            last_err = e
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f"Request failed after retries: {method} {url}: {last_err}")


def get(path: str) -> tuple[int, Any]:
    return _request("GET", path)


def post(path: str, data: dict[str, Any]) -> tuple[int, Any]:
    return _request("POST", path, data)


def put(path: str, data: dict[str, Any]) -> tuple[int, Any]:
    return _request("PUT" if False else "POST", path, data)  # WP uses POST for updates with id


def create_or_update(
    collection: str,
    slug: str,
    payload: dict[str, Any],
    type_param: str = "",
) -> dict[str, Any]:
    """Create item by slug; if slug exists, update it."""
    q = f"/wp-json/wp/v2/{collection}?slug={slug}&per_page=10&status=any"
    if type_param:
        q += f"&{type_param}"
    code, existing = get(q)
    item = None
    if code == 200 and isinstance(existing, list) and existing:
        item = existing[0]

    body = dict(payload)
    body.setdefault("slug", slug)
    body.setdefault("status", "publish")

    if item:
        iid = item["id"]
        # Do not overwrite carefully set titles if empty payload title
        code2, updated = _request("POST", f"/wp-json/wp/v2/{collection}/{iid}", body)
        return {
            "action": "updated",
            "http": code2,
            "id": iid,
            "slug": slug,
            "link": (updated or {}).get("link") if isinstance(updated, dict) else item.get("link"),
            "raw": updated,
        }

    code2, created = post(f"/wp-json/wp/v2/{collection}", body)
    return {
        "action": "created",
        "http": code2,
        "id": (created or {}).get("id") if isinstance(created, dict) else None,
        "slug": slug,
        "link": (created or {}).get("link") if isinstance(created, dict) else None,
        "raw": created,
    }
