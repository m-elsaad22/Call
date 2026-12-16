#!/usr/bin/env python3
"""Point home-page service tiles and hub guide links at the real service pages.

Usage: python3 tools/fix_home_service_links.py <cc ...> [--apply]
Only URLs are touched (never titles, numbers or article content).
Backups of the original values go to ~/rukn-backup/<cc>/home-links-<ts>.json.
"""
import json
import os
import re
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import audit_site as a  # noqa: E402

BASE = "https://www.rukn-eltatawer.com"

# (keyword in tile/card title, service slug) per country, first match wins
SERVICES = {
    "sa": [("تسرب", "water-leak-detection"), ("خزان", "insulation-of-roofs-and-cabinets"),
           ("عزل", "insulation-of-roofs-and-cabinets"), ("تكييف", "air-conditioner-maintenance-and-installation"),
           ("مسابح", "construction-and-maintenance-of-swimming-pools"), ("حدائق", "landscaping"),
           ("جبس", "gypsum-board-installation"), ("سباكة", "sewer-wiring"), ("تسليك", "sewer-wiring"),
           ("تنظيف", "cleaning-and-sterilization"), ("حشرات", "pest-control"),
           ("أثاث", "furniture-moving-and-storage"), ("كهرباء", "electrical-works"),
           ("صيانة", "general-maintenance")],
    "qa": [("تسرب", "water-leak-detection"), ("عزل", "insulation-of-roofs-and-cabinets"),
           ("تكييف", "air-conditioner-maintenance-and-installation"),
           ("مسابح", "construction-and-maintenance-of-swimming-pools"), ("حدائق", "landscaping"),
           ("جبس", "gypsum-board-installation"), ("سباكة", "sewer-wiring"), ("تسليك", "sewer-wiring"),
           ("تنظيف", "cleaning-and-sterilization"), ("حشرات", "pest-control"),
           ("طاقة", "solar-energy")],
    "kw": [("تسرب", "water-leak-detection"), ("عزل", "roof-insulation"), ("تكييف", "ac-service"),
           ("مسابح", "pools"), ("حدائق", "landscaping"), ("صيانة", "general-maintenance"),
           ("تنظيف", "cleaning-sterilization"), ("حشرات", "pest-control"),
           ("سباكة", "plumbing-drain"), ("صبغ", "painting"), ("كهرباء", "electrical-works")],
    "om": [("تسرب", "water-leak-detection"), ("عزل", "roof-insulation"), ("تكييف", "ac-install-maintenance"),
           ("مسابح", "swimming-pools"), ("حدائق", "landscaping"), ("صيانة", "general-maintenance"),
           ("تنظيف", "cleaning-sterilization"), ("حشرات", "pest-control"),
           ("سباكة", "plumbing"), ("صبغ", "painting"), ("كهرباء", "electrical-works")],
    "eg": [("تسرب", "water-leak-detection"), ("عزل", "roof-insulation"), ("تكييف", "ac-electrical"),
           ("مسابح", "gardens-pools"), ("حدائق", "gardens-pools"), ("تشطيب", "finishing-decor"),
           ("أثاث", "furniture-moving"), ("سباكة", "plumbing-drain"), ("تنظيف", "cleaning-sterilization"),
           ("حشرات", "pest-control")],
    "bh": [("تسرب", "water-leak-detection"), ("عزل", "roof-insulation"), ("تكييف", "ac-electrical"),
           ("حدائق", "gardens-pools"), ("مسابح", "gardens-pools"), ("صيانة", "general-maintenance"),
           ("سباكة", "plumbing-drain"), ("تنظيف", "cleaning-sterilization"), ("حشرات", "pest-control"),
           ("صبغ", "painting-decor")],
}
# explicit fallbacks for items without any service page (currently 404)
FALLBACK = {}


def cli(cc, cmd):
    return a.http_json(cc, "/wp-json/wpvibe/v1/cli/run", {"command": cmd})[1]


