# Connecticut roofing website

Static site, 41 pages, no dependencies. Upload everything inside `public/` (including `.htaccess`) to the web root.

- `content/home.md`, `content/services/*.md`: page text
- `content/data/town_copy.json`: town text. `town_stats.json`: figures from the 2026 Connecticut Parcel and CAMA Data on data.ct.gov
- `content/legal/*.md`: privacy policy, terms, disclaimer, accessibility. `{Name}` becomes the brand name once it is set
- `config.json`: business details. Empty fields are left off the site
- `static/`: styles, fonts, photos (Unsplash licence)

On Vercel, import the repository and leave the root directory as the repository root. `vercel.json` is written by `build.py` and serves `site/public` as is. Run the build and commit `public/` before pushing, since Vercel does not run Python here.

Rebuild with `python3 build.py`. Do not edit `public/` by hand.

## Focus

Each page has one main search topic, so pages do not compete with each other:

- Home: roofing contractors in Connecticut
- `roof-repair`, `roof-replacement`: the two services, state level
- `roof-leak-repair`, `emergency-roof-repair`, `roof-replacement-cost`: supporting pages
- `roof-cost-calculator`: text in `content/calculator.md`, prices in `content/data/calculator.json`, arithmetic in `static/calc.js`
- 9 city pages under `roof-replacement/`: roof replacement only. Copy is in `content/data/town_replacement.json`
- 29 town pages under `locations/`: roof repair only. Unique copy per town is in `content/data/town_focus.md` and `town_copy.json`

Older pages (roof installation, metal, slate, flashing and others) were removed. They are in git history before this change if they are needed again.

## Voice

The site is a free service that connects homeowners with independent roofers. Copy must not say that we do roofing work. The footer disclaimer and the homepage question "Who does the roofing work?" say who does; everywhere else avoid "phone line", "local roofer" and "we take calls", which make the site sound like a directory. Write like a business owner talking to a customer: the problem, how it gets fixed, the price, a call. "We can help" and "call us" are fine. Never describe the website itself ("this page covers", "see the guide", "records show").

## Phone number

The site is built around phone calls. `phone` in `config.json` feeds every call button, the header, the footer and the mobile call bar. The build refuses `live: true` if a 555-01xx demo number is ever put back.

## Going live

1. Fill in `brand_name`, `phone`, `email`, `address`, `license` and `base_url` in `config.json`.
2. Set `live` to `true`. This removes noindex from the pages, `.htaccess` and `vercel.json`, and adds canonical tags and a sitemap.
3. Check that the privacy policy matches what the live site does (analytics, who receives requests), and update `legal_updated`.
4. Rebuild and upload.

While `live` is `false` every page is noindex. `robots.txt` still allows crawling on purpose, because a blocked crawler cannot see noindex.

## Search intent

Service and town pages answer commercial searches: services, prices, how it works and a call come first. Do not add long how-to or history sections to them. Longer guide sections were removed and are in git history.

## Share image and image sizes
`static/img/share.jpg` (1200 x 630) is the preview shown when a link is shared. It has the site name and phone number on it, so make a new one if either changes. Every photo needs an 800, 1200 and 1600 pixel wide `.webp` file.

## Schema
Every page has one business entity with the same `@id`. It is an `Organization`, not `LocalBusiness` or `RoofingContractor`, because there is no public street address and independent contractors do the roofing. Services use `broker` for the same reason. Change this in `ld_org()` and `ld_svc()` once a street address and an active contractor registration are confirmed.
