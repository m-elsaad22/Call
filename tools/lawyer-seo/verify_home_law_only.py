#!/usr/bin/env python3
"""Fail if home still contains home-services markers."""
import re, sys, urllib.request

UA = "RuknConnect/1.0"
URL = "https://tanceq.com/lawyer/"
BAD = ["سباكة", "تكييف", "عزل", "تسريب", "احجز خدمتك", "خصم 30%", "971586634710", "plumbing"]

req = urllib.request.Request(URL, headers={"User-Agent": UA})
html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "replace")
hits = {k: html.count(k) for k in BAD if html.count(k)}
print("bytes", len(html), "rtl", 'dir="rtl"' in html, "law-hero", "law-hero" in html)
if hits:
    print("FAIL", hits)
    sys.exit(1)
print("OK law-only home")
