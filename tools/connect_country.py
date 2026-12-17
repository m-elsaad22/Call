#!/usr/bin/env python3
"""Authenticate to a country WordPress install under rukn-eltatawer.com/{cc}/.

Usage:
  python3 tools/connect_country.py sa
  python3 tools/connect_country.py sa --out live/connection-sa.json

Credentials:
  WP_USER                 default username (most countries)
  WP_USER_<CC>            per-country username override (KW/BH/EG/OM)
  WP_APP_PASS_<CC>        per-country Application Password
  Fallback session files: /home/ubuntu/.config/rukn/WP_USER_<CC>
                          /home/ubuntu/.config/rukn/WP_APP_PASS_<CC>
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = "https://www.rukn-eltatawer.com"
UA = "RuknConnect/1.0 (+https://github.com/m-elsaad22/Call)"
CTX = ssl.create_default_context()
SECRET_DIR = Path.home() / ".config" / "rukn"

COUNTRY_CODES = ("ae", "sa", "qa", "kw", "bh", "om", "eg", "iq", "jo", "lb")

# Known non-default usernames from operator (overridden by WP_USER_<CC> env/file).
DEFAULT_USERS: dict[str, str] = {
    "kw": "admin",
    "bh": "melsaad",
    "eg": "melsaad",
    "om": "6GtozEEjQF",
}


def _read_secret_file(name: str) -> str | None:
    path = SECRET_DIR / name
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()
    return None


def _user(cc: str | None = None) -> str | None:
    if cc:
        key = f"WP_USER_{cc.upper()}"
        val = os.environ.get(key) or os.environ.get(key.lower()) or _read_secret_file(key)
        if val:
            return val
        if cc.lower() in DEFAULT_USERS:
            return DEFAULT_USERS[cc.lower()]
    return os.environ.get("WP_USER") or os.environ.get("WPVIBE_USER") or os.environ.get("RUKN_WP_USER")


def _password(cc: str) -> str | None:
    key = f"WP_APP_PASS_{cc.upper()}"
    val = os.environ.get(key) or os.environ.get(key.lower())
    if val:
        return val.replace(" ", "")
    file_val = _read_secret_file(key)
    if file_val:
        return file_val.replace(" ", "")
    # AE main site lives at domain root, not /ae/
    if cc.lower() == "ae":
        for env in ("WP_APP_PASS", "WPVIBE_PASS", "RUKN_WP_APP_PASSWORD"):
            if os.environ.get(env):
                return os.environ[env].replace(" ", "")
    return None


def _base(cc: str) -> str:
    cc = cc.lower()
    if cc == "ae":
        return ROOT
    return f"{ROOT}/{cc}"


def _headers(user: str | None = None, password: str | None = None) -> dict[str, str]:
    h = {"User-Agent": UA, "Accept": "application/json"}
    if user and password:
        token = base64.b64encode(f"{user}:{password}".encode()).decode("ascii")
        h["Authorization"] = f"Basic {token}"
    return h


def fetch(url: str, user: str | None = None, password: str | None = None) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=_headers(user, password))
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=45) as resp:
            body = resp.read()
            return {
                "ok": True,
                "status": resp.status,
                "url": resp.geturl(),
                "wp_total": resp.headers.get("X-WP-Total"),
                "body": body,
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        return {
            "ok": False,
            "status": exc.code,
            "url": url,
            "wp_total": None,
            "body": exc.read() if hasattr(exc, "read") else b"",
            "error": f"HTTP {exc.code}",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False,
            "status": None,
            "url": url,
            "wp_total": None,
            "body": b"",
            "error": str(exc),
        }


def decode_json(result: dict[str, Any]) -> Any:
    if not result.get("body"):
        return None
    try:
        return json.loads(result["body"].decode("utf-8"))
    except Exception:
        return None


def connect_country(cc: str) -> dict[str, Any]:
    cc = cc.lower().strip().strip("/")
    base = _base(cc)
    user = _user(cc)
    password = _password(cc)

    index = fetch(f"{base}/wp-json/")
    index_data = decode_json(index) or {}

    me = None
    me_ok = False
    me_status = None
    if user and password:
        me_res = fetch(f"{base}/wp-json/wp/v2/users/me", user=user, password=password)
        me = decode_json(me_res)
        me_status = me_res["status"]
        me_ok = bool(me_res["ok"] and isinstance(me, dict) and me.get("id"))

    posts = fetch(f"{base}/wp-json/wp/v2/posts?per_page=1", user=user, password=password)
    pages = fetch(f"{base}/wp-json/wp/v2/pages?per_page=1", user=user, password=password)

    namespaces = index_data.get("namespaces") or []
    user_source = (
        f"WP_USER_{cc.upper()}"
        if os.environ.get(f"WP_USER_{cc.upper()}") or _read_secret_file(f"WP_USER_{cc.upper()}")
        else ("default-map" if cc in DEFAULT_USERS else "WP_USER")
    )
    pass_source = (
        f"WP_APP_PASS_{cc.upper()}"
        if os.environ.get(f"WP_APP_PASS_{cc.upper()}")
        else ("session-file" if password else None)
    )
    return {
        "connected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "country": cc,
        "base": base,
        "site": {
            "name": index_data.get("name"),
            "url": index_data.get("url"),
            "home": index_data.get("home"),
            "wp_json_ok": index["ok"],
            "wp_json_status": index["status"],
            "namespaces": namespaces,
            "has_wpvibe": "wpvibe/v1" in namespaces,
            "has_kayan": "kayan/v1" in namespaces,
            "has_code_snippets": "code-snippets/v1" in namespaces,
        },
        "auth": {
            "authenticated": me_ok,
            "users_me_status": me_status,
            "user_source": user_source,
            "password_source": pass_source,
            "user": {
                "authenticated": me_ok,
                "id": (me or {}).get("id") if me_ok else None,
                "slug": (me or {}).get("slug") if me_ok else None,
                "roles": (me or {}).get("roles") if me_ok else None,
            },
        },
        "catalog": {
            "posts_total": int(posts["wp_total"]) if posts.get("wp_total") else None,
            "pages_total": int(pages["wp_total"]) if pages.get("wp_total") else None,
            "posts_status": posts["status"],
            "pages_status": pages["status"],
        },
    }


def summarize(snap: dict[str, Any]) -> str:
    site = snap["site"]
    auth = snap["auth"]
    cat = snap["catalog"]
    user = auth.get("user") or {}
    auth_label = "OK" if auth.get("authenticated") else f"FAILED (HTTP {auth.get('users_me_status')})"
    lines = [
        f"Country {snap['country'].upper()} — {site.get('name') or snap['base']}",
        f"  Base     : {snap['base']}",
        f"  wp-json  : HTTP {site.get('wp_json_status')}",
        f"  Namespaces: {', '.join(site.get('namespaces') or [])}",
        f"  WP Vibe  : {'yes' if site.get('has_wpvibe') else 'no'}",
        f"  Auth     : {auth_label}  user_source={auth.get('user_source')} slug={user.get('slug')}",
        f"  Posts    : {cat.get('posts_total')}",
        f"  Pages    : {cat.get('pages_total')}",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Connect to a rukn country WordPress install.")
    parser.add_argument("country", help="Country code: sa, qa, kw, bh, om, eg, ae, …")
    parser.add_argument("--out", default=None, help="Optional snapshot JSON path")
    args = parser.parse_args()
    cc = args.country.lower().strip().strip("/")
    if cc not in COUNTRY_CODES:
        print(f"Unknown country {cc!r}. Known: {', '.join(COUNTRY_CODES)}", file=sys.stderr)
        return 2
    if not _user(cc):
        print(f"Missing username. Set WP_USER or WP_USER_{cc.upper()}.", file=sys.stderr)
        return 2
    if not _password(cc):
        print(
            f"Missing password. Set WP_APP_PASS_{cc.upper()} (or write it to {SECRET_DIR}/WP_APP_PASS_{cc.upper()}).",
            file=sys.stderr,
        )
        return 2
    snap = connect_country(cc)
    out = args.out or f"live/connection-{cc}.json"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    Path(out).write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(summarize(snap))
    print(f"\nSnapshot written to {out}")
    return 0 if snap["auth"]["authenticated"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
