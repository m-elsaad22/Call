#!/usr/bin/env python3
"""Replace Rukn logos on every country install.

Header uses the blue Arabic and English marks. Footer uses the gold marks.
"""
from __future__ import annotations

import base64
import json
import ssl
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import sync_ae_theme_diffs as S  # noqa: E402
from apply_rukn_header_logos import cli, logo_option, sync_theme_files, upload_media  # noqa: E402

LOGOS = ROOT / "tools" / "rukn_logos"
HEADER = Path("/tmp/header-v2.php")
FOOTER = Path("/tmp/footer-v2.php")
OM_FIX = Path("/tmp/om-frontend-fix-v2.php")
OM_SEO = Path("/tmp/om-rukn-oman-seo-v2.php")
COUNTRIES = ["ae", "sa", "qa", "kw", "bh", "om", "eg"]
CTX = ssl.create_default_context()
UA = "RuknConnect/1.0"
BACKUP = Path.home() / "rukn-backup" / "logos-v2"


def update_json_option(cc: str, key: str, value) -> None:
    payload = json.dumps(value, ensure_ascii=False)
    st, d = cli(cc, f"option update {key} '{payload}' --format=json")
    if st != 200 or (isinstance(d, dict) and d.get("exit_code", 0) not in (0, None)):
        raise RuntimeError(f"option update {cc} {key}: {st} {d}")


def update_string_option(cc: str, key: str, value: str) -> None:
    st, d = cli(cc, f"option update {key} {value}")
    if st != 200 or (isinstance(d, dict) and d.get("exit_code", 0) not in (0, None)):
        raise RuntimeError(f"option update {cc} {key}: {st} {d}")
    st2, d2 = cli(cc, f"option get {key}")
    out = (d2.get("stdout") or "").strip() if isinstance(d2, dict) else ""
    if value not in out:
        raise RuntimeError(f"option verify failed {cc} {key}: {out[:300]}")


def media_url(item: dict) -> str:
    url = item.get("source_url") or (item.get("guid") or {}).get("rendered")
    if not url:
        raise RuntimeError(f"media missing url: {item}")
    return url


def deploy_om_plugins() -> None:
    files = {
        "frontend-fix.php": OM_FIX.read_text(),
        "rukn-oman-seo.php": OM_SEO.read_text(),
    }
    parts = []
    for name, content in files.items():
        b64 = base64.b64encode(content.encode()).decode()
        parts.append(
            "$file = WP_PLUGIN_DIR . '/rukn-oman-seo/" + name + "';\n"
            "$raw = base64_decode('" + b64 + "');\n"
            "if ($raw !== false && $raw !== '') { file_put_contents($file, $raw); }\n"
            "if (function_exists('opcache_invalidate')) { opcache_invalidate($file, true); }\n"
        )
    php = (
        "$flag = 'rukn_oman_logos_v2_20261220';\n"
        "if (get_option($flag)) { return; }\n"
        + "".join(parts)
        + "if (function_exists('opcache_reset')) { opcache_reset(); }\n"
        "update_option($flag, gmdate('c'));\n"
        "if (function_exists('do_action')) { do_action('litespeed_purge_all'); }\n"
    )
    st, sn = S.http(
        "POST",
        f"{S.base('om')}/wp-json/code-snippets/v1/snippets",
        "om",
        {"name": "TEMP rukn logos v2", "code": php, "scope": "global", "active": True},
    )
    if st not in (200, 201):
        raise RuntimeError(f"create snippet: {st} {sn}")
    sid = sn["id"]
    urllib.request.urlopen(
        urllib.request.Request(S.base("om") + "/?logosv2=1", headers={"User-Agent": UA}),
        context=CTX,
        timeout=60,
    ).read(200)
    time.sleep(2)
    S.http("POST", f"{S.base('om')}/wp-json/code-snippets/v1/snippets/{sid}", "om", {"active": False})
    try:
        S.http("DELETE", f"{S.base('om')}/wp-json/code-snippets/v1/snippets/{sid}?force=true", "om")
    except Exception:
        pass
    st, d = S.http(
        "POST",
        f"{S.base('om')}/wp-json/wpvibe/v1/file/read",
        "om",
        {"scope": "wp-content", "path": "plugins/rukn-oman-seo/frontend-fix.php"},
    )
    content = d.get("content", "") if isinstance(d, dict) else ""
    if "width:75%" not in content or "footer__logo_en" not in content:
        raise RuntimeError("OM frontend-fix.php was not updated")
    st, d = S.http(
        "POST",
        f"{S.base('om')}/wp-json/wpvibe/v1/file/read",
        "om",
        {"scope": "wp-content", "path": "plugins/rukn-oman-seo/rukn-oman-seo.php"},
    )
    content = d.get("content", "") if isinstance(d, dict) else ""
    if "restore_footer_brand" not in content:
        raise RuntimeError("OM rukn-oman-seo.php was not updated")
    print("OM plugins updated", sid)


def apply_country(cc: str, header: str, footer: str) -> dict:
    BACKUP.mkdir(parents=True, exist_ok=True)
    for key in ("logo__data", "logo__data_en", "footer__logo", "footer__logo_en", "rukn_footer_credit_img"):
        st, cur = cli(cc, f"option get {key} --format=json")
        (BACKUP / f"{cc}-{key}.json").write_text(cur.get("stdout", str(cur)) if isinstance(cur, dict) else str(cur))

    uploads = {
        "header_ar": upload_media(cc, LOGOS / "rukn-header-ar-blue.webp", "ركن التطور"),
        "header_en": upload_media(cc, LOGOS / "rukn-header-en-blue.webp", "Rukn Eltatawer"),
        "footer_ar": upload_media(cc, LOGOS / "rukn-footer-ar-gold.webp", "ركن التطور"),
        "footer_en": upload_media(cc, LOGOS / "rukn-footer-en-gold.webp", "Rukn Eltatawer"),
        "credit": upload_media(cc, LOGOS / "footer-credit-program-design.webp", "Programming & Design M ELSA3D"),
    }
    urls = {k: media_url(v) for k, v in uploads.items()}
    update_json_option(cc, "logo__data", logo_option(urls["header_ar"], uploads["header_ar"]["id"], "ركن التطور"))
    update_json_option(cc, "logo__data_en", logo_option(urls["header_en"], uploads["header_en"]["id"], "Rukn Eltatawer"))
    update_json_option(cc, "footer__logo", logo_option(urls["footer_ar"], uploads["footer_ar"]["id"], "ركن التطور"))
    update_json_option(cc, "footer__logo_en", logo_option(urls["footer_en"], uploads["footer_en"]["id"], "Rukn Eltatawer"))
    update_string_option(cc, "rukn_footer_credit_img", urls["credit"])
    sync_theme_files(
        cc,
        {
            "components/packs/#header/part.php": header,
            "components/packs/#footer/part.php": footer,
        },
    )
    cli(cc, "litespeed-purge all")
    return urls


def main() -> None:
    header = HEADER.read_text()
    footer = FOOTER.read_text()
    assert "min(100%,340px)" in header
    assert "max-height:68px" in header
    assert "width:75%" in footer
    only = sys.argv[1:] or COUNTRIES
    results = {}
    for cc in only:
        print("==", cc, flush=True)
        results[cc] = apply_country(cc, header, footer)
        print("  ok", results[cc]["credit"], flush=True)
    if "om" in only:
        print("Deploy OM plugin footer logos…", flush=True)
        deploy_om_plugins()
        cli("om", "litespeed-purge all")
    BACKUP.mkdir(parents=True, exist_ok=True)
    (BACKUP / "apply-results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
