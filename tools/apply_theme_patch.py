#!/usr/bin/env python3
"""Apply a text replacement to one kayan-theme file on country installs (draft theme workflow).

Backs up the file, writes through a draft theme, verifies, publishes, health-checks and rolls back on failure.

Usage: python3 tools/apply_theme_patch.py <patch.json> <cc ...>
patch.json: {"path": "components/...php", "old": "...", "new": "..."}
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_ae_theme_diffs as s  # noqa: E402


def apply(cc: str, path: str, old: str, new: str) -> bool:
    cur = s.read_file(cc, path)
    if new in cur:
        print(f"[{cc}] already patched")
        return True
    if cur.count(old) != 1:
        print(f"[{cc}] ERROR expected exactly one match, found {cur.count(old)}")
        return False
    patched = cur.replace(old, new)
    bdir = s.BACKUP_DIR / cc / (time.strftime("%Y%m%d-%H%M%S") + "-patch")
    dest = bdir / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(cur, encoding="utf-8")
    s.draft_delete(cc)
    published = False
    try:
        s.draft_create(cc)
        s.write_file(cc, path, patched)
        if s.read_file(cc, path) != patched:
            raise RuntimeError("verify mismatch")
        s.draft_publish(cc)
        published = True
        ok, report = s.health(cc)
        print(f"[{cc}] health {report}")
        if not ok:
            raise RuntimeError("health check failed")
    except Exception as exc:  # noqa: BLE001
        print(f"[{cc}] ERROR {exc} -> rolling back", file=sys.stderr)
        s.draft_delete(cc)
        if published:
            s.draft_create(cc)
            s.write_file(cc, path, cur)
            s.draft_publish(cc)
        return False
    print(f"[{cc}] patched {path} (backup {dest})")
    return True


def main() -> int:
    patch = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok = True
    for cc in sys.argv[2:]:
        ok = apply(cc.lower(), patch["path"], patch["old"], patch["new"]) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
