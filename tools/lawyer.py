#!/usr/bin/env python3
"""Tiny client for the tanceq.com/lawyer WordPress install (credentials from ~/.config/rukn)."""
import base64
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://tanceq.com/lawyer"
USER = "admin"
PASS = (Path.home() / ".config/rukn/LAWYER_APP_PASS").read_text().strip()
CTX = ssl.create_default_context()


def http(method, path, payload=None, timeout=40, raw=False, retries=5):
    import time
    last = None
    for i in range(retries):
        try:
            return _http(method, path, payload, timeout, raw)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 + 3 * i)
    raise last


def _http(method, path, payload=None, timeout=40, raw=False):
    url = path if path.startswith("http") else BASE + path
    tok = base64.b64encode(f"{USER}:{PASS}".encode()).decode()
    h = {"Authorization": f"Basic {tok}", "Accept": "application/json", "User-Agent": "RuknConnect/1.0"}
    data = None
    if payload is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            if raw:
                return r.status, body
            return r.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, body[:600]
