#!/usr/bin/env python3
"""Assembles the publishable US site into _site/ and checks it. Run from the repo root after tools/build.py:
  python3 tools/package_site.py [outdir]
Fails (exit 1) if anything that must never be published is in the output, or if a page breaks a launch rule.
Used by .github/workflows/pages.yml; run it locally too before Finn signs off a commit."""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
SITE = "https://homecirclerecovery.com"

# Never published (Sage's hosting prep, 10 Nov 2026). assets/readaloud.js (AU/US shared read-aloud) was removed
# from this repo on 28 Nov 2026 (no Kai, data minimisation); the exclusion stays as a guard if it ever comes back.
EXCLUDE_TOP = {".git", ".github", "deploy", "tools", "shots", "README.md", "SOURCES.md", ".gitignore", "_site", "__pycache__"}
EXCLUDE_FILES = {"assets/readaloud.js"}
def excluded(rel):
    parts = rel.split("/")
    return parts[0] in EXCLUDE_TOP or rel in EXCLUDE_FILES or rel.endswith(".bundle") or "__pycache__" in parts

fails = []
def fail(m): fails.append(m)

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir(parents=True)
for f in sorted(ROOT.rglob("*")):
    if f.is_dir() or OUT in f.parents: continue
    rel = f.relative_to(ROOT).as_posix()
    if excluded(rel): continue
    (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, OUT / rel)

# 1. Nothing excluded may be in the output (guards against a later edit to the copy rules).
published = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file())
for rel in published:
    if excluded(rel) or rel.split("/")[0] in {"tools", "shots"} or rel in {"README.md", "SOURCES.md"} or rel.endswith(".bundle"):
        fail(f"would publish excluded file: {rel}")

# 2. CNAME
cname = OUT / "CNAME"
if not cname.exists() or cname.read_text().strip() != "homecirclerecovery.com":
    fail("CNAME missing or not homecirclerecovery.com")

# 3. No Kai, no Australian numbers anywhere published.
AU = re.compile(r"(?<![\d.,-])000(?![\d,])|13 ?11 ?14|\b131114\b|Lifeline Australia|triple zero", re.I)
TEXT = {".html", ".js", ".css", ".xml", ".txt", ""}
for rel in published:
    p = OUT / rel
    if p.suffix.lower() not in TEXT: 
        if "kai" in rel.lower(): fail(f"Kai file published: {rel}")
        continue
    t = p.read_text(errors="ignore")
    if "kai" in rel.lower() or re.search(r"kai", t, re.I): fail(f"Kai reference in {rel}")
    for banned in ("US fellowships", "collects (nothing)"):
        if banned in t: fail(f"banned wording {banned!r} in {rel}")
    if re.search(r"read-aloud|read aloud|press Play", t, re.I) and rel.endswith(".html"): fail(f"read-aloud mention in {rel}")
    for m in AU.finditer(t):
        fail(f"Australian number in {rel}: ...{t[max(0, m.start()-30):m.end()+30]!r}...")

