# Lawyer SEO publisher (tanceq.com/lawyer)

Read-only credentials are expected via Application Passwords.

## Scripts

- `wp_rest.py` — REST helper with UA `RuknConnect/1.0` and backoff retries
- `publish_seo_content.py` — creates/updates:
  - 15 `services` CPT posts (Arabic + EN legal terms)
  - supporting pages: FAQ, how-we-work, privacy-policy, legal-disclaimer
  - 15 Arabic blog posts with internal links
  - practice-areas directory section

## Run

```bash
cd tools/lawyer-seo
python3 publish_seo_content.py
```

Backups of remote options/theme edits from the adapt pass live under `~/lawyer-backup/`.
