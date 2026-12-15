#!/usr/bin/env python3
"""Copy AE kayan-theme differing files to country sites that have WP Vibe.

Requires DISALLOW_FILE_EDIT=false on the target.
Usage:
  python3 tools/sync_ae_theme_diffs.py kw bh eg
  python3 tools/sync_ae_theme_diffs.py --all-wpvibe
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "live" / "ae-theme-diff-manifest.json"
FILES_DIR = ROOT / "live" / "ae-theme-diff-files"
SECRET_DIR = Path.home() / ".config" / "rukn"
DEFAULT_USERS = {"kw": "admin", "bh": "melsaad", "eg": "melsaad", "om": "6GtozEEjQF"}
CTX = ssl.create_default_context()
UA = "RuknConnect/1.0"


def creds(cc: str) -> tuple[str, str]:
    u = os.environ.get(f"WP_USER_{cc.upper()}")
    if not u and (SECRET_DIR / f"WP_USER_{cc.upper()}").exists():
        u = (SECRET_DIR / f"WP_USER_{cc.upper()}").read_text().strip()
    if not u:
        u = DEFAULT_USERS.get(cc) or os.environ.get("WP_USER")
    if not u:
        raise SystemExit(f"Missing username for {cc}")
    if cc == "ae":
        p = os.environ.get("WP_APP_PASS", "")
    else:
        p = os.environ.get(f"WP_APP_PASS_{cc.upper()}", "")
    p = p.replace(" ", "")
    if not p:
        raise SystemExit(f"Missing WP_APP_PASS_{cc.upper()}")
    return u, p


def base(cc: str) -> str:
    return "https://www.rukn-eltatawer.com" if cc == "ae" else f"https://www.rukn-eltatawer.com/{cc}"


def http(method: str, url: str, user: str, password: str, payload=None, timeout: int = 180):
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    headers = {"Authorization": f"Basic {token}", "Accept": "application/json", "User-Agent": UA}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
            body = resp.read().decode()
            try:
                return resp.status, json.loads(body)
            except Exception:
                return resp.status, body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        try:
            return exc.code, json.loads(body)
        except Exception:
            return exc.code, body[:800]


def list_sizes(cc: str) -> dict[str, int | None]:
    u, p = creds(cc)
    q = urllib.parse.urlencode({"scope": "theme", "path": "."})
    st, data = http("GET", f"{base(cc)}/wp-json/wpvibe/v1/file/list?{q}", u, p)
    if st != 200 or not isinstance(data, dict):
        raise SystemExit(f"{cc} file/list failed: {st} {data}")
    return {i["path"]: i.get("size") for i in data.get("files") or [] if i.get("type") == "file"}


def write_file(cc: str, path: str, content: str) -> tuple[int, object]:
    u, p = creds(cc)
    return http(
        "POST",
        f"{base(cc)}/wp-json/wpvibe/v1/file/write",
        u,
        p,
        {"scope": "theme", "path": path, "content": content},
    )


def sync_country(cc: str, paths: list[str], dry_run: bool = False) -> dict:
    before = list_sizes(cc)
    results = []
    for path in paths:
        local = FILES_DIR / path
        if not local.is_file():
            results.append({"path": path, "ok": False, "error": "missing local export"})
            continue
        content = local.read_text(encoding="utf-8")
        ae_size = len(content.encode())
        cur = before.get(path)
        if cur == ae_size:
            # size match — still rewrite if hash needed; size-only skip for speed
            results.append({"path": path, "ok": True, "skipped": True, "reason": "size-already-matches"})
            continue
        if dry_run:
            results.append({"path": path, "ok": True, "dry_run": True, "from": cur, "to": ae_size})
            continue
        st, data = write_file(cc, path, content)
        ok = st == 200
        results.append({"path": path, "ok": ok, "status": st, "response": data if not ok else {"written": True}})
        if not ok and isinstance(data, dict) and data.get("code") == "file_edit_disabled":
            break
    after = None if dry_run else list_sizes(cc)
    mismatched = []
    if after is not None:
        for path in paths:
            local = FILES_DIR / path
            if local.is_file() and after.get(path) != len(local.read_text(encoding="utf-8").encode()):
                mismatched.append(path)
    return {"country": cc, "results": results, "mismatched_after": mismatched}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("countries", nargs="*", help="kw bh eg")
    parser.add_argument("--all-wpvibe", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    paths = [f["path"] for f in manifest["files"]]
    countries = ["kw", "bh", "eg"] if args.all_wpvibe else [c.lower() for c in args.countries]
    if not countries:
        parser.error("Provide countries or --all-wpvibe")
    report = []
    for cc in countries:
        print(f"=== sync {cc} ({'dry-run' if args.dry_run else 'write'}) ===")
        rep = sync_country(cc, paths, dry_run=args.dry_run)
        report.append(rep)
        ok = sum(1 for r in rep["results"] if r.get("ok"))
        print(f"  ok={ok}/{len(rep['results'])} mismatched={rep['mismatched_after']}")
        for r in rep["results"]:
            if not r.get("ok") or r.get("dry_run") or r.get("skipped"):
                print(" ", r)
    out = ROOT / "live" / "theme-sync-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Wrote", out)
    # fail if any hard failure
    for rep in report:
        for r in rep["results"]:
            if not r.get("ok"):
                return 1
        if rep.get("mismatched_after"):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
