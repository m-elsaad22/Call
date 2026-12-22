#!/usr/bin/env python3
"""Publish exclusive Ajman pages, service pages, and articles in AR + EN."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ajman_exclusive_articles import ARTICLES
from ajman_exclusive_data import PAGES
from ajman_exclusive_services import SERVICES
from publish_i18n_cities import (
    BASE,
    DISCLAIMER_AR,
    DISCLAIMER_EN,
    cli,
    find_by_slug,
    request,
    upsert_pair,
)

PLACEHOLDER = re.compile(r"\{\{([a-z0-9-]+)\}\}")


def wrap(lang: str, html: str) -> str:
    body = (html or "").strip()
    disc = DISCLAIMER_AR if lang == "ar" else DISCLAIMER_EN
    return f"<!-- wp:html -->\n{body}\n{disc}\n<!-- /wp:html -->"


def predicted_link(slug: str, lang: str, collection: str) -> str:
    if collection == "posts":
        if lang == "ar":
            return f"{BASE}/{slug}/"
        return f"{BASE}/en/{slug}-2/"
    if lang == "ar":
        return f"{BASE}/{slug}/"
    return f"{BASE}/en/{slug}-2/"


def fill(html: str, lang: str, collection_by_slug: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        slug = m.group(1)
        coll = collection_by_slug.get(slug, "pages")
        return predicted_link(slug, lang, coll)

    return PLACEHOLDER.sub(repl, html)


def live_link(collection: str, slug: str, lang: str) -> str | None:
    item = find_by_slug(collection, slug, lang) or find_by_slug(collection, f"{slug}-2", lang)
    if item:
        return item.get("link")
    return None


def rewrite_with_live_links(items: list[dict], report: list) -> None:
    collection_by_slug = {it["slug"]: it["collection"] for it in items}
    live: dict[tuple[str, str], str] = {}
    for it in items:
        for lang in ("ar", "en"):
            link = live_link(it["collection"], it["slug"], lang)
            if link:
                live[(it["slug"], lang)] = link

    def repl_for(lang: str):
        def repl(m: re.Match[str]) -> str:
            slug = m.group(1)
            return live.get((slug, lang)) or predicted_link(
                slug, lang, collection_by_slug.get(slug, "pages")
            )

        return repl

    for it in items:
        for lang, html_key, title_key, excerpt_key in (
            ("ar", "ar_html", "ar_title", "ar_excerpt"),
            ("en", "en_html", "en_title", "en_excerpt"),
        ):
            found = find_by_slug(it["collection"], it["slug"], lang) or find_by_slug(
                it["collection"], f"{it['slug']}-2", lang
            )
            if not found:
                continue
            content = wrap(lang, PLACEHOLDER.sub(repl_for(lang), it[html_key]))
            code, obj = request(
                "POST",
                f"/wp-json/wp/v2/{it['collection']}/{found['id']}?lang={lang}",
                {"content": content},
            )
            print("relink", it["collection"], lang, found["id"], code)
            report.append(
                {
                    "type": "relink",
                    "collection": it["collection"],
                    "lang": lang,
                    "id": found["id"],
                    "http": code,
                    "url": (obj or {}).get("link") if isinstance(obj, dict) else None,
                }
            )


def add_menu_items(menu_id: int, entries: list[tuple[int, str]]) -> None:
    existing = json.loads(cli(f"menu item list {menu_id} --format=json").get("stdout") or "[]")
    have = {str(i.get("object_id")) for i in existing}
    for pid, title in entries:
        if str(pid) in have:
            continue
        cli(f"menu item add-post {menu_id} {pid} --title='{title}' --porcelain", write=True)


def main() -> int:
    items = PAGES + SERVICES + ARTICLES
    collection_by_slug = {it["slug"]: it["collection"] for it in items}
    report: list[dict] = []

    print("=== PUBLISH", len(items), "exclusive items ===")
    for it in items:
        ar_html = fill(it["ar_html"], "ar", collection_by_slug)
        en_html = fill(it["en_html"], "en", collection_by_slug)
        upsert_pair(
            it["collection"],
            it["slug"],
            it["ar_title"],
            wrap("ar", ar_html),
            it["ar_excerpt"],
            it["slug"],
            it["en_title"],
            wrap("en", en_html),
            it["en_excerpt"],
            report,
        )

    print("=== RELINK LIVE URLS ===")
    rewrite_with_live_links(items, report)

    print("=== MENUS ===")
    ajman_ar = find_by_slug("pages", "lawyer-ajman", "ar")
    ajman_en = find_by_slug("pages", "lawyer-ajman", "en") or find_by_slug(
        "pages", "lawyer-ajman-2", "en"
    )
    book_ar = find_by_slug("pages", "book-consultation", "ar")
    book_en = find_by_slug("pages", "book-consultation", "en") or find_by_slug(
        "pages", "book-consultation-2", "en"
    )
    ar_menu = []
    en_menu = []
    if ajman_ar:
        ar_menu.append((ajman_ar["id"], "عجمان"))
    if book_ar:
        ar_menu.append((book_ar["id"], "حجز استشارة"))
    if ajman_en:
        en_menu.append((ajman_en["id"], "Ajman"))
    if book_en:
        en_menu.append((book_en["id"], "Book consultation"))
    add_menu_items(6, ar_menu)
    add_menu_items(88, en_menu)

    cli("rewrite flush", write=True)

    out = {"report": report, "count": len(items)}
    Path("/opt/cursor/artifacts/lawyer-ajman-exclusive-report.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    failed = [r for r in report if r.get("http") not in (None, 200, 201)]
    print("DONE", len(report), "failed", len(failed))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
