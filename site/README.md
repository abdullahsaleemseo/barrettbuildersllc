# Connecticut roofing website

Static site, 52 pages, no dependencies. Upload everything inside `public/` (including `.htaccess`) to the web root.

- `content/home.md`, `content/services/*.md`: page text
- `content/data/town_copy.json`: town text. `town_stats.json`: figures from the 2026 Connecticut Parcel and CAMA Data on data.ct.gov
- `config.json`: business details. Empty fields are left off the site
- `static/`: styles, fonts, photos (Unsplash licence)

Rebuild with `python3 build.py`. Do not edit `public/` by hand.

## Going live

1. Fill in `brand_name`, `phone`, `email`, `address`, `license`, `base_url` and `form_endpoint` in `config.json`.
2. Set `live` to `true`. This removes noindex from the pages and `.htaccess`, and adds canonical tags and a sitemap.
3. Rebuild and upload.

While `live` is `false` every page is noindex. `robots.txt` still allows crawling on purpose, because a blocked crawler cannot see noindex.
