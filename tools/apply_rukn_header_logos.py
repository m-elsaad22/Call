#!/usr/bin/env python3
"""Upload AR/EN header logos to all Rukn countries, patch theme for language logos, fix OM header plugin."""
from __future__ import annotations

import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import sync_ae_theme_diffs as S  # noqa: E402

LOGO_AR = ROOT / "tools" / "rukn_logos" / "rukn-logo-ar-hdr.webp"
LOGO_EN = ROOT / "tools" / "rukn_logos" / "rukn-logo-en-hdr.webp"
OM_FORM = ROOT / "tools" / "patches" / "om-frontend-fix-header-fix.php"
HEADER_LOCAL = Path("/tmp/theme/ae/components/packs/#header/part.php")
FOOTER_LOCAL = Path("/tmp/theme/ae/components/packs/#footer/part.php")
COUNTRIES = ["ae", "sa", "qa", "kw", "bh", "om", "eg"]
CTX = ssl.create_default_context()
UA = "RuknConnect/1.0"
BACKUP = Path.home() / "rukn-backup" / "logos"


def auth(cc: str) -> str:
    u, p = S.creds(cc)
    return base64.b64encode(f"{u}:{p}".encode()).decode()


def http_bin(method: str, url: str, cc: str, data: bytes, content_type: str, timeout: int = 180):
    headers = {
        "Authorization": f"Basic {auth(cc)}",
        "User-Agent": UA,
        "Content-Type": content_type,
        "Content-Disposition": f'attachment; filename="{Path(url).name or "upload.webp"}"',
        "Accept": "application/json",
    }
    # Content-Disposition for media uses filename from path - set properly below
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


def upload_media(cc: str, path: Path, title: str) -> dict:
    data = path.read_bytes()
    url = f"{S.base(cc)}/wp-json/wp/v2/media"
    headers = {
        "Authorization": f"Basic {auth(cc)}",
        "User-Agent": UA,
        "Content-Type": "image/webp",
        "Content-Disposition": f'attachment; filename="{path.name}"',
        "Accept": "application/json",
    }
    # also set title via query after create
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    for i in range(5):
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=180) as resp:
                r = json.loads(resp.read().decode())
            # update title/alt
            mid = r["id"]
            st, r2 = S.http(
                "POST",
                f"{S.base(cc)}/wp-json/wp/v2/media/{mid}",
                cc,
                {"title": title, "alt_text": title, "caption": title},
            )
            return r2 if st in (200, 201) else r
        except Exception as e:
            time.sleep(2 * (i + 1))
            err = e
    raise RuntimeError(f"upload {cc} {path.name}: {err}")


def logo_option(url: str, mid: int, alt: str) -> dict:
    return {
        "logo__mode": "Image",
        "Image": {
            "image_logo_id": str(mid),
            "image_logo": url,
            "header__alt": alt,
            "image_logo_width": "300",
            "image_logo_height": "100",
        },
    }


def cli(cc: str, command: str, timeout: int = 120):
    st, d = S.http("POST", f"{S.base(cc)}/wp-json/wpvibe/v1/cli/run", cc, {"command": command}, timeout=timeout)
    return st, d


def update_option(cc: str, key: str, value) -> None:
    payload = json.dumps(value, ensure_ascii=False)
    st, d = cli(cc, f"option update {key} '{payload}' --format=json")
    if st != 200 or (isinstance(d, dict) and d.get("exit_code", 0) not in (0, None)):
        raise RuntimeError(f"option update {cc} {key}: {st} {d}")
    st2, d2 = cli(cc, f"option get {key} --format=json")
    out = d2.get("stdout", "") if isinstance(d2, dict) else str(d2)
    if "logo__mode" not in out:
        raise RuntimeError(f"option verify failed {cc} {key}: {out[:300]}")


