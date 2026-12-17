#!/usr/bin/env python3
"""Collect a read-only audit snapshot of one Rukn WordPress install.

Usage: python3 tools/audit_site.py sa [--out live/audit/sa.json]
Nothing is written to the sites.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_ae_theme_diffs as s  # noqa: E402  (reuse creds/base/http)

CTX = ssl.create_default_context()
UA = "RuknAudit/1.0"

CPTS = ["services", "reviews", "faqs", "pricing", "portfolio", "before_after"]
TAXES = ["categories", "cities", "service_categories", "tags"]

RM_OPTIONS = [
    "rank-math-options-general",
    "rank-math-options-titles",
    "rank-math-options-sitemap",
    "rank_math_modules",
]
WP_OPTIONS = [
    "blogname", "blogdescription", "home", "siteurl", "blog_public", "permalink_structure",
    "WPLANG", "timezone_string", "show_on_front", "page_on_front", "page_for_posts",
    "category_base", "tag_base", "default_comment_status", "users_can_register",
    "active_plugins", "stylesheet", "template", "site_icon", "custom_logo",
]

PLACEHOLDER_RE = re.compile(
    r"lorem ipsum|اكتب هنا|TODO|\{\{[^}]*\}\}|\[(?:city|service|country|phone)\]|%(?:city|service|phone)%|"
    r"undefined|\bNaN\b|Array\(|Notice:|Warning:|Fatal error|Parse error|\[[a-z_]{3,30}(?: [^\]]{0,80})?\](?![\(])",
    re.I,
)
SHORTCODE_RE = re.compile(r"\[(?!\d)[a-z_][a-z0-9_-]{2,30}(?:\s[^\]]{0,100})?\]", re.I)
IMG_RE = re.compile(r"<img\b[^>]*?\bsrc=[\"']([^\"']+)[\"']", re.I)
HREF_RE = re.compile(r"<a\b[^>]*?\bhref=[\"']([^\"'#][^\"']*)[\"']", re.I)

# markers that should not appear on other countries' sites
COUNTRY_MARKERS = {
    "ae": ["دبي", "أبوظبي", "ابوظبي", "الشارقة", "عجمان", "العين", "رأس الخيمة", "الفجيرة", "أم القيوين", "dubai", "abu dhabi", "sharjah", "ajman", "al ain", "+971", "الإمارات"],
    "sa": ["الرياض", "جدة", "الدمام", "الخبر", "مكة", "المدينة المنورة", "riyadh", "jeddah", "dammam", "+966", "السعودية"],
    "qa": ["الدوحة", "الريان", "الوكرة", "doha", "al rayyan", "+974", "قطر"],
    "kw": ["الكويت", "حولي", "الفروانية", "الجهراء", "kuwait", "hawalli", "farwaniya", "+965"],
    "bh": ["المنامة", "المحرق", "الرفاع", "manama", "muharraq", "+973", "البحرين"],
    "om": ["مسقط", "صلالة", "صحار", "muscat", "salalah", "sohar", "+968", "عُمان", "عمان"],
    "eg": ["القاهرة", "الجيزة", "الإسكندرية", "cairo", "giza", "alexandria", "+20", "مصر"],
}
GENERIC_OK = {"عمان"}  # also the Jordan capital; ignore bare form


def http_json(cc: str, path: str, payload=None, method=None):
    url = s.base(cc) + path
    st, data = s.http(method or ("POST" if payload is not None else "GET"), url, cc, payload)
    return st, data


def rest_list(cc: str, ep: str, fields: str, per_page: int = 100, extra: str = "", max_pages: int = 60):
    out, total, pages = [], None, 1
    page = 1
    user, password = s.creds(cc)
    import base64

    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    while page <= pages and page <= max_pages:
        url = f"{s.base(cc)}/wp-json/wp/v2/{ep}?per_page={per_page}&page={page}&_fields={fields}{extra}"
        req = urllib.request.Request(url, headers={"Authorization": f"Basic {token}", "User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=120) as r:
                out += json.loads(r.read().decode())
                total = int(r.headers.get("X-WP-Total", len(out)))
                pages = int(r.headers.get("X-WP-TotalPages", 1))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                break
            return out, total, f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            return out, total, str(e)[:100]
        page += 1
    return out, total, None


def count_ep(cc: str, ep: str, extra: str = ""):
    user, password = s.creds(cc)
    import base64

    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    url = f"{s.base(cc)}/wp-json/wp/v2/{ep}?per_page=1&_fields=id{extra}"
    req = urllib.request.Request(url, headers={"Authorization": f"Basic {token}", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=60) as r:
            return int(r.headers.get("X-WP-Total", 0))
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return str(e)[:60]


def fetch(url: str, method: str = "GET", timeout: int = 45):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"}, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
            return r.status, (r.read() if method == "GET" else b""), r.geturl(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, (e.read() if method == "GET" else b""), url, dict(e.headers or {})
    except Exception as e:  # noqa: BLE001
        return None, str(e).encode(), url, {}


def head_info(html: str) -> dict:
    def m(rx, flags=re.I | re.S):
        r = re.search(rx, html, flags)
        return r.group(1).strip() if r else None

    jsonld_types = []
    for blk in re.findall(r"<script[^>]+application/ld\+json[^>]*>(.*?)</script>", html, re.I | re.S):
        try:
            data = json.loads(blk)
        except Exception:
            jsonld_types.append("INVALID_JSON")
            continue
        stack = [data]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if t:
                    jsonld_types += t if isinstance(t, list) else [t]
                stack += list(x.values())
            elif isinstance(x, list):
                stack += x
    return {
        "title": m(r"<title[^>]*>(.*?)</title>"),
        "description": m(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']'),
        "canonical": m(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\'](.*?)["\']'),
        "robots": m(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'](.*?)["\']'),
        "og_title": m(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\'](.*?)["\']'),
        "og_image": m(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\'](.*?)["\']'),
        "og_locale": m(r'<meta[^>]+property=["\']og:locale["\'][^>]+content=["\'](.*?)["\']'),
        "hreflang": sorted(set(re.findall(r'<link[^>]+hreflang=["\']([^"\']+)["\']', html, re.I))),
        "h1_count": len(re.findall(r"<h1\b", html, re.I)),
        "html_lang": m(r"<html[^>]+lang=[\"']([^\"']+)[\"']"),
        "html_dir": m(r"<html[^>]+dir=[\"']([^\"']+)[\"']"),
        "jsonld_types": sorted(set(jsonld_types)),
        "has_fatal": bool(re.search(r"Fatal error|Parse error|critical error on this website|Uncaught \w+", html)),
        "has_php_notice": bool(re.search(r"<b>(?:Notice|Warning|Deprecated)</b>:", html)),
    }


def home_signature(html: str) -> dict:
    body = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S | re.I)
    sections = re.findall(r"<section\b([^>]*)>", body, re.I)
    ids = []
    for attrs in sections:
        i = re.search(r'id=["\']([^"\']+)', attrs)
        c = re.search(r'class=["\']([^"\']+)', attrs)
        ids.append((i.group(1) if i else "") or (c.group(1).split()[0] if c else ""))
    h2 = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<h2\b[^>]*>(.*?)</h2>", body, re.S | re.I)]
    h3 = len(re.findall(r"<h3\b", body, re.I))
    return {
        "bytes": len(html),
        "section_count": len(sections),
        "section_ids": ids,
        "h2": [x for x in h2 if x][:40],
        "h3_count": h3,
        "img_count": len(IMG_RE.findall(body)),
        "link_count": len(HREF_RE.findall(body)),
        "tel_links": sorted(set(re.findall(r"tel:([+\d]+)", body)))[:10],
        "wa_links": sorted(set(re.findall(r"wa\.me/(\d+)", body)))[:10],
        "forms": len(re.findall(r"<form\b", body, re.I)),
        "has_menu": bool(re.search(r"<nav\b", body, re.I)),
        "has_footer": bool(re.search(r"<footer\b", body, re.I)),
    }


def words(html: str) -> int:
    txt = re.sub(r"<(script|style)\b.*?</\1>", " ", html or "", flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return len(re.findall(r"[\w\u0600-\u06FF]+", txt))


def audit(cc: str, workers: int = 6) -> dict:
    base = s.base(cc)
    out: dict = {"cc": cc, "base": base}

    st, settings = http_json(cc, "/wp-json/wp/v2/settings")
    keep = ("title", "description", "url", "email", "timezone", "date_format", "language", "show_on_front", "page_on_front", "page_for_posts", "page_for_privacy_policy", "default_comment_status", "site_icon", "site_logo", "posts_per_page")
    out["settings"] = {k: settings.get(k) for k in keep} if isinstance(settings, dict) else {"error": st}

    def opt(name: str):
        st, d = http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": f"option get {name}"})
        if st != 200 or not isinstance(d, dict) or d.get("exit_code") not in (0, None):
            return None
        raw = d.get("stdout", "")
        try:
            return json.loads(raw)
        except Exception:
            return raw.strip()

    out["rank_math"] = {n: opt(n) for n in RM_OPTIONS}
    out["wp_options"] = {n: opt(n) for n in WP_OPTIONS}
    st, d = http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": "option list --search=kayan* --fields=option_name,autoload --format=json"})
    try:
        out["kayan_option_names"] = sorted(x["option_name"] for x in json.loads(d["stdout"]))
    except Exception:
        out["kayan_option_names"] = None

    kopts = {}
    for n in out["kayan_option_names"] or []:
        if len(kopts) >= 60:
            break
        if re.search(r"key|token|secret|pass|salt|auth", n, re.I):
            kopts[n] = "<redacted>"
            continue
        v = opt(n)
        kopts[n] = v if (isinstance(v, str) and len(v) < 300) or isinstance(v, (int, float)) else ("<%s %d>" % (type(v).__name__, len(json.dumps(v, ensure_ascii=False)) if v is not None else 0))
    out["kayan_options"] = kopts

    st, d = http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": "menu list --format=json"})
    out["menus"] = json.loads(d["stdout"]) if st == 200 and d.get("stdout") else None
    st, d = http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": "menu location list --format=json"})
    out["menu_locations"] = json.loads(d["stdout"]) if st == 200 and d.get("stdout") else None
    st, d = http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": "plugin list --status=active --fields=name,version --format=json"})
    out["plugins"] = json.loads(d["stdout"]) if st == 200 and d.get("stdout") else None

    # counts
    counts = {"media": count_ep(cc, "media"), "pages": count_ep(cc, "pages"), "posts": count_ep(cc, "posts")}
    for st_ in ("draft", "pending", "private", "future"):
        counts[f"posts_{st_}"] = count_ep(cc, "posts", f"&status={st_}")
        counts[f"pages_{st_}"] = count_ep(cc, "pages", f"&status={st_}")
    for ep in CPTS + TAXES:
        counts[ep] = count_ep(cc, ep)
    out["counts"] = counts

    # pages
    pages, _, err = rest_list(cc, "pages", "id,slug,status,link,title,content,modified,parent,template", extra="&status=publish,draft,private,pending")
    out["pages"] = [
        {"id": p["id"], "slug": p["slug"], "status": p["status"], "title": re.sub(r"<[^>]+>", "", p["title"]["rendered"]), "words": words(p["content"]["rendered"]), "link": p["link"], "template": p.get("template"), "parent": p.get("parent")}
        for p in pages
    ]

    # posts (published)
    posts, total, err = rest_list(cc, "posts", "id,slug,link,title,content,featured_media,categories,modified,date")
    out["posts_fetch_error"] = err
    own_markers = set(COUNTRY_MARKERS.get(cc, []))
    foreign = {k: v for k, v in COUNTRY_MARKERS.items() if k != cc}
    post_rows, hashes, titles = [], Counter(), Counter()
    img_hosts = Counter()
    for p in posts:
        html = p["content"]["rendered"]
        title = re.sub(r"<[^>]+>", "", p["title"]["rendered"]).strip()
        w = words(html)
        imgs = IMG_RE.findall(html)
        for u in imgs:
            host = urllib.parse.urlparse(u).netloc
            path = urllib.parse.urlparse(u).path
            kind = "ae-root-uploads" if (host.endswith("rukn-eltatawer.com") and path.startswith("/wp-content/uploads")) else (
                f"own-{cc}-uploads" if f"/{cc}/wp-content/uploads" in path else ("external" if host and not host.endswith("rukn-eltatawer.com") else "other"))
            img_hosts[kind] += 1
        low = (title + " " + re.sub(r"<[^>]+>", " ", html)).lower()
        foreign_hits = {}
        for fc, marks in foreign.items():
            if cc != "ae" and fc != "ae":
                pass
            hit = [m for m in marks if m.lower() in low and m not in GENERIC_OK]
            if hit:
                foreign_hits[fc] = hit[:3]
        h = hashlib.md5(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip().encode()).hexdigest()
        hashes[h] += 1
        titles[title] += 1
        post_rows.append({
            "id": p["id"], "slug": p["slug"], "title": title, "words": w, "imgs": len(imgs),
            "featured": p.get("featured_media") or 0, "cats": p.get("categories"), "hash": h,
            "placeholder": sorted(set(x.group(0)[:40] for x in PLACEHOLDER_RE.finditer(html)))[:5],
            "shortcodes": sorted(set(x.group(0)[:40] for x in SHORTCODE_RE.finditer(html)))[:5],
            "foreign": foreign_hits, "link": p["link"],
        })
    out["posts"] = post_rows
    out["posts_total_reported"] = total
    out["image_sources_in_posts"] = dict(img_hosts)
    out["dup_content_groups"] = sum(1 for _, c in hashes.items() if c > 1)
    out["dup_content_posts"] = sum(c for _, c in hashes.items() if c > 1)
    out["dup_titles"] = sum(1 for _, c in titles.items() if c > 1)

    # custom types lists
    cpt_rows = {}
    for ep in CPTS:
        items, tot, err = rest_list(cc, ep, "id,slug,title,content,featured_media,link", max_pages=10)
        cpt_rows[ep] = [{"id": i["id"], "slug": i["slug"], "title": re.sub(r"<[^>]+>", "", i["title"]["rendered"]), "words": words(i["content"]["rendered"]), "featured": i.get("featured_media") or 0, "link": i["link"]} for i in items]
    out["cpt"] = cpt_rows
    tax_rows = {}
    for ep in ("cities", "service_categories", "categories"):
        items, tot, err = rest_list(cc, ep, "id,slug,name,count,link,description", max_pages=5)
        tax_rows[ep] = [{"id": i["id"], "slug": i["slug"], "name": i["name"], "count": i["count"], "link": i["link"], "desc_words": words(i.get("description", ""))} for i in items]
    out["tax"] = tax_rows

    # media summary
    media, tot, err = rest_list(cc, "media", "id,mime_type,alt_text,source_url,media_details", max_pages=30)
    mt = Counter(m.get("mime_type") for m in media)
    out["media"] = {
        "total_reported": tot, "fetched": len(media), "by_mime": dict(mt),
        "missing_alt": sum(1 for m in media if not (m.get("alt_text") or "").strip() and str(m.get("mime_type", "")).startswith("image/")),
        "source_hosts": dict(Counter(urllib.parse.urlparse(m.get("source_url", "")).path.split("/wp-content")[0] or "/" for m in media)),
        "sample_urls": [m.get("source_url") for m in media[:3]],
    }

    # front-end checks
    home_st, home_body, home_final, home_hdr = fetch(base + "/")
    home_html = home_body.decode("utf-8", "replace")
    out["home"] = {"status": home_st, "final": home_final, **home_signature(home_html), "head": head_info(home_html)}

    for name, path in [("robots_txt", "/robots.txt"), ("sitemap_index", "/sitemap_index.xml"), ("wp_sitemap", "/wp-sitemap.xml"), ("llms", "/llms.txt"), ("feed", "/feed/")]:
        st_, body, final, hdr = fetch(base + path)
        info = {"status": st_, "final": final, "bytes": len(body)}
        if name == "robots_txt":
            t = body.decode("utf-8", "replace")
            info["disallow_all"] = bool(re.search(r"^\s*Disallow:\s*/\s*$", t, re.M))
            info["sitemap_lines"] = re.findall(r"(?im)^sitemap:\s*(\S+)", t)
            info["text_head"] = t[:400]
        if name == "sitemap_index" and st_ == 200:
            subs = re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "replace"))
            info["children"] = subs
            tot_urls, per = 0, {}
            for sm in subs:
                st2, b2, _, _ = fetch(sm)
                n = len(re.findall(r"<loc>", b2.decode("utf-8", "replace"))) if st2 == 200 else -1
                per[sm.rsplit("/", 1)[-1]] = n
                tot_urls += max(n, 0)
            info["urls_total"] = tot_urls
            info["per_sitemap"] = per
        out[name] = info

    # sample page fetches: key pages + sample of content
    key_slugs = ["contact-us", "contact", "about", "about-us", "services", "cities", "faq", "booking", "offers", "reviews", "blog", "portfolio", "privacy", "privacy-policy", "terms", "pricing"]
    page_slugs = {p["slug"] for p in out["pages"]}
    sample_urls = [p["link"] for p in out["pages"] if p["status"] == "publish"][:25]
    posts_sorted = sorted(post_rows, key=lambda r: r["id"])
    step = max(1, len(posts_sorted) // 25)
    sample_urls += [r["link"] for r in posts_sorted[::step][:25]]
    for ep in CPTS:
        sample_urls += [r["link"] for r in cpt_rows[ep][:3]]
    for ep in ("cities", "service_categories", "categories"):
        sample_urls += [r["link"] for r in tax_rows[ep][:3]]
    sample_urls = list(dict.fromkeys(sample_urls))

    checks = []
    broken_imgs, bad_links = [], []

    def check(url):
        st_, body, final, hdr = fetch(url)
        html = body.decode("utf-8", "replace") if isinstance(body, (bytes, bytearray)) else ""
        row = {"url": url, "status": st_, "redirected_to": final if final != url else None, "bytes": len(html)}
        if st_ == 200:
            row["head"] = head_info(html)
            imgs = [u for u in IMG_RE.findall(html) if not u.startswith("data:")]
            row["imgs"] = len(imgs)
            row["img_sample"] = list(dict.fromkeys(imgs))[:6]
        return row

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        checks = list(ex.map(check, sample_urls))
    out["sample_pages"] = checks

    # image availability (distinct images from home + samples)
    imgs = list(dict.fromkeys([urllib.parse.urljoin(base + "/", u) for u in IMG_RE.findall(home_html) if not u.startswith("data:")] + [urllib.parse.urljoin(base + "/", u) for c in checks for u in c.get("img_sample", [])]))[:120]

    def head_img(u):
        st_, _, final, hdr = fetch(u, method="HEAD", timeout=30)
        if st_ in (403, 405):
            st_, _, final, hdr = fetch(u, method="GET", timeout=30)
        return u, st_

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(head_img, imgs))
    out["image_checks"] = {"checked": len(res), "broken": [{"url": u, "status": st_} for u, st_ in res if st_ != 200]}

    # key pages presence
    out["key_pages"] = {slug: (slug in page_slugs) for slug in key_slugs}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--out")
    a = ap.parse_args()
    data = audit(a.cc.lower())
    out = Path(a.out or f"live/audit/{a.cc.lower()}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{a.cc}: wrote {out} ({out.stat().st_size//1024} KB) posts={len(data['posts'])} pages={len(data['pages'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
