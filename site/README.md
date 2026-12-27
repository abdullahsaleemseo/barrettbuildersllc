# Connecticut roofing website

Static site, 56 pages, no dependencies. Upload everything inside `public/` (including `.htaccess`) to the web root.

- `content/home.md`, `content/services/*.md`: page text
- `content/data/town_copy.json`: town text. `town_stats.json`: figures from the 2026 Connecticut Parcel and CAMA Data on data.ct.gov
- `content/legal/*.md`: privacy policy, terms, disclaimer, accessibility. `{Name}` becomes the brand name once it is set
- `config.json`: business details. Empty fields are left off the site
- `static/`: styles, fonts, photos (Unsplash licence)

On Vercel, import the repository and leave the root directory as the repository root. `vercel.json` is written by `build.py` and serves `site/public` as is. Run the build and commit `public/` before pushing, since Vercel does not run Python here.

Rebuild with `python3 build.py`. Do not edit `public/` by hand.

## Voice

The site is a free service that connects homeowners with independent roofers. Copy must not say that we do roofing work.

## Phone number

The site is built around phone calls. `phone` in `config.json` feeds every call button, the header, the footer and the mobile call bar. The current number is a demo from the reserved 555-01xx range and does not ring. The build refuses `live: true` until it is replaced.

## Going live

1. Fill in `brand_name`, `phone`, `email`, `address`, `license`, `base_url` and `form_endpoint` in `config.json`.
2. Set `live` to `true`. This removes noindex from the pages, `.htaccess` and `vercel.json`, and adds canonical tags and a sitemap.
3. Check that the privacy policy matches what the live site does (form handler, analytics, who receives requests), and update `legal_updated`.
4. Rebuild and upload.

While `live` is `false` every page is noindex. `robots.txt` still allows crawling on purpose, because a blocked crawler cannot see noindex.