def sync_theme_files(cc: str, files: dict[str, str]) -> None:
    S.draft_create(cc)
    for rel, content in files.items():
        S.write_file(cc, rel, content)
        got = S.read_file(cc, rel)
        if got != content:
            raise RuntimeError(f"verify failed {cc} {rel}")
    st, data = S.http("POST", f"{S.base(cc)}/wp-json/wpvibe/v1/draft-theme/publish", cc, {})
    if st != 200:
        raise RuntimeError(f"publish {cc}: {st} {data}")


def deploy_om_plugin_patch() -> None:
    content = OM_FORM.read_text()
    # one-shot snippet writer
    php = (
        "$flag = 'rukn_oman_frontend_form_header_fix';\n"
        "if (get_option($flag)) { return; }\n"
        "$file = WP_PLUGIN_DIR . '/rukn-oman-seo/frontend-form.php';\n"
        "$bak = $file . '.bak-header-' . gmdate('YmdHis');\n"
        "if (is_file($file)) { @copy($file, $bak); }\n"
        "$raw = base64_decode('" + base64.b64encode(content.encode()).decode() + "');\n"
        "if ($raw === false || $raw === '') { return; }\n"
        "file_put_contents($file, $raw);\n"
        "update_option($flag, gmdate('c'));\n"
        "if (function_exists('do_action')) { do_action('litespeed_purge_all'); }\n"
    )
    # create snippet
    st, sn = S.http(
        "POST",
        f"{S.base('om')}/wp-json/code-snippets/v1/snippets",
        "om",
        {
            "name": "TEMP patch OM frontend-form header",
            "code": php,
            "scope": "global",
            "active": True,
        },
    )
    if st not in (200, 201):
        raise RuntimeError(f"create snippet: {st} {sn}")
    sid = sn["id"]
    # trigger by loading home
    urllib.request.urlopen(
        urllib.request.Request(S.base("om") + "/", headers={"User-Agent": UA}),
        context=CTX,
        timeout=60,
    ).read(200)
    time.sleep(2)
    # deactivate + delete
    S.http("POST", f"{S.base('om')}/wp-json/code-snippets/v1/snippets/{sid}", "om", {"active": False})
    try:
        S.http("DELETE", f"{S.base('om')}/wp-json/code-snippets/v1/snippets/{sid}?force=true", "om")
    except Exception:
        pass
    print("OM plugin patched via snippet", sid)


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    header = HEADER_LOCAL.read_text()
    footer = FOOTER_LOCAL.read_text()
    assert "logo__data_en" in header
    assert "logo__data_en" in footer or "footer__logo_en" in footer

    results = {}
    for cc in COUNTRIES:
        print("==", cc)
        # backup current logos
        st, cur = cli(cc, "option get logo__data --format=json")
        (BACKUP / f"{cc}-logo__data.json").write_text(
            cur.get("stdout", str(cur)) if isinstance(cur, dict) else str(cur)
        )
        ar = upload_media(cc, LOGO_AR, "ركن التطور")
        en = upload_media(cc, LOGO_EN, "Rukn Eltatawer")
        ar_url = ar.get("source_url") or ar.get("guid", {}).get("rendered")
        en_url = en.get("source_url") or en.get("guid", {}).get("rendered")
        ar_id, en_id = ar["id"], en["id"]
        print("  uploaded", ar_id, en_id)

        ar_opt = logo_option(ar_url, ar_id, "ركن التطور")
        en_opt = logo_option(en_url, en_id, "Rukn Eltatawer")
        update_option(cc, "logo__data", ar_opt)
        update_option(cc, "logo__data_en", en_opt)
        update_option(cc, "footer__logo", ar_opt)
        update_option(cc, "footer__logo_en", en_opt)

        sync_theme_files(
            cc,
            {
                "components/packs/#header/part.php": header,
                "components/packs/#footer/part.php": footer,
            },
        )
        cli(cc, "litespeed-purge all")
        results[cc] = {"ar": ar_url, "en": en_url, "ar_id": ar_id, "en_id": en_id}

    print("Deploy OM plugin header fix…")
    deploy_om_plugin_patch()
    cli("om", "litespeed-purge all")

    (BACKUP / "apply-results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
