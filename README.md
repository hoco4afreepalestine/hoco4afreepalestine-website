# hocofreepalestine.org on Cloudflare

The Howard County for a Free Palestine website, rebuilt as a static site
served by a Cloudflare Worker (free plan). It replaces the Google Sites page
and the Action Network forms. Sign-ups now go to Kit (kit.com).

## How it is organised

- `content/` holds each page as a small HTML file with a header (title, path,
  description, optional kicker and lead). Edit the text there.
- `python3 build.py` turns `content/` into finished pages in `public/`.
  No packages needed. Commit `public/` too, so Cloudflare serves it as-is.
- `public/assets/` has the stylesheet, script and logo.
- Photos are in `public/assets/img/`: `hero.jpg` (home banner, shown in black
  and white), `photo-rally.jpg` and `photo-community.jpg` (home page panels),
  `photo-march.jpg` (Join page) and `g-*.jpg` (home page gallery, black and
  white until hovered). Replace a file with the same name to swap a photo;
  keep them under about 2000px wide.
- The red slogan ticker's phrases are `TICKER_ITEMS` in `build.py`.
- `public/_redirects` keeps the old Google Sites links working
  (`/home`, `/draft-resolution`, the January 2024 rally page).
- `src/worker.js` serves the site and two form endpoints:
  - `/api/join` (Join page and footer sign-up): adds the person to Kit with the
    tag `join`, plus `interest_events`, `interest_advocacy`, `interest_outreach`,
    `interest_media` or `interest_education` for each box ticked.
  - `/api/endorse` (Draft resolution page): tag `resolution_supporter`, plus
    `resolution_org_endorser` when an organization is entered.
  - It also sends `hocofreepalestine.org` to `www.hocofreepalestine.org`.
- Events: the Events page embeds the existing Google Calendar
  (hoco4afreepalestine@gmail.com). Add events there and they show up.

## First-time setup in Cloudflare (once)

1. Cloudflare dashboard > Workers & Pages > Create > Import a repository.
2. Pick `hoco4afreepalestine/hoco4afreepalestine-website`, branch `main`.
3. Root directory `/`. Build command: leave empty. Deploy command: `npx wrangler deploy`.
4. After the first deploy: Worker > Settings > Variables and Secrets, add a
   **Secret** `KIT_API_KEY` (Kit > Settings > Developer > a v4 API key), then redeploy.
   In Kit, add custom fields `last_name`, `zip`, `phone` and `organization`
   (Subscribers > a subscriber > Add a field) so those details are saved.
5. Optional bot check: create a Turnstile widget and add `TURNSTILE_SECRET`.
6. The site is then live at `hoco4afreepalestine-website.<account>.workers.dev`.

## Moving the domain (when ready)

1. Add `hocofreepalestine.org` to Cloudflare (Websites > Add a domain) and
   switch the nameservers at your registrar to the two Cloudflare gives you.
   Copy any email records (MX, TXT) across first.
2. Worker > Settings > Domains & Routes > Add custom domain:
   `www.hocofreepalestine.org` and `hocofreepalestine.org`.
3. In Google Sites, remove the custom URL so Google stops claiming the domain.

## Local preview

    python3 build.py
    npx wrangler dev        # http://localhost:8787 (forms need KIT_API_KEY in .dev.vars)