# 4. Every page: crisis bar above the header, canonical on this domain, country switcher.
# US pages keep Washington health-privacy links and US crisis numbers.
# NZ pages keep NZ numbers only and must not carry the Washington policy.
US_CRISIS = ['href="tel:911"', 'href="tel:988"', 'href="sms:988"', 'href="tel:18006624357"', 'href="tel:+18006973738"']
NZ_CRISIS = ['href="tel:111"', 'href="tel:1737"', 'href="sms:1737"', 'href="tel:0800787797"', 'href="tel:0800654655"', 'href="tel:0800543354"']
US_FRAME = "US emergency: 911 — outside the US? Switch country or call your local emergency number"
NZ_FRAME = "NZ emergency: 111 — outside New Zealand? Switch country or call your local emergency number"
pages = [r for r in published if r.endswith(".html")]
for rel in pages:
    t = (OUT / rel).read_text()
    nz = rel.startswith("nz/")
    body = t.split("<body>", 1)[-1]
    bar = re.search(r'<div class="crisis-bar".*?</div></div>', body, re.S)
    if not bar or body.index('<div class="crisis-bar"') > body.index("<header"):
        fail(f"{rel}: crisis bar missing or not above the header")
    else:
        need = NZ_CRISIS if nz else US_CRISIS
        if not all(c in bar.group(0) for c in need):
            fail(f"{rel}: crisis bar missing a number")
        frame = NZ_FRAME if nz else US_FRAME
        if frame not in bar.group(0):
            fail(f"{rel}: crisis bar missing the country line")
    if rel == "index.html":
        want = SITE + "/"
    elif rel == "nz/index.html":
        want = SITE + "/nz/"
    else:
        want = SITE + "/" + rel
    if f'<link rel="canonical" href="{want}">' not in t:
        fail(f"{rel}: canonical tag is not {want}")
    if 'id="country"' not in t or "United States" not in t or "New Zealand" not in t:
        fail(f"{rel}: country switcher missing")
    foot = t.split("<footer", 1)[-1].split("</footer>", 1)[0]
    if nz:
        if "health-privacy.html" in t or "Consumer Health Data Privacy Policy" in t or "My Health My Data" in t:
            fail(f"{rel}: Washington health-privacy text on an NZ page")
        if 'href="tel:911"' in t or 'href="tel:988"' in t:
            fail(f"{rel}: US emergency number on an NZ page")
        if "Privacy Policy" not in foot or "Terms of Use" not in foot:
            fail(f"{rel}: NZ footer missing privacy or terms")
    else:
        if "health-privacy.html\">Consumer Health Data Privacy Policy</a>" not in foot:
            fail(f"{rel}: footer missing Consumer Health Data Privacy Policy link")
        if 'href="tel:111"' in t or "1737" in t:
            fail(f"{rel}: NZ number on a US page")
    note = "Quick Exit leaves the page fast but does not clear browser history."
    if note not in t or "data-quick-exit" not in t:
        fail(f"{rel}: Quick Exit link or history note missing")
    if "window.open" in t:
        fail(f"{rel}: uses window.open")
    body = t.split("<body>", 1)[-1]
    iq = body.find("data-quick-exit")
    if nz:
        if 'href="https://www.metservice.com/"' not in t or "weather.gov" in t:
            fail(f"{rel}: Quick Exit is not the NZ weather site")
        if not (0 <= body.find('href="tel:111"') < body.find('href="tel:1737"') < iq):
            fail(f"{rel}: tel:111 and tel:1737 are not before Quick Exit")
    else:
        if 'href="https://www.weather.gov/"' not in t or "metservice.com" in t:
            fail(f"{rel}: Quick Exit is not the US weather site")
        if not (0 <= body.find('href="tel:911"') < body.find('href="tel:988"') < iq):
            fail(f"{rel}: tel:911 and tel:988 are not before Quick Exit")
    for s in re.findall(r'<script[^>]+src="([^"]+)"', t):
        if not (OUT / rel).parent.joinpath(s.split("?")[0]).resolve().exists():
            fail(f"{rel}: script not published: {s}")
for rel in published:
    if rel.endswith(".js") and "window.open" in (OUT / rel).read_text():
        fail(f"{rel}: uses window.open")

# 5. Sitemap lists every page, all on the US domain.
sm = (OUT / "sitemap.xml").read_text() if (OUT / "sitemap.xml").exists() else ""
locs = re.findall(r"<loc>(.*?)</loc>", sm)
if not locs or any(not l.startswith(SITE + "/") for l in locs): fail("sitemap.xml missing or has a non-US-domain URL")
if len(locs) != len(pages): fail(f"sitemap.xml lists {len(locs)} URLs but {len(pages)} pages are published")

print(f"_site: {len(published)} files, {len(pages)} pages")
if fails:
    print("\n".join("FAIL " + f for f in fails)); sys.exit(1)
print("ok: nothing excluded is published; no Kai; no AU numbers; US and NZ crisis bars, canonicals and country switcher checked")
