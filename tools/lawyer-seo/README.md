# Lawyer SEO publisher (tanceq.com/lawyer)

Credentials via Application Passwords. Always send UA `RuknConnect/1.0`. Backup remote options/theme before writes (`~/lawyer-backup/`).

## Scripts

- `wp_rest.py` — REST helper with backoff retries
- `publish_seo_content.py` — initial Arabic SEO services/pages/posts
- `publish_i18n_cities.py` — Polylang AR/EN separation, city pages, homepage fill, menus
- `publish_ajman_exclusive.py` — exclusive Ajman pages, neighbourhood pages, service pages, and articles (AR + EN)
- `ajman_exclusive_data.py`, `ajman_exclusive_services.py`, `ajman_exclusive_articles.py` — unique copy for each Ajman item
- `verify_home_law_only.py` — smoke checks for law-only home

## Run

```bash
cd tools/lawyer-seo
python3 publish_i18n_cities.py
python3 publish_ajman_exclusive.py
```

## Notes

- Polylang must translate `page`, `post`, and `services` (`polylang` option `post_types`).
- Kayan’s built-in `^en/` rewrites conflict with Polylang; theme `kayan-i18n/setup.php` skips those rules when Polylang is active.
- Polylang free keeps EN page slugs as `{slug}-2` when AR already owns `{slug}`; EN URLs look like `/lawyer/en/lawyer-dubai-2/`. `/lawyer/en/` still resolves to the EN front page.
