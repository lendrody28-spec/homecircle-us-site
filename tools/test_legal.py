#!/usr/bin/env python3
"""Checks Hale's US static wording file (10 Nov 2026) and the 28 Nov 2026 health-data redraft (DRAFT FOR HALE)
word for word on the built pages. Run after tools/build.py."""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted(ROOT.glob("*.html")) + sorted((ROOT / "library").glob("*.html"))
DATE = "28 November 2026"        # Privacy, Consumer Health Data Privacy Policy, request page
TERMS_DATE = "10 November 2026"  # Terms unchanged
FOOT = "Anything you save stays in this browser's local storage. Our web host logs visits. Privacy Policy · Consumer Health Data Privacy Policy · Terms of Use"
OPERATOR = "Luke Endrody (sole trader), Queensland, Australia. ABN 53 687 374 897."
STUDY = "That study tested a longer, guided program, not this page."
fail = 0

def bad(msg):
    global fail
    fail += 1
    print("FAIL", msg)

def text_of(fragment):
    """Visible text: tags removed, entities decoded, whitespace collapsed."""
    spaced = re.sub(r"</?(?:h[1-6]|p|li|ul|ol|div|section|details|summary)\b[^>]*>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", spaced))).strip()

def main_text(raw):
    return text_of(raw.split("<main", 1)[1].split("</main>", 1)[0])

if not PAGES:
    sys.exit("no html pages")

for path in PAGES:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    vis = text_of(raw)
    for banned in ("US fellowships", "collects (nothing)", "Support, not care"):
        if banned in html.unescape(raw):
            bad(f"{rel}: banned wording {banned!r} (visible text or meta)")
    if re.search(r"read-aloud|read aloud|press Play", vis, re.I):
        bad(f"{rel}: mentions read-aloud, which isn't on the US site")
    bar = raw.split('<div class="crisis-bar"', 1)[-1].split("</div></div>", 1)[0]
    for label in ("Need help now?", ">Call 911<", ">Call 988<", ">Text 988<", 'href="tel:18006624357" aria-label="Call SAMHSA\'s National Helpline, 1-800-662-4357">SAMHSA Helpline 1-800-662-4357<', 'href="tel:+18006973738" aria-label="Call or text 1-800-MY-RESET, National Problem Gambling Helpline, 1-800-697-3738">Gambling help 1-800-MY-RESET<'):
        if label not in bar:
            bad(f"{rel}: crisis bar label {label[:40]}")
    if re.search(r"kai", raw, re.I):
        bad(f"{rel}: still mentions Kai")
    if re.search(r"(?<![\d.,-])000(?![\d,])|13 ?11 ?14", vis):
        bad(f"{rel}: Australian number")
    if "(draft)" in vis or "not yet in effect" in vis:
        bad(f"{rel}: draft or placeholder wording")
    foot = text_of(raw.split("<footer", 1)[1].split("</footer>", 1)[0])
    if FOOT not in foot:
        bad(f"{rel}: Hale's footer line (section 4)")
    if 'href="' + ("../" if "/" in rel else "") + 'health-privacy.html">Consumer Health Data Privacy Policy</a>' not in raw:
        bad(f"{rel}: footer link to health-privacy.html")
    if OPERATOR not in vis:
        bad(f"{rel}: operator line")
    if "support@homecircle.au" not in vis:
        bad(f"{rel}: support email")

privacy = main_text((ROOT / "privacy.html").read_text())
for snippet in [
    f"Last updated {DATE}",
    "What we collect The site itself has no accounts, forms, cookies, ads, trackers or analytics, so it doesn't send us anything about you",
    "What your browser saves One feature saves a choice in this browser's local storage, on this device only: the \"hide breath holds\" setting. It's a single on/off choice and doesn't record any health condition.",
    "GitHub stores visitor IP addresses for security.",
    "We don't routinely see individual visitor logs, we don't keep our own visitor-log database, and we don't sell visitor information. GitHub hasn't published how long it keeps these records for GitHub Pages.",
    "We delete support emails within 90 days after our last reply",
    "Consumer health data See our Consumer Health Data Privacy Policy.",
    "Adults only HomeCircle is for people 18 and over.",
    "Changes We'll post any changes here with a new date.",
]:
    if snippet not in privacy:
        bad(f"privacy.html missing: {snippet[:70]}...")
