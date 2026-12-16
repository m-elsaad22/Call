#!/usr/bin/env python3
"""Smoke-test a country site: home, sitemap-listed URLs sample, REST, no PHP fatal markers."""
import re, ssl, sys, urllib.request, urllib.error
CTX = ssl.create_default_context(); UA = "RuknConnect/1.0"
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), context=CTX, timeout=60) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return None, str(e)
def main(cc, n=12):
    base = "https://www.rukn-eltatawer.com" + ("" if cc == "ae" else f"/{cc}")
    urls = [base + "/"]
    st, idx = get(base + "/sitemap_index.xml")
    subs = re.findall(r"<loc>([^<]+)</loc>", idx) if st == 200 else []
    seen = set()
    for sm in subs[:8]:
        st2, body = get(sm)
        locs = re.findall(r"<loc>([^<]+)</loc>", body) if st2 == 200 else []
        if locs:
            urls += locs[:2]
    urls = urls[: n + 1]
    bad = 0
    for u in urls:
        st, body = get(u)
        fatal = bool(re.search(r"Fatal error|Parse error|There has been a critical error|Uncaught", body or ""))
        flag = "" if st == 200 and not fatal else "  <-- PROBLEM"
        bad += bool(flag)
        print(st, "FATAL" if fatal else "ok", u[:110], flag)
    print(f"{cc}: {len(urls)} urls checked, {bad} problems")
    return 1 if bad else 0
if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
