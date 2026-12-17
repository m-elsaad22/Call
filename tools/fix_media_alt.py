#!/usr/bin/env python3
"""Fill empty alt text on image attachments (media metadata only).

Usage: python3 tools/fix_media_alt.py <cc ...> [--apply]
Without --apply it only prints what would change.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_site as a  # noqa: E402

CAMERA = re.compile(r"^(img|image|photo|dsc|whatsapp|screenshot|pxl|wa|\d+)[\W_\d]*$", re.I)


def clean(title: str) -> str:
    t = re.sub(r"<[^>]+>", "", title or "")
    t = re.sub(r"\.(webp|jpe?g|png|gif)$", "", t, flags=re.I)
    t = re.sub(r"-\d+x\d+$", "", t)
    t = re.sub(r"-e\d{10,}$", "", t)
    t = re.sub(r"\(\d+\)", "", t)
    t = re.sub(r"[-_]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def alt_for(item: dict, sitename: str) -> str:
    t = clean(item["title"]["rendered"])
    digits = re.sub(r"\D", "", t)
    if not t or CAMERA.match(t) or len(digits) > len(t) / 2 or re.search(r"[٠-٩]{4,}", t):
        t = ""
    if re.search(r"logo|لوجو|شعار", item["source_url"], re.I) or re.search(r"logo|لوجو|شعار", t, re.I):
        return f"شعار {sitename}"
    if t.isascii() and re.fullmatch(r"[A-Za-z0-9 ]+", t) and len(t.split()) <= 4 and not t[:1].isupper():
        t = ""
    return t or sitename


def main() -> int:
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    apply = "--apply" in sys.argv
    for cc in args:
        _, settings = a.http_json(cc, "/wp-json/wp/v2/settings")
        sitename = settings["title"]
        items, _, err = a.rest_list(cc, "media", "id,title,alt_text,source_url,mime_type", max_pages=30)
        todo = [i for i in items if str(i.get("mime_type", "")).startswith("image/") and not (i.get("alt_text") or "").strip()]
        print(f"== {cc}: {len(todo)} images without alt (of {len(items)})")
        for i in todo:
            alt = alt_for(i, sitename)
            print(f"   {i['id']}: {alt!r}  <- {i['source_url'].rsplit('/',1)[-1][:50]}")
            if apply:
                st, d = a.http_json(cc, f"/wp-json/wp/v2/media/{i['id']}", {"alt_text": alt})
                if st != 200:
                    print("     FAILED", st, str(d)[:120])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