raw_priv = (ROOT / "privacy.html").read_text()
if 'href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"' not in raw_priv: bad("privacy.html: GitHub privacy statement link")
if '<a href="health-privacy.html">Consumer Health Data Privacy Policy</a>' not in raw_priv: bad("privacy.html: pointer link to health-privacy.html")
if '<a href="health-data-request.html">' not in raw_priv: bad("privacy.html: link to health-data-request.html")
for old in ("What we collect: nothing through the site", "We can't see or use those records", "We don't collect anything through the site itself"):
    if old in privacy: bad(f"privacy.html: old wording {old!r}")

# Washington RCW 19.373.020 policy contents and .040 rights (28 Nov 2026 redraft, DRAFT FOR HALE).
hp_raw = (ROOT / "health-privacy.html").read_text()
hp = main_text(hp_raw)
for snippet in [
    f"Consumer Health Data Privacy Policy. Last updated {DATE}. This policy covers consumer health data under Washington's My Health My Data Act and similar laws in Nevada, Connecticut and other states. HomeCircle is run by Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897. Contact: support@homecircle.au (not a crisis line).",
    "What may be collected, and why",            # .020(1)(a)(i) categories and purposes
    "Where it comes from",                       # .020(1)(a)(ii) sources
    "Who it's shared with",                      # .020(1)(a)(iii)-(iv) shared categories, third parties, affiliates
    "We don't have any affiliates.",
    "GitHub, Inc. (part of Microsoft)", "ImprovMX", "Google (Gmail)",
    "confirm whether we collect, share or sell consumer health data about you",   # .040(1)(a)
    "with a list of everyone we have shared it with and how to contact them",     # .040(1)(a)
    "withdraw any consent",                                                       # .040(1)(b)
    "tell ImprovMX, Google and GitHub about your request",                        # .040(1)(c)(i)(B)
    "Requests are free, up to twice in any 12 months. You don't need an account.",  # .040(1)(d),(f)
    "We'll reply within 45 days. If we need more time, we may take 45 more days once, and we'll tell you why within the first 45 days.",  # .040(1)(g)
    "We'll respond in writing within 45 days and explain what we did and why. If we deny your appeal, you can contact your state attorney general.",  # .040(1)(h)
    "ask for your consent before we do",                                          # .020(1)(c)-(d)
    "Adults only HomeCircle is for adults 18 and over and isn't directed to children.",
    "Changes We'll post any changes here with a new date.",
]:
    if snippet not in hp:
        bad(f"health-privacy.html missing: {snippet[:70]}...")
for old in ("We don't collect consumer health data through the site", "We don't receive, use, sell or share them"):
    if old in hp: bad(f"health-privacy.html: blanket claim Hale flagged {old!r}")
for href in ("https://support.github.com/contact/privacy", "https://improvmx.com/contact/", "https://support.google.com/policies/contact/general_privacy_form", "https://www.atg.wa.gov/file-complaint", "health-data-request.html"):
    if f'href="{href}"' not in hp_raw: bad(f"health-privacy.html: link {href}")

req_raw = (ROOT / "health-data-request.html").read_text()
req = main_text(req_raw)
for snippet in ["Health data requests and appeals", f"Last updated {DATE}", "You don't need an account", "Appeal a decision", "This email is not a crisis line."]:
    if snippet not in req: bad(f"health-data-request.html missing: {snippet}")
for subj in ("Health%20data%20request%3A%20confirm%20and%20copy", "Health%20data%20request%3A%20delete", "Health%20data%20request%3A%20withdraw%20consent", "Appeal%3A%20health%20data%20request"):
    if f'href="mailto:support@homecircle.au?subject={subj}"' not in req_raw: bad(f"health-data-request.html: mailto {subj}")
if "<form" in req_raw or "<input" in req_raw.split("<main", 1)[1]: bad("health-data-request.html: must stay email-only (no forms)")
if 'Read our <a href="health-privacy.html">Consumer Health Data Privacy Policy</a>' not in (ROOT / "index.html").read_text():
    bad("index.html: conspicuous homepage link to the health policy (RCW 19.373.020(1)(b))")

