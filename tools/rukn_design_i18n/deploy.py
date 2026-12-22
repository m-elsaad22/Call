#!/usr/bin/env python3
"""Deploy the design, language, and homepage fixes to every Rukn country install."""
from __future__ import annotations

import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sync_ae_theme_diffs as s  # noqa: E402
from apply_rukn_header_logos import cli  # noqa: E402

WORK = Path(__file__).resolve().parent
COUNTRIES = ["ae", "sa", "qa", "kw", "bh", "om", "eg"]
THEME_FILES = {
    "components/packs/kayan-i18n/content-map-extra.php": WORK / "content-map-extra.php",
    "components/packs/kayan-i18n/content-map-extra-1.php": WORK / "content-map-extra-1.php",
    "components/packs/kayan-i18n/content-map-extra-2.php": WORK / "content-map-extra-2.php",
    "components/packs/kayan-i18n/content-map-extra-3.php": WORK / "content-map-extra-3.php",
    "components/packs/kayan-i18n/content-map-extra-4.php": WORK / "content-map-extra-4.php",
    "components/packs/kayan-i18n/content-map-extra-5.php": WORK / "content-map-extra-5.php",
    "components/packs/kayan-i18n/content-map-extra-6.php": WORK / "content-map-extra-6.php",
    "components/packs/kayan-i18n/helpers.php": WORK / "helpers.php",
    "components/packs/kayan-i18n/menu-nav.php": WORK / "menu-nav.php",
    "components/packs/kayan-i18n/setup.php": WORK / "setup.php",
    "components/packs/kayan-i18n/boot-portable.php": WORK / "boot-portable.php",
    "components/packs/kayan-i18n/assets/kayan-locale.css": WORK / "kayan-locale.css",
    "components/packs/kayan-i18n/assets/kayan-home-sliders.css": WORK / "kayan-home-sliders.css",
    "components/packs/kayan-i18n/assets/kayan-home-sliders.js": WORK / "kayan-home-sliders.js",
    "components/packs/#header/part.php": WORK / "header-part.php",
    "components/packs/#footer/part.php": WORK / "footer-part.php",
}


def run_snippet(cc: str, name: str, code: str) -> None:
    st, data = s.http(
        "POST",
        f"{s.base(cc)}/wp-json/code-snippets/v1/snippets",
        cc,
        {"name": name, "code": code, "scope": "global", "active": True},
    )
    if st == 404:
        return
    if st not in (200, 201) or not isinstance(data, dict) or not data.get("id"):
        raise RuntimeError(f"{cc} snippet create failed: {st} {data}")
    sid = data["id"]
    try:
        urllib.request.urlopen(
            urllib.request.Request(s.base(cc) + "/?ruknfix=" + str(int(time.time())), headers={"User-Agent": s.UA}),
            context=s.CTX,
            timeout=60,
        ).read(200)
        time.sleep(1)
    finally:
        s.http("POST", f"{s.base(cc)}/wp-json/code-snippets/v1/snippets/{sid}", cc, {"active": False})
        s.http("DELETE", f"{s.base(cc)}/wp-json/code-snippets/v1/snippets/{sid}?force=true", cc)


def deploy_theme(cc: str) -> None:
    files = {rel: path.read_text(encoding="utf-8") for rel, path in THEME_FILES.items()}
    bdir = s.BACKUP_DIR / cc / (time.strftime("%Y%m%d-%H%M%S") + "-i18n")
    s.draft_delete(cc)
    backups: dict[str, str | None] = {}
    for rel in files:
        try:
            current = s.read_file(cc, rel)
        except Exception:
            current = None
        backups[rel] = current
        if current is not None:
            dest = bdir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(current, encoding="utf-8")
    published = False
    try:
        s.draft_create(cc)
        for rel, content in files.items():
            s.write_file(cc, rel, content)
            if s.read_file(cc, rel) != content:
                raise RuntimeError(f"verify mismatch {rel}")
        s.draft_publish(cc)
        published = True
        ok, report = s.health(cc)
        print(f"[{cc}] health {report}")
        if not ok:
            raise RuntimeError("health check failed")
    except Exception:
        s.draft_delete(cc)
        if published:
            s.draft_create(cc)
            for rel, old in backups.items():
                if old is not None:
                    s.write_file(cc, rel, old)
            s.draft_publish(cc)
        raise
    print(f"[{cc}] theme deployed, backup {bdir}")


def reset_runtime(cc: str) -> None:
    run_snippet(
        cc,
        "TEMP rukn opcache reset",
        "if (function_exists('opcache_reset')) { opcache_reset(); }\n"
        "if (function_exists('do_action')) { do_action('litespeed_purge_all'); }\n",
    )
    st, data = cli(cc, "litespeed-purge all")
    print(f"[{cc}] purge {st} {str(data)[:120]}")


def deploy_om_plugins() -> None:
    files = {
        "rukn-oman-seo.php": (WORK / "rukn-oman-seo.php").read_text(encoding="utf-8"),
        "frontend-fix.php": (WORK / "frontend-fix.php").read_text(encoding="utf-8"),
    }
    for name, content in files.items():
        path = f"plugins/rukn-oman-seo/{name}"
        st, data = s.http(
            "POST",
            f"{s.base('om')}/wp-json/wpvibe/v1/file/write",
            "om",
            {"scope": "wp-content", "path": path, "content": content},
        )
        if st != 200:
            raise RuntimeError(f"om plugin write {name}: {st} {data}")
        st, data = s.http(
            "POST",
            f"{s.base('om')}/wp-json/wpvibe/v1/file/read",
            "om",
            {"scope": "wp-content", "path": path},
        )
        if st != 200 or data.get("content") != content:
            raise RuntimeError(f"om plugin verify {name}: {st}")
        print(f"[om] wrote {name}")


def main() -> int:
    countries = sys.argv[1:] or COUNTRIES
    for cc in countries:
        deploy_theme(cc)
        reset_runtime(cc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
