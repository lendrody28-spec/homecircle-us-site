#!/usr/bin/env python3
"""US and /nz must not share crisis numbers, privacy regimes, or in-page links.

The country switcher is the only place a page may link to the other section.
It is plain <a href> links: no cookies and no localStorage.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
US_FRAME = "US emergency: 911 — outside the US? Switch country or call your local emergency number"
NZ_FRAME = "NZ emergency: 111 — outside New Zealand? Switch country or call your local emergency number"
NZ_ONLY = (
    "tel:111",
    "tel:1737",
    "sms:1737",
    "0800 787 797",
    "0800787797",
    "0800 654 655",
    "0800654655",
    "0800 543 354",
    "0800543354",
    "0508 828 865",
    "0508828865",
    "0800 611 116",
    "0800611116",
    "privacy.org.nz",
    "https://www.metservice.com/",
)
US_ONLY = (
    'href="tel:911"',
    'href="tel:988"',
    'href="sms:988"',
    "SAMHSA",
    "1-800-MY-RESET",
    "1-800-662-4357",
    "My Health My Data",
    "https://www.weather.gov/",
)
SKIP_US = {"before-you-drive.html", "health-data-request.html", "health-privacy.html", "overdose.html"}

fails = []


def bad(msg):
    fails.append(msg)


def pages(under):
    return sorted(p for p in under.rglob("*.html") if p.is_file())


def us_pages():
    found = []
    for p in pages(ROOT):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("nz/") or rel.startswith("_site/"):
            continue
        found.append(p)
    return found


def strip_switcher(html):
    html = re.sub(r'<nav class="country-switch"[\s\S]*?</nav>', "", html, count=1)
    html = re.sub(r'<link rel="alternate"[^>]*>', "", html)
    return html


def hrefs(html):
    return re.findall(r'href="([^"]*)"', html)


def resolve(page, href):
    path = href.split("#", 1)[0].split("?", 1)[0]
    if not path or path.startswith(("mailto:", "tel:", "sms:", "http://", "https://")):
        return None
    return os.path.normpath(os.path.join(os.path.dirname(page), path))


def switcher(html):
    m = re.search(r'<nav class="country-switch"[\s\S]*?</nav>', html)
    return m.group(0) if m else ""


for path in us_pages():
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    if US_FRAME not in raw:
        bad(f"{rel}: missing US emergency line")
    if 'lang="en-US"' not in raw:
        bad(f"{rel}: lang is not en-US")
    title = re.search(r"<title>(.*?)</title>", raw)
    if not title or "United States" not in title.group(1):
        bad(f"{rel}: title is not marked United States")
    if 'hreflang="en-US"' not in raw:
        bad(f"{rel}: missing hreflang en-US")
    nav = switcher(raw)
    if not nav or "United States" not in nav or "New Zealand" not in nav or "homecircle.au" not in nav:
        bad(f"{rel}: country switcher is missing a plain link")
    if "localStorage" in nav or "document.cookie" in nav:
        bad(f"{rel}: country switcher stores a choice")
    for token in NZ_ONLY:
        if token in raw:
            bad(f"{rel}: NZ-only token {token}")
    outside = strip_switcher(raw)
    for href in hrefs(outside):
        target = resolve(rel, href)
        if target and (target == "nz" or target.startswith("nz/")):
            bad(f"{rel}: links into /nz outside the country switcher ({href})")

nz_root = ROOT / "nz"
for path in pages(nz_root):
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    if NZ_FRAME not in raw:
        bad(f"{rel}: missing NZ emergency line")
    if 'lang="en-NZ"' not in raw:
        bad(f"{rel}: lang is not en-NZ")
    title = re.search(r"<title>(.*?)</title>", raw)
    if not title or "New Zealand" not in title.group(1):
        bad(f"{rel}: title is not marked New Zealand")
    if 'hreflang="en-NZ"' not in raw or 'hreflang="en-US"' not in raw:
        bad(f"{rel}: missing hreflang en-NZ and en-US")
    nav = switcher(raw)
    if not nav or ">United States<" not in nav or 'aria-current="page"' not in nav:
        bad(f"{rel}: country switcher is missing")
    if "localStorage" in nav or "document.cookie" in nav:
        bad(f"{rel}: country switcher stores a choice")
    for token in US_ONLY:
        if token in raw:
            bad(f"{rel}: US-only token {token}")
    if re.search(r"kai", raw, re.I):
        bad(f"{rel}: mentions Kai")
    # Don't describe Lifeline Aotearoa as 24/7 or 24 hours.
    for m in re.finditer(r"Lifeline", raw):
        window = raw[max(0, m.start() - 60): m.end() + 60]
        if re.search(r"24/7|24 hours|24-hour", window):
            bad(f"{rel}: Lifeline Aotearoa is described as 24 hours")
            break
    outside = strip_switcher(raw)
    for href in hrefs(outside):
        target = resolve(rel, href)
        if not target or not target.endswith(".html"):
            continue
        if not target.startswith("nz/"):
            bad(f"{rel}: leaves /nz outside the country switcher ({href} -> {target})")

# Matching pages, plus the safe fallback where /nz has no twin.
expect = {
    "help.html": ("nz/help.html", "../help.html"),
    "library/halt.html": ("../nz/library/halt.html", "../../library/halt.html"),
    "overdose.html": ("nz/help.html", None),
    "health-privacy.html": ("nz/privacy.html", None),
    "index.html": ("nz/index.html", "../index.html"),
    "families.html": ("nz/families.html", "../families.html"),
    "hard-moments.html": ("nz/hard-moments.html", "../hard-moments.html"),
}
for us_rel, (nz_href, back) in expect.items():
    raw = (ROOT / us_rel).read_text()
    nav = switcher(raw)
    if f'href="{nz_href}"' not in nav:
        bad(f"{us_rel}: switcher should link to {nz_href}")
    if back:
        nz_rel = "nz/" + us_rel
        nz_nav = switcher((ROOT / nz_rel).read_text())
        if f'href="{back}"' not in nz_nav:
            bad(f"{nz_rel}: switcher should link back to {back}")

for rel in SKIP_US:
    raw = (ROOT / rel).read_text()
    if 'hreflang="en-NZ"' in raw:
        bad(f"{rel}: en-NZ hreflang on a page with no NZ twin")

js = (ROOT / "assets" / "site.js").read_text()
if 'HKEY = "hc.health.v1"' not in js:
    bad("site.js: hideHolds key changed")
if "hc.country" in js or "hc.nz" in js:
    bad("site.js: country choice is being stored")
for number in ("911", "988", "111", "1737"):
    if number in js:
        bad(f"site.js: shared script contains {number}")
if js.count('e.key === "Escape"') != 2:
    bad("site.js: Escape bindings changed (menu close and breath stop only)")
if "window.open" in js or "document.cookie" in js:
    bad("site.js: opens a window or sets a cookie")
if "location.replace" not in js or "data-quick-exit" not in js:
    bad("site.js: Quick Exit does not use location.replace")
qe_js = (ROOT / "assets" / "quick-exit.js").read_text()
if "keydown" in qe_js or "Escape" in qe_js or "window.open" in qe_js:
    bad("quick-exit.js: binds a key or opens a window")
css = (ROOT / "assets" / "site.css").read_text()
if ".help-pill:focus-visible{outline:3px solid #1A120E" not in css:
    bad("site.css: Help pill focus ring is missing")

NOTE = "Quick Exit leaves the page fast but does not clear browser history."
TRUST = "Nothing you type is saved by HomeCircle — what you type stays on your screen and clears when you close this tab"
for path in us_pages():
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    body = raw.split("<body>", 1)[-1]
    if 'href="https://www.weather.gov/"' not in raw or "data-quick-exit" not in raw or NOTE not in raw:
        bad(f"{rel}: US Quick Exit link or note missing")
    if "https://www.metservice.com/" in raw:
        bad(f"{rel}: NZ weather exit on a US page")
    i911 = body.find('href="tel:911"')
    i988 = body.find('href="tel:988"')
    iq = body.find("data-quick-exit")
    if not (0 <= i911 < i988 < iq):
        bad(f"{rel}: tel:911 and tel:988 are not before Quick Exit")
    if "completely untraceable" in raw.lower():
        bad(f"{rel}: claims the site is completely untraceable")
for path in pages(nz_root):
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    body = raw.split("<body>", 1)[-1]
    if 'href="https://www.metservice.com/"' not in raw or "data-quick-exit" not in raw or NOTE not in raw:
        bad(f"{rel}: NZ Quick Exit link or note missing")
    if "weather.gov" in raw:
        bad(f"{rel}: US weather exit on an NZ page")
    i111 = body.find('href="tel:111"')
    i1737 = body.find('href="tel:1737"')
    iq = body.find("data-quick-exit")
    if not (0 <= i111 < i1737 < iq):
        bad(f"{rel}: tel:111 and tel:1737 are not before Quick Exit")
    label = re.search(r'id="site-quick-exit"[^>]*aria-label="([^"]*)"', raw)
    if not label or "Quick Exit" not in label.group(1):
        bad(f"{rel}: Quick Exit accessible name drops the visible text")

sm = (ROOT / "sitemap.xml").read_text()
for loc in (
    "https://homecirclerecovery.com/families.html",
    "https://homecirclerecovery.com/hard-moments.html",
    "https://homecirclerecovery.com/nz/families.html",
    "https://homecirclerecovery.com/nz/hard-moments.html",
):
    if f"<loc>{loc}</loc>" not in sm:
        bad(f"sitemap missing {loc}")
for rel in ("start-here.html", "nz/start-here.html", "families.html", "nz/families.html", "hard-moments.html", "nz/hard-moments.html"):
    if TRUST not in (ROOT / rel).read_text():
        bad(f"{rel}: missing the trust line")

if fails:
    print("\n".join("FAIL " + f for f in fails))
    sys.exit(1)
print(f"ok: {len(us_pages())} US pages and {len(pages(nz_root))} NZ pages stay in their own crisis system")