# Data minimisation: the only saved value is the hideHolds on/off choice; no health conditions stored.
site_js = (ROOT / "assets" / "site.js").read_text()
for cond in ("heartOrBloodPressure", "asthmaOrLung", "pregnancy", "panicAttacks", "hc.kai", "hc.journal", "hc.circle", "fetch(", "XMLHttpRequest", "sendBeacon"):
    if cond in site_js: bad(f"assets/site.js still has {cond!r}")
if (ROOT / "assets" / "readaloud.js").exists(): bad("assets/readaloud.js is back in the repo")

terms = main_text((ROOT / "terms.html").read_text())
for snippet in [
    f"Last updated {TERMS_DATE}",
    "Support, not medical care HomeCircle is general wellness and peer-support information. It is not a medical device, not medical advice, diagnosis or treatment, and not an emergency or crisis service. In an emergency call 911. For crisis support call or text 988.",
    "There is no arbitration and no class-action waiver.",
    "These terms are governed by the laws of Queensland, Australia.",
]:
    if snippet not in terms:
        bad(f"terms.html missing: {snippet[:70]}...")

support = main_text((ROOT / "support.html").read_text())
for snippet in [
    "Does the website collect my data? Not through the site itself. There are no forms, cookies, ads, trackers, analytics or third-party scripts or fonts, and nothing you save is sent to HomeCircle. Like any website, our web host, GitHub, automatically receives request information when you open a page, including your IP address and the page you asked for.",
    "What does the website save, and where? Only what you choose to save: the \"hide breath holds\" setting.",
]:
    if snippet not in support:
        bad(f"support.html missing: {snippet[:70]}...")
if "Is Kai on the website?" in support: bad("support.html still has the Kai question")

for name in ("library/urge-surfing.html", "library/urge-surfing-meditation.html"):
    if STUDY not in text_of((ROOT / name).read_text()):
        bad(f"{name}: missing the longer-program sentence")

# New Zealand section. Own privacy and terms. No Washington My Health My Data text.
NZ_PAGES = sorted((ROOT / "nz").rglob("*.html"))
CGA = "Nothing in these terms limits any rights you may have under New Zealand consumer law that cannot be excluded."
if not NZ_PAGES:
    bad("no /nz pages")
for path in NZ_PAGES:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text()
    if re.search(r"kai", raw, re.I):
        bad(f"{rel}: mentions Kai")
    for banned in ("My Health My Data", "RCW 19.373", "health-privacy.html", "Washington", "gamblersanonymous.org.nz", "24/7", "apps.apple.com"):
        if banned in raw:
            bad(f"{rel}: banned on NZ pages: {banned}")
    if "Luke Endrody" not in raw or "ABN 53 687 374 897" not in raw or "support@homecircle.au" not in raw:
        bad(f"{rel}: operator or support email")
    if "Queensland" not in raw:
        bad(f"{rel}: Queensland operator")

nz_privacy = main_text((ROOT / "nz/privacy.html").read_text())
for snippet in (
    "Privacy Act 2020",
    "Ask Luke in writing first",
    "Office of the Privacy Commissioner",
    "Information does leave New Zealand",
    "ImprovMX to Gmail",
    "within 90 days after our last reply",
    "IP address, the page URL, and the time",
    "Luke does not see or control those logs",
    'the "hide breath holds" setting',
    "no tracking cookies",
    "18 and over",
    "ABN 53 687 374 897",
):
    if snippet not in nz_privacy:
        bad(f"nz/privacy.html missing: {snippet[:70]}")
nz_priv_raw = (ROOT / "nz/privacy.html").read_text()
if 'href="https://www.privacy.org.nz/"' not in nz_priv_raw:
    bad("nz/privacy.html: Office of the Privacy Commissioner link")
if "no data leaves" in nz_priv_raw:
    bad("nz/privacy.html claims no data leaves New Zealand")

nz_terms = main_text((ROOT / "nz/terms.html").read_text())
for snippet in (
    CGA,
    "These terms are governed by the laws of Queensland, Australia.",
    "You must be 18 or older to use HomeCircle.",
    "It is not medical advice, not a diagnosis, and not treatment.",
    "HomeCircle does not host meetings.",
    "No New Zealand iOS app is available.",
    "SMART Recovery",
    "not a crisis line",
):
    if snippet not in nz_terms:
        bad(f"nz/terms.html missing: {snippet[:70]}")

