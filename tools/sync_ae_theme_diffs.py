#!/usr/bin/env python3
"""Copy only the kayan-theme files that differ from the UAE (AE) install to country installs.

Per country: back up the current file, write the AE version, verify by re-reading,
health-check the site, and roll back from backups if anything fails.

Requires WP Vibe on the target and DISALLOW_FILE_EDIT=false.

Usage:
  python3 tools/sync_ae_theme_diffs.py kw            # one country
  python3 tools/sync_ae_theme_diffs.py kw bh eg sa qa om
  python3 tools/sync_ae_theme_diffs.py kw --dry-run
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET_DIR = Path.home() / ".config" / "rukn"
BACKUP_DIR = Path.home() / "rukn-backup"
DEFAULT_USERS = {"kw": "admin", "bh": "melsaad", "eg": "melsaad", "om": "6GtozEEjQF"}
IGNORE_SUFFIXES = ("error_log", ".log", ".DS_Store")
CTX = ssl.create_default_context()
UA = "RuknConnect/1.0"


def creds(cc: str) -> tuple[str, str]:
    u = os.environ.get(f"WP_USER_{cc.upper()}")
    f = SECRET_DIR / f"WP_USER_{cc.upper()}"
    if not u and f.exists():
        u = f.read_text().strip()
    u = u or DEFAULT_USERS.get(cc) or os.environ.get("WP_USER")
    key = "WP_APP_PASS" if cc == "ae" else f"WP_APP_PASS_{cc.upper()}"
    p = os.environ.get(key, "").replace(" ", "")
    if not u or not p:
        raise SystemExit(f"Missing credentials for {cc}")
    return u, p


def base(cc: str) -> str:
    return "https://www.rukn-eltatawer.com" if cc == "ae" else f"https://www.rukn-eltatawer.com/{cc}"


def http(method: str, url: str, cc: str, payload=None, timeout: int = 180):
    user, password = creds(cc)
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    headers = {"Authorization": f"Basic {token}", "Accept": "application/json", "User-Agent": UA}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        try:
            return exc.code, json.loads(body)
        except Exception:
            return exc.code, body[:500]


def sizes(cc: str) -> dict[str, int | None]:
    q = urllib.parse.urlencode({"scope": "theme", "path": "."})
    st, data = http("GET", f"{base(cc)}/wp-json/wpvibe/v1/file/list?{q}", cc)
    if st != 200:
        raise SystemExit(f"{cc} file/list failed: {st} {data}")
    return {i["path"]: i.get("size") for i in data["files"] if i["type"] == "file"}


def read_file(cc: str, path: str) -> str:
    st, data = http("POST", f"{base(cc)}/wp-json/wpvibe/v1/file/read", cc, {"scope": "theme", "path": path})
    if st != 200:
        raise RuntimeError(f"read {cc}:{path} -> {st} {data}")
    return data["content"]


def write_file(cc: str, path: str, content: str) -> None:
    st, data = http(
        "POST", f"{base(cc)}/wp-json/wpvibe/v1/file/write", cc, {"scope": "theme", "path": path, "content": content}
    )
    if st != 200:
        raise RuntimeError(f"write {cc}:{path} -> {st} {data}")


def draft_create(cc: str) -> None:
    st, data = http("POST", f"{base(cc)}/wp-json/wpvibe/v1/draft-theme", cc, {})
    if st != 200:
        raise RuntimeError(f"draft create {cc} -> {st} {data}")


def draft_delete(cc: str) -> None:
    http("POST", f"{base(cc)}/wp-json/wpvibe/v1/draft-theme/delete", cc, {})


def draft_publish(cc: str) -> None:
    st, data = http("POST", f"{base(cc)}/wp-json/wpvibe/v1/draft-theme/publish", cc, {})
    if st != 200:
        raise RuntimeError(f"draft publish {cc} -> {st} {data}")


def health(cc: str) -> tuple[bool, dict]:
    b = base(cc)
    urls = [b + "/", b + "/wp-json/", b + "/wp-sitemap.xml"]
    out = {}
    ok = True
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, context=CTX, timeout=60) as resp:
                out[url] = resp.status
        except urllib.error.HTTPError as exc:
            out[url] = exc.code
            if exc.code >= 500 or url.endswith("/"):
                ok = False
        except Exception as exc:  # noqa: BLE001
            out[url] = str(exc)[:80]
            ok = False
    return ok, out


def differing(cc: str, ae_sizes: dict[str, int | None]) -> list[str]:
    cur = sizes(cc)
    paths = []
    for p, s in ae_sizes.items():
        if p.endswith(IGNORE_SUFFIXES):
            continue
        if cur.get(p) != s:
            paths.append(p)
    # new files first so dependencies exist before modified files load them
    return sorted(paths, key=lambda p: (p in cur, p))


def sync(cc: str, ae_sizes: dict[str, int | None], dry_run: bool) -> bool:
    paths = differing(cc, ae_sizes)
    print(f"[{cc}] {len(paths)} files differ")
    if dry_run or not paths:
        for p in paths:
            print("   would copy", p)
        return True

    bdir = BACKUP_DIR / cc / time.strftime("%Y%m%d-%H%M%S")
    draft_delete(cc)
    cur = sizes(cc)
    backups: dict[str, str | None] = {}
    for p in paths:
        if p in cur:
            content = read_file(cc, p)
            dest = bdir / p
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            backups[p] = content
        else:
            backups[p] = None
    print(f"[{cc}] backup -> {bdir}")

    written: list[str] = []
    published = False
    try:
        draft_create(cc)
        for p in paths:
            content = read_file("ae", p)
            write_file(cc, p, content)
            written.append(p)
            if read_file(cc, p) != content:
                raise RuntimeError(f"verify mismatch {p}")
        draft_publish(cc)
        published = True
        ok, report = health(cc)
        print(f"[{cc}] health {report}")
        if not ok:
            raise RuntimeError("health check failed")
    except Exception as exc:  # noqa: BLE001
        print(f"[{cc}] ERROR {exc} -> rolling back", file=sys.stderr)
        draft_delete(cc)
        if published:
            try:
                draft_create(cc)
                for p in reversed(written):
                    old = backups.get(p)
                    if old is not None:
                        write_file(cc, p, old)
                draft_publish(cc)
            except Exception as rb:  # noqa: BLE001
                print(f"   rollback failed: {rb}", file=sys.stderr)
        ok, report = health(cc)
        print(f"[{cc}] post-rollback health {report}", file=sys.stderr)
        return False

    after = sizes(cc)
    left = [p for p in paths if after.get(p) != ae_sizes.get(p)]
    print(f"[{cc}] copied {len(paths)} files; still differing: {left}")
    return not left


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("countries", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    ae_sizes = sizes("ae")
    ok_all = True
    for cc in [c.lower() for c in args.countries]:
        ok = sync(cc, ae_sizes, args.dry_run)
        ok_all = ok_all and ok
        if not ok:
            print(f"[{cc}] FAILED - stopping", file=sys.stderr)
            return 1
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
