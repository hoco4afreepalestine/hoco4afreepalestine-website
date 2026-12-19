#!/usr/bin/env python3
"""Build the static hocofreepalestine.org site.

Each file in content/ starts with a small header, then the page's HTML:

    title: Page title
    path: /events/
    description: One line for search engines and link previews
    layout: full            (optional: the page draws its own hero)
    kicker: Small label     (optional: shown above the title)
    ---
    <p>HTML body...</p>

Run `python3 build.py` and the finished pages are written into public/.
No packages to install. Commit public/ so Cloudflare serves it as-is.
"""
from __future__ import annotations

import html
import pathlib
from datetime import date

ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
PUBLIC = ROOT / "public"
SITE = "https://www.hocofreepalestine.org"
NAME = "Howard County for a Free Palestine"
EMAIL = "hoco4afreepalestine@gmail.com"
INSTAGRAM = "https://www.instagram.com/hcfreepalestine/"
X_URL = "https://x.com/hcfreepalestine"

NAV = [
    ("About", "/about/"),
    ("Actions", "/actions/"),
    ("Campaigns", "/campaigns/"),
    ("Events", "/events/"),
    ("Resolution", "/resolution/"),
]

ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 7.3a4.7 4.7 0 1 0 0 9.4 4.7 4.7 0 0 0 0-9.4zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm6-7.9a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM21.9 8c-.1-1.6-.4-3-1.6-4.2C19 2.6 17.6 2.2 16 2.1 14.4 2 9.6 2 8 2.1c-1.6.1-3 .4-4.2 1.6C2.6 5 2.2 6.4 2.1 8 2 9.6 2 14.4 2.1 16c.1 1.6.4 3 1.6 4.2 1.2 1.2 2.6 1.6 4.2 1.6 1.6.1 6.4.1 8 0 1.6-.1 3-.4 4.2-1.6 1.2-1.2 1.6-2.6 1.6-4.2.1-1.6.1-6.4.2-8zm-2.1 9.8a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.7.4s-4.4.1-5.7-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.7s-.1-4.4.4-5.7A3.2 3.2 0 0 1 6.3 4.6C7.6 4 10.6 4.2 12 4.2s4.4-.1 5.7.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.7s.1 4.4-.4 5.7z"/></svg>'
ICON_X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.8 3h3.1l-6.8 7.7L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L1.9 3h6.4l4.4 5.8L17.8 3zm-1.1 16.2h1.7L7.4 4.7H5.6l11.1 14.5z"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1 2.4V17h16V7.4l-8 6-8-6zM5.7 7 12 11.7 18.3 7H5.7z"/></svg>'


TICKER_ITEMS = ["Free Palestine", "Ceasefire now", "End the siege", "Stop arming apartheid", "Free speech for Palestine"]
TICKER = (
    '<div class="ticker" aria-hidden="true"><div class="ticker-track">'
    + "".join(f"<span>{t}</span><i>✦</i>" for t in TICKER_ITEMS * 4)
    + "</div></div>\n"
)


def parse(path: pathlib.Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    head, _, body = raw.partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["body"] = body
    return meta


def expand(body: str) -> str:
    return (body.replace("{{email}}", EMAIL).replace("{{ticker}}", TICKER)
                .replace("{{instagram}}", INSTAGRAM)
                .replace("{{x}}", X_URL))


def layout(page: dict) -> str:
    path = page["path"]
    title = page["title"]
    full_title = NAME if path == "/" else f"{title} | {NAME}"
    desc = page.get("description", "A grassroots organizing hub in Howard County, Maryland, for Palestinian freedom, justice and the right to speak out.")
    nav = "\n".join(
        f'<li><a href="{href}"{" aria-current=page" if path.startswith(href) else ""}>{label}</a></li>'
        for label, href in NAV
    )
    body = expand(page["body"])
    if page.get("layout") == "full":
        main = body
    else:
        kicker = page.get("kicker", "")
        main = (
            '<section class="page-hero"><div class="wrap">'
            + (f'<p class="kicker">{html.escape(kicker)}</p>' if kicker else "")
            + f'<h1>{html.escape(title)}</h1>'
            + (f'<p class="lead">{html.escape(page["lead"])}</p>' if page.get("lead") else "")
            + '</div></section>\n' + TICKER
            + f'<div class="wrap page-body">\n{body}\n</div>'
        )
    year = date.today().year
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/assets/img/logo.png">
<meta property="og:url" content="{SITE}{path}">
<meta name="theme-color" content="#0d0d0d">
<link rel="icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Oswald:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header{' over-hero' if page.get('layout') == 'full' else ''}">
  <div class="wrap header-inner">
    <a class="brand" href="/"><img src="/assets/img/logo.webp" alt="" width="40" height="40"><span>HoCo for a Free Palestine</span></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span class="sr">Menu</span></button>
    <nav id="site-nav" aria-label="Main"><ul>
{nav}
<li><a class="btn btn-red btn-sm" href="/join/"{" aria-current=page" if path == "/join/" else ""}>Join us ➺</a></li>
    </ul></nav>
  </div>
</header>
<main id="main">
{main}
</main>
<section class="join-band">
  <div class="wrap join-inner">
    <div>
      <p class="kicker">Stay in the fight</p>
      <h2>Get action alerts &amp; event news</h2>
      <p>One email when it matters. No spam, unsubscribe anytime.</p>
    </div>
    <form class="inline-join js-form" data-endpoint="/api/join" novalidate>
      <label class="sr" for="fj-name">First name</label>
      <input id="fj-name" name="first_name" placeholder="First name" autocomplete="given-name" required>
      <label class="sr" for="fj-email">Email</label>
      <input id="fj-email" name="email" type="email" placeholder="Email address" autocomplete="email" required>
      <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn btn-dark" type="submit">Sign up ➺</button>
      <p class="form-msg" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <p class="footer-word">HoCo for a<br>Free Palestine</p>
      <p>A grassroots organizing hub in Howard County, Maryland, connecting neighbors, groups and communities working for a free Palestine.</p>
    </div>
    <div>
      <h3>Explore</h3>
      <ul>
        <li><a href="/about/">About us</a></li>
        <li><a href="/actions/">Our actions</a></li>
        <li><a href="/campaigns/">Campaigns</a></li>
        <li><a href="/events/">Events</a></li>
        <li><a href="/resolution/">Draft resolution</a></li>
        <li><a href="/join/">Join us</a></li>
      </ul>
    </div>
    <div>
      <h3>Connect</h3>
      <ul class="social">
        <li><a href="{INSTAGRAM}" rel="noopener">{ICON_IG}<span>@hcfreepalestine</span></a></li>
        <li><a href="{X_URL}" rel="noopener">{ICON_X}<span>@hcfreepalestine</span></a></li>
        <li><a href="mailto:{EMAIL}">{ICON_MAIL}<span>Email us</span></a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-base"><p>© {year} {NAME}. From Howard County, in solidarity.</p></div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def main() -> None:
    pages = [parse(p) for p in sorted(CONTENT.glob("*.html"))]
    urls = []
    for page in pages:
        path = page["path"]
        out = PUBLIC / "404.html" if path == "/404/" else PUBLIC / path.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(layout(page), encoding="utf-8")
        if path != "/404/":
            urls.append(path)
        print("wrote", out.relative_to(ROOT))
    sitemap = "\n".join(f"  <url><loc>{SITE}{u}</loc></url>" for u in sorted(urls))
    (PUBLIC / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap}\n</urlset>\n',
        encoding="utf-8",
    )
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    main()