for name in ("nz/help.html", "nz/support-now.html", "nz/start-here.html"):
    body = main_text((ROOT / name).read_text())
    for snippet in (
        "1737 is not a crisis team",
        "not a mental health service for people with severe mental illness or psychological distress",
        "0800 543 354",
        "7:00am to midnight",
        "0508 828 865",
        "0800 611 116",
        "0800 787 797",
        "Call 111",
    ):
        if snippet not in body and snippet not in (ROOT / name).read_text():
            bad(f"{name} missing: {snippet}")
start = main_text((ROOT / "nz/start-here.html").read_text())
if "benzodiazepines" not in start or "0800 611 116" not in start or "call 111" not in start.lower():
    bad("nz/start-here.html: withdrawal banner must name 111 and Healthline")
if "SAMHSA" in start or "988" in start:
    bad("nz/start-here.html: US crisis line in the body")

def main_of(rel):
    return (ROOT / rel).read_text().split("<main", 1)[1].split("</main>", 1)[0]

for rel in ("start-here.html", "nz/start-here.html"):
    body = main_of(rel)
    steps = ["Safety first", "A calm tool", "A first meeting", "Official meeting finders", "Family and supporters"]
    pos = 0
    for step in steps:
        nxt = body.find(step, pos)
        if nxt < 0:
            bad(f"{rel}: numbered path missing {step}")
            break
        pos = nxt
    if body.count('<li><h3>') < 4 or body.count('<li><h3>') > 6:
        bad(f"{rel}: numbered path should be 4 to 6 steps")
    if 'href="families.html"' not in body:
        bad(f"{rel}: fork does not link to the family page")

us_fam = main_of("families.html")
talk = us_fam.find("Starting a calm conversation")
for bit in ("tel:911", "1-800-799-7233", "sms:88788", "START", "tel:988", "1-800-662-4357", "https://al-anon.org/", "https://nar-anon.org/", "Don't confront someone while they are intoxicated or if you feel unsafe."):
    at = us_fam.find(bit)
    if at < 0 or talk < 0 or at > talk:
        bad(f"families.html: {bit} is not above the conversation tips")
nz_fam = main_of("nz/families.html")
nz_talk = nz_fam.find("Starting a calm conversation")
for bit in ("tel:111", "0800 733 843", "tel:0800733843", "0800 456 450", "tel:0800456450", "1737 is not a crisis team", "not a mental health service for people with severe mental illness or psychological distress", "0800 543 354", "sms:4357", "HELP", "7:00am to midnight, seven days", "0800 787 797", "sms:8681", "https://al-anon.org.nz/", "Don't confront someone while they are intoxicated or if you feel unsafe."):
    at = nz_fam.find(bit)
    if at < 0 or nz_talk < 0 or at > nz_talk:
        bad(f"nz/families.html: {bit} is not above the conversation tips")
if re.search(r"youth", nz_fam, re.I):
    bad("nz/families.html: youth line should be omitted")

for rel, banned in (("hard-moments.html", ("tel:111", "1737", "metservice.com")), ("nz/hard-moments.html", ("tel:911", "tel:988", "SAMHSA", "weather.gov"))):
    raw = (ROOT / rel).read_text()
    body = main_of(rel)
    for heading in ("After work", "Social events and parties", "Holidays"):
        if heading not in body:
            bad(f"{rel}: missing {heading}")
    cut = body.find("cutting back or stopping")
    warn = body.find("suddenly without a doctor", cut if cut >= 0 else 0)
    if cut < 0 or warn < 0 or warn - cut > 500:
        bad(f"{rel}: cutting back or stopping is not paired with the withdrawal warning")
    for bit in banned:
        if bit in raw:
            bad(f"{rel}: other-region token {bit}")
if "7:00am to midnight, seven days" not in main_of("nz/hard-moments.html") or "1737 is not a crisis team" not in main_of("nz/hard-moments.html"):
    bad("nz/hard-moments.html: Lifeline hours or 1737 caveat missing")

print(f"{len(PAGES)} US pages and {len(NZ_PAGES)} NZ pages checked, {fail} failure(s)")
sys.exit(1 if fail else 0)