def apply_widget(cc, pid, list_key, field, ops):
    """widgets__posts is not a registered post type for WPVibe CLI, so run a
    one-shot snippet that updates the meta and then delete the snippet."""
    flag = f"rukn_links_fix_{pid}_{list_key}"
    php_ops = ", ".join(f"{i} => {json.dumps(u)}" for i, u in sorted(ops.items()))
    code = """add_action( 'init', function () {
	if ( get_option( '__FLAG__' ) ) {
		return;
	}
	$m = get_post_meta( __PID__, 'widget_post_meta', true );
	if ( ! is_array( $m ) || empty( $m['__LIST__'] ) ) {
		return;
	}
	foreach ( array( __OPS__ ) as $i => $u ) {
		if ( isset( $m['__LIST__'][ $i ] ) ) {
			$m['__LIST__'][ $i ]['__FIELD__'] = $u;
		}
	}
	update_post_meta( __PID__, 'widget_post_meta', wp_slash( $m ) );
	update_option( '__FLAG__', 1, false );
}, 1 );
"""
    code = code.replace("__FLAG__", flag).replace("__PID__", str(pid)).replace("__OPS__", php_ops).replace("__LIST__", list_key).replace("__FIELD__", field)
    st, d = a.http_json(cc, "/wp-json/code-snippets/v1/snippets",
                        {"name": f"tmp hub links {pid}", "code": code, "scope": "global", "active": True})
    sid = d.get("id")
    print(cc, "snippet", st, sid)
    a.fetch(f"{BASE}/{cc}/?nc={int(time.time())}")
    if sid:
        a.http_json(cc, f"/wp-json/code-snippets/v1/snippets/{sid}", method="DELETE")
    return sid


def target(cc, title):
    for kw, slug in SERVICES.get(cc, []):
        if kw in title:
            return f"{BASE}/{cc}/services/{slug}/"
    for kw, slug in FALLBACK.get(cc, {}).items():
        if kw in title:
            return f"{BASE}/{cc}/{slug}/"
    return None


def main():
    apply = "--apply" in sys.argv
    ccs = [x for x in sys.argv[1:] if not x.startswith("--")]
    for cc in ccs:
        backup = {}
        intro = json.loads(cli(cc, "option get HomeIntro --format=json")["stdout"])
        backup["HomeIntro"] = json.loads(json.dumps(intro))
        model = intro.get("SelectedModel")
        changed = 0
        for t in intro.get(model, {}).get("dash_services", []) or []:
            new = target(cc, t["title"])
            if new and t.get("url") != new:
                print(f"[{cc}] tile {t['title']}: {t.get('url')} -> {new}")
                t["url"] = new
                changed += 1
        widget_ops = []
        meta = json.loads(cli(cc, "option get widgets_home__meta --format=json")["stdout"])
        specs = {"rukn_hub": ("hub_columns", "guide_url", "hub_title"),
                 "category": ("manual_cards", "url", "title")}
        for v in meta.values():
            spec = specs.get(v.get("widget_id"))
            if not spec:
                continue
            list_key, field, title_key = spec
            pid = v["widget_post__id"]
            m = json.loads(cli(cc, f"post meta get {pid} widget_post_meta --format=json")["stdout"])
            backup["widget_%s" % pid] = m
            ops = {}
            for i, item in enumerate(m.get(list_key, []) or []):
                new = target(cc, item[title_key])
                if new and item.get(field) != new:
                    print(f"[{cc}] {v['widget_id']} {item[title_key]}: {item.get(field)} -> {new}")
                    ops[i] = new
            if ops:
                widget_ops.append((pid, list_key, field, ops))
        if not apply:
            continue
        if not (changed or widget_ops):
            continue
        d = os.path.expanduser(f"~/rukn-backup/{cc}")
        os.makedirs(d, exist_ok=True)
        with open(f"{d}/home-links-{int(time.time())}.json", "w") as f:
            json.dump(backup, f, ensure_ascii=False)
        if changed:
            r = cli(cc, "option update HomeIntro " + shlex.quote(json.dumps(intro, ensure_ascii=False)) + " --format=json")
            print(cc, "HomeIntro", r.get("exit_code"), r.get("stderr", ""))
        for pid, list_key, field, ops in widget_ops:
            apply_widget(cc, pid, list_key, field, ops)
        cli(cc, "litespeed-purge all")


if __name__ == "__main__":
    main()
