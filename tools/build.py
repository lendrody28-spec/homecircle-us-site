#!/usr/bin/env python3
"""Builds the static HomeCircle website from tools/app-content.json (pulled from the
iOS app source by extract_app_content.py) and events.json. Run from the repo root:
  python3 tools/build.py
"""
import json, html, os, re, datetime, pathlib, copy

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "tools" / "app-content.json").read_text())
L = C["legal"]
E = html.escape
ITEMS = {i["id"]: i for i in C["items"]}
ARTS, DRAW, HERO, BG = C["arts"], C["drawing"], C["hero"], C["backgrounds"]
TODAY = datetime.date.today().isoformat()

# Words that only make sense inside the iPhone app, changed for the web. Listed in the report.
WEB_EDITS = {
    "When it eases, jot what helped. That note stays on this phone.": "When it eases, jot down what helped.",
    "Angry: is something unnamed? You can tell a sponsor or write it here, on this phone.": "Angry: is something unnamed? You can tell a sponsor or write it down.",
    "This practice is off until you turn it on in Profile. If focusing inward brings up distress, stop.": "This practice stays hidden until you choose to show it. If focusing inward brings up distress, stop.",
    "The out-breath is the long part. The hold is optional in spirit: skip this practice if holds are off in Health safety.": "The out-breath is the long part. Skip this practice if breath holds aren't right for you (see the safety note above).",
    "Use it when the other counts are hidden by your health notes, or whenever you prefer it.": "Use it if breath holds aren't right for you, or whenever you prefer it.",
    "Use the official site, or find a meeting in the app.": "Use the official site to find a meeting.",
}
def web(t):
    return WEB_EDITS.get(t, t)

PAGES = [("index.html", "Home"), ("start-here.html", "Start here"), ("library.html", "Library"),
         ("twelve-steps.html", "12 Steps"), ("meditations.html", "Breathing & practices"),
         ("meetings.html", "Meetings"), ("support-now.html", "Support now"), ("help.html", "Help"),
         ("support.html", "Support")]
PRIVACY = L["privacyURL"]
TERMS = L["termsURL"]
import hashlib as _h
CSS_V = _h.sha1((ROOT / "assets" / "site.css").read_bytes()).hexdigest()[:8]
SITE_V = _h.sha1((ROOT / "assets" / "site.js").read_bytes()).hexdigest()[:8]
SITE_URL = "https://homecirclerecovery.com"

# Published HTML paths on each site. hreflang tags are generated from the intersection.
AU_SITE_PATHS = {
    'before-you-drive.html',
    'events.html',
    'families/child.html',
    'families/family.html',
    'families/friend.html',
    'families/index.html',
    'families/kids.html',
    'families/overdose.html',
    'families/partner.html',
    'families/safety.html',
    'families/withdrawal.html',
    'help.html',
    'index.html',
    'library.html',
    'library/24-hour-plan.html',
    'library/4-7-8-breathing.html',
    'library/alcohol-and-the-body.html',
    'library/alcoholics-anonymous.html',
    'library/body-and-recovery-stages.html',
    'library/body-scan.html',
    'library/box-breathing.html',
    'library/breathing-anchor.html',
    'library/cannabis-and-the-body.html',
    'library/gambling-support.html',
    'library/grounding-5-4-3-2-1.html',
    'library/halt.html',
    'library/mindful-eating.html',
    'library/mindful-walking.html',
    'library/narcotics-anonymous.html',
    'library/one-thing-focus.html',
    'library/opioids-and-the-body.html',
    'library/pornography-addiction-support.html',
    'library/recovery-books.html',
    'library/slow-out-breath.html',
    'library/stimulants-and-the-body.html',
    'library/stress-and-anxiety.html',
    'library/urge-surfing-meditation.html',
    'library/urge-surfing.html',
    'meditations.html',
    'meetings.html',
    'support.html',
    'twelve-steps.html',
    'your-circle.html',
}
US_SITE_PATHS = {
    'before-you-drive.html',
    'health-data-request.html',
    'health-privacy.html',
    'help.html',
    'index.html',
    'start-here.html',
    'support-now.html',
    'library.html',
    'library/24-hour-plan.html',
    'library/4-7-8-breathing.html',
    'library/alcoholics-anonymous.html',
    'library/body-scan.html',
    'library/box-breathing.html',
    'library/breathing-anchor.html',
    'library/gamblers-anonymous.html',
    'library/grounding-5-4-3-2-1.html',
    'library/halt.html',
    'library/mindful-eating.html',
    'library/mindful-walking.html',
    'library/narcotics-anonymous.html',
    'library/one-thing-focus.html',
    'library/pornography-addiction-support.html',
    'library/recovery-books.html',
    'library/slow-out-breath.html',
    'library/stress-and-anxiety.html',
    'library/urge-surfing-meditation.html',
    'library/urge-surfing.html',
    'meditations.html',
    'meetings.html',
    'overdose.html',
    'privacy.html',
    'support.html',
    'terms.html',
    'twelve-steps.html',
    'families.html',
    'hard-moments.html',
}

# NZ pages are a country section. No overdose, driving, or Washington health-privacy pages.
NZ_SITE_PATHS = US_SITE_PATHS - {
    'before-you-drive.html',
    'health-data-request.html',
    'health-privacy.html',
    'overdose.html',
}

AU_ORIGIN = "https://homecircle.au"
US_ORIGIN = "https://homecirclerecovery.com"
US_FRAME = "US emergency: 911 — outside the US? Switch country or call your local emergency number"
NZ_FRAME = "NZ emergency: 111 — outside New Zealand? Switch country or call your local emergency number"
NZ_INDEPENDENCE = (
    "HomeCircle is an independent directory and isn't affiliated with or endorsed by Alcoholics Anonymous, "
    "Narcotics Anonymous, Gamblers Anonymous, Al-Anon, Nar-Anon, Porn Addicts Anonymous or SMART Recovery. "
    "HomeCircle does not host meetings."
)
NZ_NO_APP = "No New Zealand iOS app is available."
NZ_TRAUMA = "If focusing inward brings up distressing memories, open your eyes, ground yourself, and talk to your doctor or counsellor."
CGA_SAVINGS = "Nothing in these terms limits any rights you may have under New Zealand consumer law that cannot be excluded."

def section_rel(path):
    return path[3:] if path.startswith("nz/") else path

def prefixes(path):
    """asset_r reaches the repo root. nav_r stays inside the country section."""
    depth = path.count("/")
    asset_r = "../" * depth
    nav_depth = depth - 1 if path.startswith("nz/") else depth
    return asset_r, "../" * nav_depth

def rel_href(from_path, to_path):
    from_dir = pathlib.PurePosixPath(from_path).parent.as_posix()
    return os.path.relpath(to_path, from_dir if from_dir != "." else ".")

def page_abs_url(origin, path):
    if path in ("index.html", ""):
        return origin + "/"
    if path == "nz/index.html":
        return origin + "/nz/"
    return origin + "/" + path

def hreflang_tags(path):
    """en-US and en-NZ for pages that exist in each section. en-AU and x-default stay on the AU site when that page exists."""
    rel = section_rel(path)
    tags = []
    if rel in US_SITE_PATHS:
        tags.append(("en-US", page_abs_url(US_ORIGIN, rel)))
    if rel in NZ_SITE_PATHS:
        nz_path = "nz/index.html" if rel == "index.html" else "nz/" + rel
        tags.append(("en-NZ", page_abs_url(US_ORIGIN, nz_path)))
    if rel in AU_SITE_PATHS:
        tags.append(("en-AU", page_abs_url(AU_ORIGIN, rel)))
    if rel in AU_SITE_PATHS:
        tags.append(("x-default", page_abs_url(AU_ORIGIN, rel)))
    elif rel in US_SITE_PATHS:
        tags.append(("x-default", page_abs_url(US_ORIGIN, rel)))
    return "".join(f'<link rel="alternate" hreflang="{lang}" href="{href}">\n' for lang, href in tags)

def with_country(title, country):
    name = "New Zealand" if country == "nz" else "United States"
    if "HomeCircle" in title:
        return title.replace("HomeCircle", f"HomeCircle {name}", 1)
    return f"{title} ({name})"

def nz_plain(t):
    """NZ spelling for shared library text. URLs are not passed through here."""
    if not isinstance(t, str):
        return t
    t = (t.replace("counselors", "counsellors").replace("Counselors", "Counsellors")
          .replace("counselor", "counsellor").replace("Counselor", "Counsellor")
          .replace("counseling", "counselling").replace("Counseling", "Counselling"))
    t = re.sub(r"\bprograms\b", "programmes", t)
    t = re.sub(r"\bprogram\b", "programme", t)
    t = re.sub(r"\bPrograms\b", "Programmes", t)
    t = re.sub(r"\bProgram\b", "Programme", t)
    return t

def country_switcher(path):
    """Plain links only. No cookies and no localStorage. Matching page, or the closest safe page."""
    country = "nz" if path.startswith("nz/") else "us"
    rel = section_rel(path)
    if rel in NZ_SITE_PATHS:
        nz_path = "nz/index.html" if rel == "index.html" else "nz/" + rel
    elif rel in ("health-privacy.html", "health-data-request.html"):
        nz_path = "nz/privacy.html"
    elif rel == "overdose.html":
        nz_path = "nz/help.html"
    else:
        nz_path = "nz/index.html"
    us_path = rel if rel in US_SITE_PATHS else "index.html"
    us_href = rel_href(path, us_path)
    nz_href = rel_href(path, nz_path)
    au = page_abs_url(AU_ORIGIN, rel) if rel in AU_SITE_PATHS else AU_ORIGIN + "/"

    def link(href, label, current=False, external=False):
        attrs = f' href="{E(href)}"'
        if current:
            attrs += ' aria-current="page"'
        if external:
            attrs += ' rel="noopener"'
        return f"<a{attrs}>{label}</a>"

    us = link(us_href, "United States", current=country == "us")
    nz = link(nz_href, "New Zealand", current=country == "nz")
    au_a = link(au, 'Australia <span class="country-ext">homecircle.au</span>', external=True)
    return f"""<nav class="country-switch" id="country" aria-label="Country"><div class="wrap"><span class="country-switch-label">Country</span>{us}{nz}{au_a}</div></nav>"""
HEALTH_PRIVACY = "health-privacy.html"
# Email-based request and appeal route for the health data policy (WA RCW 19.373.040). DRAFT FOR HALE, 28 Nov 2026.
DATA_REQUEST = "health-data-request.html"
# Hale's wording file (10 Nov 2026), section 4: footer line on every page.
BROWSER_ONLY = "Anything you save stays in this browser's local storage. Our web host logs visits."
# The only feature that saves anything on the US site (hc.health.v1, key hideHolds). Hale's file, sections 1 and 3.
SAVED_FEATURES = 'the "hide breath holds" setting'
BUILT = []   # every page written, for sitemap.xml
SLUG = {
    "breath-box": "box-breathing", "breath-478": "4-7-8-breathing", "breath-46": "slow-out-breath",
    "guide-urge": "urge-surfing", "guide-halt": "halt", "guide-24h": "24-hour-plan", "guide-54321": "grounding-5-4-3-2-1",
    "guide-one": "one-thing-focus", "guide-stress": "stress-and-anxiety", "body-alcohol": "alcohol-and-the-body",
    "body-stimulants": "stimulants-and-the-body", "body-opioids": "opioids-and-the-body", "body-cannabis": "cannabis-and-the-body",
    "med-urge": "urge-surfing-meditation", "med-scan": "body-scan", "med-breath": "breathing-anchor", "med-walk": "mindful-walking",
    "med-eat": "mindful-eating", "fell-aa": "alcoholics-anonymous", "fell-na": "narcotics-anonymous", "fell-ga": "gambling-support",
    "fell-pa": "pornography-addiction-support",
}
SLUG["fell-ga"] = "gamblers-anonymous"
def item_href(i, r=""):
    return f"{r}library/{SLUG[i]}.html"
BOOKS_HREF = "library/recovery-books.html"

HEART = '<svg class="heart" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M12 21.2l-1.4-1.3C5.4 15.3 2 12.2 2 8.4 2 5.3 4.4 3 7.4 3c1.7 0 3.4.8 4.6 2.1C13.2 3.8 14.9 3 16.6 3 19.6 3 22 5.3 22 8.4c0 3.8-3.4 6.9-8.6 11.5L12 21.2z"/></svg>'

def tel(line, label=None):
    """A call button for one HelpDirectory line, exactly as the app shows it."""
    return f'<a class="btn ghost" href="tel:{line["dial"]}">{E(label or "Call " + line["displayNumber"])}</a>'

def canonical(path):
    if path == "index.html":
        return SITE_URL + "/"
    if path == "nz/index.html":
        return SITE_URL + "/nz/"
    return SITE_URL + "/" + path

def head(title, desc, r, path):
    country = "nz" if path.startswith("nz/") else "us"
    lang = "en-NZ" if country == "nz" else "en-US"
    return f"""<!DOCTYPE html>
<html lang="{lang}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
<meta name="referrer" content="no-referrer">
<title>{E(with_country(title, country))}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canonical(path)}">
{hreflang_tags(path)}<link rel="icon" href="{r}favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/logo-192.png">
<link rel="stylesheet" href="{r}assets/site.css?v={CSS_V}">
<script src="{r}assets/site.js?v={SITE_V}" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{country_switcher(path)}
{crisis_bar(country)}"""

US_EXIT_HREF = "https://www.weather.gov/"
NZ_EXIT_HREF = "https://www.metservice.com/"
TRUST = "Nothing you type is saved by HomeCircle — what you type stays on your screen and clears when you close this tab"
WITHDRAWAL = (
    "Do not stop heavy drinking, or sedatives such as benzodiazepines (benzos), suddenly without a doctor. "
    "Stopping either one all at once can be dangerous. Talk with a doctor before you cut down or stop."
)

def quick_exit(country):
    """A real link, after the crisis tel: links. Script upgrades the click to location.replace. No key shortcut."""
    if country == "nz":
        href, where = NZ_EXIT_HREF, "a New Zealand weather site"
    else:
        href, where = US_EXIT_HREF, "a US weather site"
    return (
        f'<p class="qe-row"><a class="qe-link" id="site-quick-exit" href="{href}" data-quick-exit '
        f'rel="noopener" aria-label="Quick Exit, leaves this page for {where}" '
        f'aria-describedby="site-quick-exit-note">Quick Exit</a>'
        f'<span class="qe-note" id="site-quick-exit-note">Quick Exit leaves the page fast but does not clear browser history.</span></p>'
    )

def doors(you_href, you_p, care_href, care_p):
    return f"""<section class="fork" aria-labelledby="fork-h">
<h2 id="fork-h">For yourself, or for someone you care about</h2>
<div class="grid g2">
<a class="card fork-door" href="{you_href}"><span class="tag">For yourself</span><h3>For yourself</h3><p>{you_p}</p></a>
<a class="card fork-door" href="{care_href}"><span class="tag">For someone you care about</span><h3>For someone you care about</h3><p>{care_p}</p></a>
</div>
</section>"""

def crisis_bar(country="us"):
    """Static crisis bar. Plain links: works with no JavaScript.
    At 480px and under, the longer helplines sit in a no-JS <details> so the bar stays compact.
    Quick Exit is a later full-width row, so the emergency tel: links stay first and uncrowded."""
    if country == "nz":
        drug = '<a class="cb-btn" href="tel:0800787797" aria-label="Call the Alcohol Drug Helpline, 0800 787 797">Alcohol Drug 0800 787 797</a>'
        gam = '<a class="cb-btn" href="tel:0800654655" aria-label="Call the Gambling Helpline, 0800 654 655">Gambling 0800 654 655</a>'
        life = '<a class="cb-btn" href="tel:0800543354" aria-label="Call Lifeline Aotearoa, 0800 543 354, 7:00am to midnight">Lifeline 0800 543 354</a>'
        more = drug + gam + life
        return f"""<div class="crisis-bar" role="region" aria-label="New Zealand crisis lines"><div class="wrap"><p class="cb-frame">{NZ_FRAME}</p><strong class="cb-lead">Need help now?</strong>
  <a class="cb-btn cb-emergency" href="tel:111">Call 111</a>
  <a class="cb-btn" href="tel:1737" aria-label="Call 1737, Need to Talk? 1737 is not a crisis team">Call 1737</a>
  <a class="cb-btn" href="sms:1737" aria-label="Text 1737, Need to Talk?">Text 1737</a>
  <span class="cb-wide">{more}</span>
  <details class="cb-more"><summary>More help lines</summary>{more}</details>
  {quick_exit("nz")}
</div></div>"""
    sam = '<a class="cb-btn" href="tel:18006624357" aria-label="Call SAMHSA\'s National Helpline, 1-800-662-4357">SAMHSA Helpline 1-800-662-4357</a>'
    gam = '<a class="cb-btn" href="tel:+18006973738" aria-label="Call or text 1-800-MY-RESET, National Problem Gambling Helpline, 1-800-697-3738">Gambling help 1-800-MY-RESET</a>'
    return f"""<div class="crisis-bar" role="region" aria-label="United States crisis lines"><div class="wrap"><p class="cb-frame">{US_FRAME}</p><strong class="cb-lead">Need help now?</strong>
  <a class="cb-btn cb-911" href="tel:911">Call 911</a>
  <a class="cb-btn" href="tel:988" aria-label="Call 988, Suicide and Crisis Lifeline">Call 988</a>
  <a class="cb-btn" href="sms:988" aria-label="Text 988, Suicide and Crisis Lifeline">Text 988</a>
  <span class="cb-wide">{sam}{gam}</span>
  <details class="cb-more"><summary>More help lines</summary>{sam}{gam}</details>
  {quick_exit("us")}
</div></div>"""

def header(active, nav_r, asset_r, country="us"):
    lis = "".join(f'<li><a href="{nav_r}{h}"{" aria-current=\"page\"" if h == active else ""}>{E(t)}</a></li>' for h, t in PAGES)
    if country == "nz":
        badge = '<span class="nz-badge" title="HomeCircle New Zealand"><span class="sr-only">, New Zealand</span><span aria-hidden="true">NZ</span></span>'
        hint = "Opens Call 111 and New Zealand helplines."
        label = "Get help now"
    else:
        badge = '<span class="us-badge" title="HomeCircle US"><span class="sr-only">, United States</span><span aria-hidden="true">US</span></span>'
        hint = C["crisis"]["accessibilityHint"]
        label = C["crisis"]["accessibilityLabel"]
    return f"""
<header class="site-head"><div class="wrap">
  <a class="brand" href="{nav_r}index.html"><img src="{asset_r}assets/logo-96.png" alt="" width="46" height="46"><span><b>HomeCircle</b>{badge}<small>Support for your recovery journey</small></span></a>
  <button class="btn ghost menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menu</button>
  <nav class="nav" id="site-nav" aria-label="Main"><ul>{lis}</ul></nav>
</div></header>
<a class="help-pill" id="help-pill" href="{nav_r}help.html#now" aria-label="{E(label)}" aria-describedby="help-pill-hint" aria-controls="help-dialog">{HEART}<span aria-hidden="true">Help</span></a>
<span class="sr-only" id="help-pill-hint">{E(hint)}</span>"""

def footer(nav_r, country="us"):
    if country == "nz":
        return f"""
<footer class="site-foot"><div class="wrap cols">
  <div>
    <h2>HomeCircle</h2>
    <p>Support for your recovery journey in Aotearoa New Zealand. Free, with no accounts, no sign-in, no tracking cookies, no ads, no trackers and no analytics. {NZ_NO_APP}</p>
    <p>{E(L["gpLine"])} {E(L["notMedicalDevice"])} In an emergency in New Zealand call <a href="tel:111">111</a>.</p>
    <p>{NZ_INDEPENDENCE}</p>
    <p>For people 18 and over.</p>
  </div>
  <div><h2>Explore</h2><ul>{"".join(f'<li><a href="{nav_r}{h}">{E(t)}</a></li>' for h, t in PAGES)}<li><a href="{nav_r}families.html">Family &amp; supporters</a></li><li><a href="{nav_r}hard-moments.html">Hard moments</a></li></ul></div>
  <div><h2>About</h2><ul>
    <li><a href="{nav_r}{PRIVACY}">Privacy Policy</a></li>
    <li><a href="{nav_r}{TERMS}">Terms of Use</a></li>
    <li><a href="{nav_r}support.html#website">About this website</a></li>
    <li><a href="mailto:support@homecircle.au">Contact</a></li>
    <li><a href="mailto:{L["supportEmail"]}">{L["supportEmail"]}</a> (not a crisis line)</li>
  </ul><p class="small">The only thing saved in this browser is the "hide breath holds" setting. GitHub Pages, in the United States, logs the IP address, the page URL and the time. Luke does not see or control those logs. <a href="{nav_r}{PRIVACY}">Privacy Policy</a> · <a href="{nav_r}{TERMS}">Terms of Use</a></p></div>
</div><div class="wrap"><p class="fine-print">© 2026 {E(L["owner"])} (sole trader), {E(L["ownerPlace"])}. ABN 53 687 374 897. This section is for people in New Zealand.</p></div></footer>
<dialog class="help" id="help-dialog" aria-labelledby="help-title">
  <div class="help-in">
    <button class="close-x" type="button" data-close aria-label="Close">×</button>
    <h2 id="help-title">Get help now</h2>
    <ul class="help-lines">
      <li><a class="first" href="tel:111">Call 111<small>If a life is in danger. Police, fire or ambulance.</small></a></li>
      <li><a class="second" href="tel:1737">Call 1737<small>Need to talk, any time. 1737 is not a crisis team. You can also text 1737.</small></a></li>
    </ul>
    <p>Lifeline Aotearoa, 0800 543 354, is open from 7:00am to midnight. If a life is in danger, call 111.</p>
    <a class="btn ghost wide" href="{nav_r}support-now.html">I need support now</a>
    <a class="btn ghost wide" href="{nav_r}help.html">More helplines on the Help page</a>
    <button class="btn ghost wide plain" type="button" data-close>Close</button>
  </div>
</dialog>
</body>
</html>
"""
    s_ = C["crisis"]
    return f"""
<footer class="site-foot"><div class="wrap cols">
  <div>
    <h2>HomeCircle</h2>
    <p>Support for your recovery journey. Free, with no accounts, no sign-in, no cookies, no ads, no trackers and no analytics.</p>
    <p>{E(L["gpLine"])} {E(L["notMedicalDevice"])} In an emergency call <a href="tel:911">911</a>. Call or text <a href="tel:988">988</a> for the Suicide &amp; Crisis Lifeline.</p>
    <p>HomeCircle is independent and isn&#x27;t affiliated with or endorsed by Alcoholics Anonymous, Narcotics Anonymous or any other group listed on this site.</p>
  </div>
  <div><h2>Explore</h2><ul>{"".join(f'<li><a href="{nav_r}{h}">{E(t)}</a></li>' for h, t in PAGES)}<li><a href="{nav_r}before-you-drive.html">Before you drive</a></li><li><a href="{nav_r}families.html">Family &amp; supporters</a></li><li><a href="{nav_r}hard-moments.html">Hard moments</a></li></ul></div>
  <div><h2>About</h2><ul>
    <li><a href="{nav_r}{PRIVACY}">Privacy Policy</a></li>
    <li><a href="{nav_r}{TERMS}">Terms of Use</a></li>
    <li><a href="{nav_r}{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a></li>
    <li><a href="{nav_r}{DATA_REQUEST}">Health data requests and appeals</a></li>
    <li><a href="{nav_r}support.html#website">About this website</a></li>
    <li><a href="mailto:support@homecircle.au">Contact</a></li>
    <li><a href="mailto:{L["supportEmail"]}">{L["supportEmail"]}</a> (not a crisis line)</li>
  </ul><p class="small">{E(BROWSER_ONLY)} <a href="{nav_r}{PRIVACY}">Privacy Policy</a> · <a href="{nav_r}{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a> · <a href="{nav_r}{TERMS}">Terms of Use</a></p></div>
</div><div class="wrap"><p class="fine-print">© 2026 {E(L["owner"])} (sole trader), {E(L["ownerPlace"])}. ABN 53 687 374 897.</p></div></footer>
<dialog class="help" id="help-dialog" aria-labelledby="help-title">
  <div class="help-in">
    <button class="close-x" type="button" data-close aria-label="Close">×</button>
    <h2 id="help-title">{E(s_["sheetTitle"])}</h2>
    <ul class="help-lines">
      <li><a class="first" href="tel:911">Call 911<small>If a life is in danger. Police, fire or ambulance.</small></a></li>
      <li><a class="second" href="tel:988">Call 988<small>Suicide &amp; Crisis Lifeline, 24/7. You can also text 988.</small></a></li>
    </ul>
    <p>{E(s_["sheetIntro"])}</p>
    <a class="btn ghost wide" href="{nav_r}support-now.html">I need support now</a>
    <a class="btn ghost wide" href="{nav_r}help.html">More helplines on the Help page</a>
    <button class="btn ghost wide plain" type="button" data-close>Close</button>
  </div>
</dialog>
</body>
</html>
"""

def page(path, active, title, desc, body):
    asset_r, nav_r = prefixes(path)
    country = "nz" if path.startswith("nz/") else "us"
    BUILT.append(path)
    out = head(title, desc, asset_r, path) + header(active, nav_r, asset_r, country) + f'\n<main id="main"><div class="wrap">\n{body}\n</div></main>' + footer(nav_r, country)
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(out)

def art_img(key, r, cls="", eager=False):
    a = ARTS[key]
    return f'<img src="{r}assets/art/{a["asset"]}.jpg" alt="{E(a["label"])}" width="1024" height="768"{"" if eager else " loading=\"lazy\""}{f" class=\"{cls}\"" if cls else ""}>'

def tile(href, title, summary, tag, artkey, r, mins=None, hold=False):
    pic = art_img(artkey, r) if artkey else f'<div class="icon-tile" aria-hidden="true">{E(title)}</div>'
    m = f" · {mins} min" if mins and mins > 1 else ""
    return f'<a class="card tile" href="{href}"{" data-breath-hold" if hold else ""}>{pic}<div class="tbody"><span class="tag">{E(tag)}{m}</span><h3>{E(title)}</h3><p>{E(summary)}</p></div></a>'

def src_list(links, heading="Sources"):
    if not links: return ""
    lis = "".join(f'<li><a href="{E(l["url"])}" rel="noopener">{E(l["title"])}</a></li>' for l in links)
    return f'<div class="sources"><h3>{heading}</h3><ul>{lis}</ul></div>'

def stat_card(s):
    return f'<div class="stat"><p>{E(s["text"])}</p><a href="{E(s["sourceURL"])}" rel="noopener">Source: {E(s["sourceTitle"])}</a></div>'

def aside(r, country="us"):
    if country == "nz":
        return f"""<aside><div class="card sage"><h3>Need help now?</h3><p>If you or someone else is in danger, call <a href="tel:111">111</a>. You can call or text <a href="tel:1737">1737</a> any time. 1737 is not a crisis team. Lifeline Aotearoa is <a href="tel:0800543354">0800 543 354</a>, from 7:00am to midnight.</p><p class="small">{E(L["gpLine"])}</p><p><a href="{r}help.html">All helplines</a></p></div></aside>"""
    return f"""<aside><div class="card sage"><h3>Need help now?</h3><p>If you or someone else is in danger, call <a href="tel:911">911</a>. The 988 Suicide &amp; Crisis Lifeline is there 24/7: call or text <a href="tel:988">988</a>.</p><p class="small">{E(L["gpLine"])}</p><p><a href="{r}help.html">All helplines</a></p></div></aside>"""

# ---------- home ----------
def build_home():
    r = ""
    feats = [
        ("meditations.html", "Breathe now", "An animated breathing guide: box, 4-7-8 or a slow out-breath.", "Breathing", "breatheIn"),
        ("library.html", "Library", "Guides, breathing, meditation and links to AA, NA and GA's own sites.", "Library", "oneThing"),
        ("twelve-steps.html", "The 12 Steps", C["twelveStepsCopy"]["summary"], "12 Steps", "dayPlan"),
        ("help.html", "Helplines", "911, 988 and US helplines for substance use, crisis and domestic violence.", "Help", "handOnChest"),
    ]
    tiles = "".join(tile(h, t, s, tg, a, r) for h, t, s, tg, a in feats)
    body = f"""
<section class="hero">
  <div>
    <p class="eyebrow">Free · United States · No sign-in</p>
    <h1><span class="grad-text">Support for your recovery journey</span></h1>
    <p class="lede">HomeCircle is a free recovery support website for people in the United States. Breathe along with a guide, read plain-language guides and the 12 Steps, and find links to AA, NA and GA's own sites.</p>
    <div class="btn-row"><a class="btn" href="start-here.html">Start here</a><a class="btn ghost" href="support-now.html">I need support now</a><a class="btn ghost" href="meditations.html">Breathe now</a><a class="btn ghost" href="library.html">Open the Library</a><a class="btn ghost" href="help.html">Get help</a></div>
    <p class="small">Everything here is free. No accounts, no cookies, no ads, no trackers and no analytics. Anything you save stays in this browser. Read our <a href="{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a>.</p>
  </div>
  <div class="hero-art"><img src="assets/logo-192.png" alt="HomeCircle logo: three people with arms raised inside a circle" width="260" height="260"><p>You're not alone.</p></div>
</section>
<div class="notice"><strong>Need help right now?</strong> {E(L["notMedicalDevice"])} In an emergency call <a href="tel:911">911</a>. For crisis support call or text <a href="tel:988">988</a>. <a href="support-now.html">I need support now</a> puts those lines first, then a short grounding exercise.</div>
{doors("start-here.html", "A numbered path: safety first, a calm tool, a first meeting, and official meeting finders.", "families.html", "If you are worried about a partner, family member or friend. Safety lines come first, then a calm conversation.")}
<h2>What you can do here</h2>
<div class="grid g4">{tiles}</div>
<div class="grid g2 mt">
<div class="card sage"><h2 class="mt0">Start here</h2><p>A calm path if this is your first visit, including what a first meeting is like and an optional four-week outline.</p><a class="btn" href="start-here.html">Start here</a></div>
<div class="card"><h2 class="mt0">I need support now</h2><p>911, 988, SAMHSA, and the other US lines on this site, then a grounding exercise you can use on the page.</p><a class="btn danger" href="support-now.html">I need support now</a></div>
</div>
<div class="card sage mt" id="before-you-drive"><h2 class="mt0">Before you drive</h2><p>Other ways home if you&#x27;re not sure you&#x27;re okay to drive, what alcohol and drugs can do, and official US figures.</p><a class="btn" href="before-you-drive.html">Before you drive</a></div>
<div class="card mt"><h2 class="mt0">Hard moments</h2><p>After work, a party, or a holiday can be the loud part of the week. <a href="hard-moments.html">Hard moments</a> is a short practical guide for those patches. To find a meeting, use the <a href="meetings.html">Find a meeting</a> page, which links to each group&#x27;s own official finder.</p><a class="btn ghost" href="hard-moments.html">Hard moments</a></div>
<div class="card sage mt"><h3>Support, not medical care</h3><p>{E(L["gpLine"])}</p><p>{E(L["notAffiliated"])}</p><p>HomeCircle never reproduces the Big Book or NA literature. We link to the free official pages instead.</p></div>"""
    page("index.html", "index.html", "HomeCircle – Support for your recovery journey",
         "HomeCircle is a free US recovery support website: breathing and meditation guides, the 12 Steps, helplines and links to AA, NA and GA's own sites. No accounts.", body)

# ---------- library hub ----------
def build_library():
    r = ""
    sections = [
        ("guide", "Guides", [i for i in C["items"] if i["category"] == "guide"]),
        ("breathing", "Breathing", [i for i in C["items"] if i["category"] == "breathing"]),
        ("meditation", "Meditation", [i for i in C["items"] if i["category"] == "meditation"]),
        ("fellowship", "Fellowships", [i for i in C["items"] if i["category"] == "fellowship"]),
    ]
    chips = '<div class="filters" role="group" aria-label="Show category" hidden><button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(f'<button class="chip" type="button" data-filter="{k}" aria-pressed="false">{t}</button>' for k, t, _ in sections) + "</div>"
    out = []
    for k, t, items in sections:
        tiles = []
        if k == "fellowship":
            tiles.append(tile("twelve-steps.html", C["twelveStepsCopy"]["title"], C["twelveStepsCopy"]["summary"], "Fellowship", "dayPlan", r))
            tiles.append(tile(BOOKS_HREF, C["booksCopy"]["title"], C["booksCopy"]["summary"], "Fellowship", None, r))
        for i in items:
            tiles.append(tile(item_href(i["id"]), i["title"], web(i["summary"]), i["tag"], HERO.get(i["id"]), r, i["minutes"], i.get("breathHold")))
        out.append(f'<section data-cat="{k}" aria-labelledby="h-{k}"><h2 id="h-{k}">{t}</h2><div class="grid g4">{"".join(tiles)}</div></section>')
    body = f"""<h1>Library</h1>
<p class="lede">Resources and tools to support your growth: guides, breathing, meditation and fellowships, with links to the official US pages of AA, NA, Gamblers Anonymous, Al-Anon and Nar-Anon. Free to use here.</p>
{chips}
{HOLDS_NOTE}
{"".join(out)}
<p class="note small">{E(L["gpLine"])} {E(L["notAffiliated"])}</p>"""
    page("library.html", "library.html", "Library – HomeCircle", "Free recovery guides, breathing, meditation and links to AA, NA and GA's own sites.", body)

HOLDS_NOTE = '<p class="note small" data-holds-hidden-note hidden>Breath holds are hidden in this browser, so box breathing and 4-7-8 breathing are left out. Use the setting on the breathing page to change this.</p>'

def holds_toggle(r):
    return f"""<div class="card sage holds" id="holds"><h2 class="mt0">Breath holds</h2>
<p>{E(L["breathHold"])}</p>
<label class="check"><input type="checkbox" data-health="hideHolds"> Hide breath holds in this browser</label>
<p class="small" data-holds-status aria-live="polite"></p>
<p class="small">This choice is kept only in this browser (local storage). </p></div>"""

# ---------- breathing widget ----------
def breath_widget(ids, r, default):
    opts = "".join(f'<option value="{i}"{" selected" if i == default else ""}>{E(ITEMS[i]["title"])}</option>' for i in ids)
    cues = "".join(f'<div data-cue-for="{i}"{" hidden" if i != default else ""}><p><strong>{E(ITEMS[i]["title"])}:</strong> {E(ITEMS[i]["summary"])}</p><ul>' + "".join(f'<li><strong>{E(s["title"])}</strong>: {E(s["cue"])}</li>' for s in ITEMS[i]["steps"]) + "</ul></div>" for i in ids)
    choose = f'<div><label for="b-pattern">Pattern</label><select id="b-pattern" data-pattern>{opts}</select></div>' if len(ids) > 1 else ""
    return f"""<div class="breath player" data-breath="{default}">
  <div class="breath-stage" aria-hidden="true"><div class="breath-ring"></div><div class="breath-ball"></div><div class="breath-label dark"><b data-phase>Ready</b><span data-count></span></div></div>
  <div>
    <div class="grid g2">{choose}<div><label for="b-min">Length</label><select id="b-min" data-minutes><option value="1">1 min</option><option value="3" selected>3 min</option><option value="5">5 min</option></select></div></div>
    <div class="btn-row"><button class="btn" type="button" data-start aria-pressed="false">Start</button><span class="status" data-left aria-hidden="true"></span></div>
    <p class="sr-only small" data-live aria-live="polite"></p>
    {cues}
    <p class="small">Stop whenever you want. Press Stop or Esc to end.</p>
  </div>
</div>"""

def safety_notes(i, country="us"):
    out = []
    trauma = NZ_TRAUMA if country == "nz" else L["trauma"]
    if i["kind"] in ("breathing", "meditation"):
        out.append(f'<div class="note"><strong>Before you start.</strong> {E(L["beforeYouStart"])}</div>')
    if i.get("breathHold"):
        out.append(f'<div class="notice"><strong>Breath holds.</strong> {E(L["breathHold"])} The <a href="{item_href("breath-46", "../")}">slow out-breath</a> has no hold.</div>')
    if i.get("traumaSensitive"):
        out.append(f'<div class="note">{E(trauma)}</div>')
    return "".join(out)

def player(i, r):
    lis = []
    for s in i["steps"]:
        a = DRAW.get(s["drawing"])
        img = art_img(a, r) if a else ""
        secs = f' <span class="small">({s["seconds"]} seconds)</span>' if s["seconds"] else ""
        lis.append(f'<li class="pstep" data-seconds="{s["seconds"]}"><div class="grid g2">{img}<div><h3>{E(s["title"])}{secs}</h3><p>{E(web(s["cue"]))}</p></div></div></li>')
    return f"""<section class="player" data-player aria-labelledby="pl-h"><h2 id="pl-h" class="mt0">Step by step</h2>
<div class="pcontrols" hidden><div class="progress" aria-hidden="true"><i></i></div><p class="status" data-pos aria-live="polite"></p></div>
<ol class="steps-list">{"".join(lis)}</ol>
<div class="pcontrols btn-row" hidden><button class="btn ghost" type="button" data-prev>Back</button><button class="btn" type="button" data-play>Start</button><button class="btn ghost" type="button" data-next>Next</button><span class="count" data-pcount aria-hidden="true"></span></div>
</section>"""

def nz_item(i):
    """A copy of a library item with New Zealand numbers, links and spelling. Does not change the US source."""
    src = copy.deepcopy(i)
    repl = {
        "If the day includes danger, the plan is call 911.": "If the day includes danger, the plan is call 111.",
        "If worry or panic is getting in the way of daily life, a doctor can help. You can call or text 988 any time. In an emergency call 911.": "If worry or panic is getting in the way of daily life, a doctor can help. You can call or text 1737 any time. 1737 is not a crisis team. In an emergency call 111.",
        "The fellowship site is separate. If you need to talk today, call or text 988.": "The fellowship site is separate. If you need to talk today, call 111 in an emergency, or call or text 1737.",
        "If you need to talk today, call or text 988. The 988 Lifeline is not run by a fellowship.": "If you need to talk today, call 111 in an emergency, or call or text 1737. 1737 is not a crisis team, and it is not run by a fellowship.",
    }
    src["summary"] = repl.get(src["summary"], src["summary"])
    src["paragraphs"] = [repl.get(p, p) for p in src["paragraphs"]]
    iid = src["id"]
    if iid == "guide-stress":
        src["phoneDial"] = "1737"
        src["phoneDisplay"] = "1737"
    elif iid == "fell-aa":
        src["summary"] = "AA's own pages for Aotearoa New Zealand are on aa.org.nz. HomeCircle does not host the literature or the meetings."
        src["paragraphs"] = [
            "Alcoholics Anonymous in Aotearoa New Zealand lists its own meetings on aa.org.nz. HomeCircle does not copy fellowship literature and does not host meetings.",
            "AA New Zealand's helpline is 0800 229 6757 (0800 AA WORKS). That number belongs to AA, not to HomeCircle.",
            NZ_INDEPENDENCE,
            "Groups decide their own format. Meeting times change, so check aa.org.nz before you go.",
        ]
        src["links"] = [
            {"title": "Find an A.A. meeting in Aotearoa New Zealand", "url": "https://aa.org.nz/meetings/"},
            {"title": "A.A. meetings and the AA NZ helpline", "url": "https://aa.org.nz/a-a-meetings/"},
            {"title": "A.A. World Services (aa.org)", "url": "https://www.aa.org/"},
        ]
        src["phoneDial"] = "08002296757"
        src["phoneDisplay"] = "0800 229 6757"
    elif iid == "fell-na":
        src["summary"] = "NA Aotearoa New Zealand's own pages are on nzna.org. HomeCircle does not host the literature or the meetings."
        src["paragraphs"] = [
            "Narcotics Anonymous in Aotearoa New Zealand lists meetings on nzna.org. HomeCircle does not copy fellowship literature and does not host meetings.",
            "NA New Zealand's phoneline is 0800 628 632 (0800 NA TODAY). If you leave a message, NA says it aims to contact you within 24 hours. That number belongs to NA, not to HomeCircle.",
            NZ_INDEPENDENCE,
        ]
        src["links"] = [
            {"title": "Meetings in Aotearoa NZ (nzna.org)", "url": "https://nzna.org/meetings/"},
            {"title": "NA meeting finder", "url": "https://nzna.org/meeting-finder"},
            {"title": "Your first NA meeting (on nzna.org)", "url": "https://nzna.org/your-first-na-meeting/"},
        ]
        src["phoneDial"] = "0800628632"
        src["phoneDisplay"] = "0800 628 632"
    elif iid == "fell-ga":
        src["summary"] = "Gamblers Anonymous lists meetings on its international site. For gambling harm support in New Zealand, use the Gambling Helpline."
        src["paragraphs"] = [
            "Gamblers Anonymous is for people who think they might have a gambling problem. There are no dues or fees. HomeCircle does not host meetings.",
            "Use the official international meeting finder, and the Gambling Helpline on 0800 654 655 or text 8006.",
            NZ_INDEPENDENCE,
        ]
        src["links"] = [
            {"title": "Gamblers Anonymous meeting finder", "url": "https://gamblersanonymous.org/find-a-meeting/"},
            {"title": "Gambling Helpline", "url": "https://gamblinghelpline.co.nz/"},
        ]
        src["phoneDial"] = None
        src["phoneDisplay"] = None
    elif iid == "fell-pa":
        src["summary"] = "The fellowship site is separate. If you need to talk today, call 111 in an emergency, or call or text 1737."
        src["paragraphs"] = [
            "If you need to talk today, call 111 in an emergency, or call or text 1737. 1737 is not a crisis team, and it is not run by a fellowship.",
            "Porn Addicts Anonymous has its own site. HomeCircle does not host programme literature or meetings.",
            NZ_INDEPENDENCE,
        ]
        src["links"] = [
            {"title": "Porn Addicts Anonymous meetings", "url": "https://parec.org/meetings"},
            {"title": "Porn Addicts Anonymous", "url": "https://www.pornaddictsanonymous.org/"},
        ]
        src["phoneDial"] = "1737"
        src["phoneDisplay"] = "1737"
    src["summary"] = nz_plain(src["summary"])
    src["title"] = nz_plain(src["title"])
    src["paragraphs"] = [nz_plain(p) for p in src["paragraphs"]]
    for step in src.get("steps") or []:
        step["title"] = nz_plain(step["title"])
        step["cue"] = nz_plain(step["cue"])
    return src

def build_item(i, country="us"):
    src = nz_item(i) if country == "nz" else i
    say = (lambda t: nz_plain(web(t))) if country == "nz" else web
    rel = item_href(src["id"])
    path = ("nz/" + rel) if country == "nz" else rel
    asset_r = "../" * path.count("/")
    nav_r = "../"
    hero = HERO.get(src["id"])
    parts = [f'<p class="crumbs"><a href="../library.html">Library</a> › {E(src["category"].title() if src["category"] != "guide" else "Guides")}</p>',
             f'<h1>{E(src["title"])}</h1><p class="lede">{E(say(src["summary"]))}</p>']
    main = []
    if hero:
        main.append(f'<figure class="figure">{art_img(hero, asset_r, eager=True)}</figure>')
    main.append(safety_notes(src, country))
    paras = "".join(f"<p>{E(say(p))}</p>" for p in src["paragraphs"])
    if src["id"] == "med-scan":
        main.append(f'<div class="card sage" id="bodyscan-optin" hidden><h2 class="mt0">Body scan is off until you choose it</h2><p>It walks attention through the body. Skip it if that doesn\'t feel right. Nothing is saved.</p><button class="btn" type="button">Show the body scan</button></div><div id="bodyscan-content"><h2 tabindex="-1">About this practice</h2>{paras}')
    else:
        main.append(f'<div>{paras}</div>')
    if src["kind"] == "breathing" and src.get("breathHold"):
        main.append(f'<div class="card sage" data-holds-hidden-note hidden><h2 class="mt0">Breath holds are hidden in this browser</h2><p>You chose to hide breath holds, or saved a health note that rules them out. Try the <a href="{item_href("breath-46", "../")}">slow out-breath</a> instead, which has no hold.</p><div class="btn-row"><button class="btn ghost" type="button" data-show-holds>Show this practice anyway</button></div></div>')
        main.append(f'<div data-breath-hold><h2>Breathe along</h2>{breath_widget([src["id"]], asset_r, src["id"])}</div>')
        main.append(holds_toggle(asset_r))
    elif src["kind"] == "breathing":
        main.append(f'<h2>Breathe along</h2>{breath_widget([src["id"]], asset_r, src["id"])}')
    elif src["steps"]:
        main.append(player(src, asset_r))
    if src["id"] == "med-scan":
        main.append("</div>")
    bg = BG.get(src["id"])
    if bg:
        origin = nz_plain(bg["origin"]) if country == "nz" else bg["origin"]
        why = bg["why"].replace("a year later than people in usual aftercare.", "a year later than people in usual aftercare. That study tested a longer, guided program, not this page.")
        if country == "nz":
            why = nz_plain(why)
        sources = bg["sources"]
        if country == "nz":
            sources = [{"title": nz_plain(s["title"]), "url": s["url"]} for s in bg["sources"]]
        main.append(f'<div class="card"><h2 class="mt0">Where this comes from</h2><p>{E(origin)}</p><h2>Why it can help</h2><p>{E(why)}</p>{src_list(sources)}</div>')
    links = [l for l in src["links"] if not l.get("inAppMeetings")]
    if links:
        main.append(src_list(links, "Official pages" if src["category"] == "fellowship" else "Read more"))
    if src.get("phoneDial"):
        main.append(f'<p><a class="btn ghost" href="tel:{src["phoneDial"]}">Call {E(src["phoneDisplay"])}</a></p>')
    if src["id"] == "fell-ga" and country == "nz":
        main.append('<div class="card mt"><h2 class="mt0">Gambling Helpline</h2><p>Professional help, not a fellowship. Call 0800 654 655 or text 8006. Gambling Helpline describes the main line as a 24-hour freephone, for you or someone you are worried about.</p><div class="btn-row"><a class="btn ghost" href="tel:0800654655">Call 0800 654 655</a><a class="btn ghost" href="sms:8006">Text 8006</a><a class="btn ghost" href="https://gamblinghelpline.co.nz/" rel="noopener">gamblinghelpline.co.nz</a></div><p class="small">Checked 28 November 2026. HomeCircle does not host meetings.</p></div>')
    elif src["id"] == "fell-ga":
        main.append('<div class="card mt"><h2 class="mt0">National Problem Gambling Helpline</h2><p>Professional help, not a fellowship: free, confidential and 24/7 by call, text or chat, for you or someone you\'re worried about. Run by the National Council on Problem Gambling.</p><div class="btn-row"><a class="btn ghost" href="tel:+18006973738">Call or text 1-800-MY-RESET (1-800-697-3738)</a><a class="btn ghost" href="sms:+18006973738">Text 1-800-697-3738</a><a class="btn ghost" href="https://www.ncpgambling.org/help-treatment/" rel="noopener">ncpgambling.org</a></div><p class="small">The Gamblers Anonymous number above is a fellowship line. Checked 5 November 2026.</p></div>')
    main.append(f'<p class="small">{E(L["gpLine"])}</p>')
    body = "".join(parts) + f'<div class="layout"><div>{"".join(main)}</div>{aside(nav_r, country)}</div>'
    page(path, "library.html", f'{src["title"]} – HomeCircle Library', say(src["summary"]), body)

def build_books():
    r = "../"; B = C["booksCopy"]
    cards = "".join(f'<a class="card tile" href="{E(b["url"])}" rel="noopener"><div class="tbody"><span class="tag">{E(b["opens"])}</span><h3>{E(b["title"])}</h3><p>{E(b["detail"])}</p></div></a>' for b in C["books"])
    body = f"""<p class="crumbs"><a href="../library.html">Library</a> › Fellowships</p>
<h1>{E(B["title"])}</h1><p class="lede">{E(B["note"])}</p>
<div class="grid g3">{cards}</div>
<div class="card mt"><h2 class="mt0">Where this comes from</h2><p>Every link goes to a free page that Alcoholics Anonymous World Services or Narcotics Anonymous World Services hosts on its own site.</p></div>
<p class="small">{E(C["twelveStepsCopy"]["independence"])}</p>"""
    page(BOOKS_HREF, "library.html", "Recovery books (free to read) – HomeCircle", B["summary"], body)

def build_steps():
    r = ""; T = C["twelveStepsCopy"]
    cards = "".join(f'<div class="card"><p class="num">Step {s["number"]}</p><h3>{E(s["theme"])}</h3><p>{E(s["note"])}</p><p class="reflect">{E(s["reflection"])}</p></div>' for s in C["twelveSteps"])
    body = f"""<div class="layout"><div>
<h1>{E(T["title"])}</h1><p class="lede">{E(T["intro"])}</p>
<div class="note"><strong>In HomeCircle's own plain-language words.</strong> These notes are HomeCircle's own summaries, not the official wording of AA or NA. For AA's own wording of the Twelve Steps, see <a href="{E(T["officialURL"])}" rel="noopener">aa.org</a>.</div>
<div class="btn-row"><a class="btn" href="{E(T["officialURL"])}" rel="noopener">{E(T["officialLinkTitle"])}</a><a class="btn ghost" href="{BOOKS_HREF}">Free recovery books</a></div>
<div class="twelve">{cards}</div>
<div class="card mt"><h2 class="mt0">Where this comes from</h2><p>The 12 Steps were first written down by Alcoholics Anonymous in the 1930s. Narcotics Anonymous and other fellowships adapted them. The notes on this page are HomeCircle's own plain-language summaries, not the official wording of AA or NA.</p>{src_list([{"title": "The Twelve Steps (opens aa.org)", "url": T["officialURL"]}])}</div>
<p class="small">{E(T["independence"])}</p>
</div><aside><figure class="figure">{art_img("dayPlan", r, eager=True)}</figure><div class="card sage"><h3>Find a meeting</h3><p>Many people work the Steps with a sponsor they meet at meetings.</p><p><a href="meetings.html">Find a meeting</a> through each group&#x27;s own official finder, including AA and NA.</p></div></aside></div>"""
    page("twelve-steps.html", "twelve-steps.html", "The 12 Steps – HomeCircle", T["summary"], body)

def build_meditations():
    r = ""
    br = ["breath-46", "breath-box", "breath-478"]
    meds = [i for i in C["items"] if i["category"] == "meditation"]
    tiles_b = "".join(tile(item_href(i), ITEMS[i]["title"], ITEMS[i]["summary"], "Breathing", HERO.get(i), r, ITEMS[i]["minutes"], ITEMS[i]["breathHold"]) for i in br)
    tiles_m = "".join(tile(item_href(i["id"]), i["title"], web(i["summary"]), "Meditation", HERO.get(i["id"]), r, i["minutes"]) for i in meds)
    body = f"""<h1>Meditations and breathing</h1>
<p class="lede">Breathe along with the circle: it grows as you breathe in and shrinks as you breathe out. Then try a short guided meditation.</p>
<div class="note"><strong>Before you start.</strong> {E(L["beforeYouStart"])}</div>
<div class="notice"><strong>Breath holds.</strong> {E(L["breathHold"])} The slow out-breath has no hold.</div>
<h2>Breathing guide</h2>
{breath_widget(br, r, "breath-46")}
{holds_toggle(r)}
<h2>Breathing practices</h2>{HOLDS_NOTE}<div class="grid g3">{tiles_b}</div>
<h2>Meditations</h2><p>Each meditation is a few short steps. Eyes can stay open. Stop if you feel unwell.</p><div class="grid g3">{tiles_m}</div>
<p class="note small">{E(L["trauma"])} {E(L["gpLine"])}</p>"""
    page("meditations.html", "meditations.html", "Meditations and breathing – HomeCircle", "A free animated breathing guide (box, 4-7-8, slow out-breath) and short guided meditations.", body)

# US helplines. Each checked against the service's own website on 4 Nov 2026; sources in SOURCES.md.
# Keep to what the official page says. If something can't be verified, leave it out.
# (name, one-liner, buttons [(href, label)], more-info lines, url)
US_LINES = [
    ("988 Suicide & Crisis Lifeline", "For anyone in emotional distress, a suicidal crisis, or a substance use crisis. You don't have to be suicidal to reach out.",
     [("tel:988", "Call 988"), ("sms:988", "Text 988"), ("https://988lifeline.org/chat/", "Chat online")],
     ["Free, confidential support from trained counselors across the US and its territories, 24/7.",
      "Reasons to reach out include substance use, money worries, relationships, loneliness, and mental or physical illness.",
      "Spanish: press 2, or text AYUDA to 988. Veterans: press 1, or text 838255. TTY: use your relay service or dial 711 then 988."],
     "https://988lifeline.org/get-help/"),
    ("Crisis Text Line", "For anyone who'd rather text: stress, anxiety, loneliness, self-harm or suicidal thoughts.",
     [("sms:741741&body=HOME", "Text HOME to 741741")],
     ["Free, confidential support from a trained volunteer Crisis Counselor, 24/7, by text.",
      "Your first message can say anything. A counselor usually joins within five minutes, sometimes longer when busy.",
      "Volunteers aren't medical professionals and can't give medical advice."],
     "https://www.crisistextline.org/text-us/"),
    ("SAMHSA's National Helpline", "For people and families facing substance use or mental health issues who want treatment and support options.",
     [("tel:18006624357", "Call 1-800-662-4357")],
     ["Free, confidential treatment referral and information, 24/7, 365 days a year, in English and Spanish.",
      "Refers you to local treatment, support groups and community organizations. It doesn't provide counseling.",
      "TTY: 1-800-487-4889. You can also text your 5-digit ZIP code to 435748 (HELP4U) for help near you (English only).",
      "No insurance needed. They can refer you to state-funded or sliding-fee programs."],
     "https://www.samhsa.gov/find-help/helplines/national-helpline"),
    ("National Domestic Violence Hotline", "For anyone experiencing abuse in a relationship, or worried about someone who is.",
     [("tel:18007997233", "Call 1-800-799-7233"), ("sms:88788&body=START", "Text START to 88788")],
     ["Free, confidential, 24/7. Advocates offer support, crisis intervention, safety planning and local referrals.",
      "Live chat is on their website. If you're in immediate danger, call 911.",
      "If someone may check your phone or browser, their site has its own quick-exit button."],
     "https://www.thehotline.org/"),
    ("National Problem Gambling Helpline", "For anyone worried about their own gambling or someone else's, including family and friends.",
     [("tel:+18006973738", "Call or text 1-800-MY-RESET (1-800-697-3738)"), ("sms:+18006973738", "Text 1-800-697-3738")],
     ["Run by the National Council on Problem Gambling. Free and confidential, by call, text or chat, 24/7.",
      "Connects you to local help in all 50 states and US territories. It isn't a crisis line: in a crisis call 911 or 988.",
      "1-800-522-4700 also still works."],
     "https://www.ncpgambling.org/help-treatment/about-the-national-problem-gambling-helpline/"),
    ("Gamblers Anonymous national hotline (fellowship line)", "A fellowship line for people who think they might have a gambling problem.",
     [("tel:8552225542", "Call 855-222-5542")],
     ["A fellowship, not a professional service. Meetings are in person, online or by phone, with no dues or fees.",
      "Hours for the hotline aren't published on the site."],
     "https://gamblersanonymous.org/"),
]

def domain_of(url):
    from urllib.parse import urlparse
    d = urlparse(url).netloc
    return d[4:] if d.startswith("www.") else d

def more_info(lines, url, label=None):
    items = "".join(f"<li>{E(x)}</li>" for x in lines)
    return f'<details class="more"><summary>More info</summary><ul>{items}</ul><p><a href="{E(url)}" rel="noopener">{E(label or domain_of(url))}</a></p></details>'

def more_card(name, one, btns, info, url):
    b = "".join(f'<a class="btn ghost" href="{E(h)}"{" rel=\"noopener\"" if h.startswith("http") else ""}>{E(t)}</a>' for h, t in btns)
    return f'<div class="card"><h3>{E(name)}</h3><p class="one">{E(one)}</p><div class="btn-row">{b}</div>{more_info(info, url)}</div>'

def build_help():
    lines = "".join(more_card(*l) for l in US_LINES)
    fam = [
        ("Al-Anon Family Groups", "For people worried about someone with a drinking problem. Alateen is for teens.", [("https://al-anon.org/", "Open al-anon.org")],
         ["Al-Anon members are family and friends who learn from others who have faced similar problems.", "The site has self-assessment quizzes and meeting information."], "https://al-anon.org/"),
        ("Nar-Anon Family Groups", "For family and friends affected by someone else's drug addiction. Narateen is for teens.", [("https://nar-anon.org/", "Open nar-anon.org")],
         ["A Twelve-Step fellowship. The only requirement is a problem of addiction in a relative or friend. No dues or fees.", "World Service Office: (800) 477-6291, Monday to Friday 8am to 2pm Pacific. This is an office line, not a crisis line."], "https://nar-anon.org/contact/"),
    ]
    body = f"""<div id="now" class="btn-row"><a class="btn danger" href="tel:911">Call 911</a><a class="btn" href="tel:988">Call 988</a><a class="btn ghost" href="sms:988">Text 988</a></div>
<h1>Get help</h1>
<p class="lede">We're here to support you. Help is always available. You're not alone.</p>
<p><strong>{E(L["notMedicalDevice"])}</strong></p>
<div class="notice"><strong>Call 911 immediately</strong> if a life is in danger. <strong>Call or text 988</strong> any time, 24/7, for the Suicide &amp; Crisis Lifeline, including for a substance use crisis.</div>
<p><a href="support-now.html">I need support now</a> keeps 911 and 988 at the top of the page, then a short grounding exercise, then a link to meeting finders.</p>
<h2>Helplines</h2>
<div class="grid g3">{lines}</div>
<p class="small">These are independent services. HomeCircle is not affiliated with them.</p>
<h2 id="family">Family &amp; friends</h2>
<p><a href="families.html">Family and supporters</a> puts danger lines first, then notes on a calm conversation, boundaries, and looking after yourself. <a href="hard-moments.html">Hard moments</a> covers after work, a party, and a holiday.</p>
<div class="note">This is not medical advice. For any major concern, see a doctor. If a life is in danger, call 911.</div>
<div class="grid g2">{"".join(more_card(*f) for f in fam)}</div>
<h2>Self-help kit</h2>
<p>Tools to support you in the moment.</p>
<div class="grid g4">{tile(item_href("guide-urge"), "Urge plan", ITEMS["guide-urge"]["summary"], "Guide", "urgeWave", "")}{tile(item_href("guide-halt"), "HALT", ITEMS["guide-halt"]["summary"], "Guide", "haltPause", "")}{tile(item_href("guide-24h"), "24-hour plan", ITEMS["guide-24h"]["summary"], "Guide", "dayPlan", "")}{tile("meditations.html", "Breathe now", "An animated breathing guide.", "Breathing", "breatheOut", "")}</div>
<div class="grid g2 mt">
<div class="card"><h2 class="mt0">Keep your details private</h2><p>{E(L["privateDetails"])}</p></div>
<div class="card"><h2 class="mt0">Code of conduct</h2><p>{E(L["rulesBody"])}</p></div>
</div>
<div class="emergency-card mt"><h2 class="mt0">Call 911 immediately</h2><p>If a life is in danger, call 911 or go to your nearest emergency room.</p><a class="btn" href="tel:911">Call 911</a></div>
<div class="card mt" id="overdose"><h2 class="mt0">What to do in an overdose</h2><p>Call 911 first. Then see the signs of overdose, the first aid steps, and where to get naloxone (Narcan).</p><a class="btn" href="overdose.html">What to do in an overdose</a></div>
<div class="card sage mt" id="before-you-drive"><h2 class="mt0">Before you drive</h2><p>Other ways home if you&#x27;re not sure you&#x27;re okay to drive, what alcohol and drugs can do, and official US figures.</p><a class="btn" href="before-you-drive.html">Before you drive</a></div>
<p class="small">Hours and numbers can change, so check the service's own website. Checked 4 November 2026.</p>
<p class="small">{E(L["gpLine"])}</p>"""
    page("help.html", "help.html", "Get help – HomeCircle", "US helplines: 911, 988 Suicide & Crisis Lifeline, Crisis Text Line, SAMHSA's National Helpline, National Domestic Violence Hotline, and family support.", body)

OD_SRC = [
    ("American Red Cross: Opioid overdose first aid", "https://www.redcross.org/take-a-class/resources/learn-first-aid/opioid-overdose"),
    ("American Red Cross: CPR classes", "https://www.redcross.org/take-a-class/cpr"),
    ("CDC: Lifesaving naloxone", "https://www.cdc.gov/stop-overdose/caring/naloxone.html"),
    ("FDA: FDA approves first over-the-counter naloxone nasal spray", "https://www.fda.gov/news-events/press-announcements/fda-approves-first-over-counter-naloxone-nasal-spray"),
    ("NIAAA (NIH): Understanding the dangers of alcohol overdose", "https://www.niaaa.nih.gov/publications/brochures-and-fact-sheets/understanding-dangers-of-alcohol-overdose"),
    ("DEA: Methamphetamine fact sheet", "https://www.dea.gov/factsheets/methamphetamine"),
    ("DEA: GHB fact sheet", "https://www.dea.gov/factsheets/ghb-gamma-hydroxybutyric-acid"),
    ("DEA Get Smart About Drugs: What should you do during a drug overdose?", "https://www.getsmartaboutdrugs.gov/consequences/what-should-you-do-during-drug-overdose"),
    ("SAMHSA's National Helpline", "https://www.samhsa.gov/find-help/helplines/national-helpline"),
    ("Poison Control (poison.org)", "https://www.poison.org/"),
]

def build_overdose():
    src = "; ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in OD_SRC)
    body = f"""<div class="fam-strip" role="region" aria-label="Call for help now"><a class="btn danger fam-big" href="tel:911">Call 911 now</a>
<button class="btn ghost fam-exit" type="button" id="quick-exit" aria-label="Quick exit, leaves this site">Quick exit, leaves this site</button>
<span class="small fam-exit-note">Quick exit won't clear your browser history. A private window is safer.</span></div>
<p><strong>Say it's an overdose. Stay with them and do what the 911 dispatcher tells you.</strong></p>
<p>This is general first aid information, not medical training. Always follow the 911 dispatcher.</p>
<h1>What to do in an overdose</h1>
<section class="card mt" id="steps"><h2 class="mt0">What to do</h2>
<ol>
<li><strong>Check the scene is safe</strong> for you and them.</li>
<li><strong>Call <a href="tel:911">911</a></strong> and say it's an overdose.</li>
<li><strong>If they're breathing,</strong> roll them onto their side.</li>
<li><strong>If they're not breathing,</strong> start CPR as the 911 dispatcher directs, and use an AED if one is available.</li>
<li><strong>Naloxone (Narcan).</strong> If opioids might be involved and you have naloxone, use it as the package directs. Don't delay CPR to do it.</li>
<li><strong>Stay with them</strong> until help arrives.</li>
<li><strong>Tell the paramedics</strong> what they took, how much and when, if you know.</li>
</ol>
<details class="more"><summary>More info</summary>
<p>Keep them from getting too cold or too hot, and tell them help is on the way.</p>
<p><strong>Good Samaritan laws.</strong> The CDC says Good Samaritan laws are in place in most states to protect people who are overdosing, and anyone helping them, from criminal penalties. They vary by state. The DEA's Get Smart About Drugs says they generally cover minor offenses like simple possession, not selling or trafficking. Don't let worry stop you calling 911.</p>
</details></section>
<section class="card mt" id="signs"><h2 class="mt0">Signs of an overdose</h2>
<p>They don't need to have every sign. If you're worried, call <a href="tel:911">911</a>.</p>
<details class="more"><summary>More info</summary>
<h3>Opioids (like heroin, fentanyl, oxycodone or codeine)</h3>
<ul><li>Not responding</li><li>Breathing slowly, or only a few times a minute</li><li>Gasping or gurgling</li><li>Bluish or grayish skin</li></ul>
<h3>Alcohol</h3>
<ul><li>Confusion, or can't stay awake or be woken</li><li>Vomiting</li><li>Seizures</li><li>Slow or irregular breathing</li><li>Slow heart rate and clammy skin</li><li>Very low body temperature, bluish skin or paleness</li></ul>
<h3>Stimulants (like meth)</h3>
<ul><li>Agitation, anxiety or paranoia</li><li>Fast heart rate and high body temperature</li><li>Seizures (convulsions)</li><li>Signs of a stroke or heart attack</li></ul>
<h3>GHB</h3>
<ul><li>Unconsciousness</li><li>Seizures</li><li>Greatly slowed breathing and a slow heart rate</li><li>Vomiting</li></ul>
</details></section>
<section class="card mt" id="dont"><h2 class="mt0">What not to do</h2>
<ul><li>Don't leave them alone.</li><li>Don't assume they'll be fine sleeping it off.</li><li>Don't rely on cold showers, coffee or walking them around. They don't reverse an alcohol overdose and could make things worse.</li></ul></section>
<section class="card mt" id="after"><h2 class="mt0">Afterward</h2>
<p><strong>They still need medical care, even if they wake up.</strong> Naloxone's effects often wear off before the opioid's do.</p>
<details class="more"><summary>More info</summary>
<p>The CDC says that if you give naloxone, stay with them until emergency help arrives, or for at least four hours, to make sure their breathing returns to normal.</p>
<p>For questions about a possible poisoning or medicine mix-up when they're awake and well, call Poison Help at <a href="tel:18002221222">1-800-222-1222</a>. If they collapse, have a seizure, have trouble breathing or can't be woken, call 911.</p>
<p>For a crisis, including a substance use crisis, call or text <a href="tel:988">988</a>. For treatment referrals, call SAMHSA's National Helpline at <a href="tel:18006624357">1-800-662-4357</a>.</p>
<div class="btn-row"><a class="btn ghost" href="tel:18002221222">Poison Help 1-800-222-1222</a><a class="btn ghost" href="tel:988">Call 988</a><a class="btn ghost" href="tel:18006624357">SAMHSA 1-800-662-4357</a></div></details></section>
<section class="card mt" id="naloxone"><h2 class="mt0">Naloxone (Narcan) and first aid classes</h2>
<p>The FDA approved Narcan naloxone nasal spray for over-the-counter use, without a prescription. The CDC says naloxone is available over the counter in all 50 states, at places like pharmacies, convenience stores, grocery stores and gas stations.</p>
<details class="more"><summary>More info</summary>
<p>Naloxone only reverses opioid overdoses, but the CDC says it won't harm someone who is overdosing on other drugs.</p>
<p>A first aid or CPR class teaches you these skills hands-on. The American Red Cross runs classes across the US.</p>
<div class="btn-row"><a class="btn ghost" href="https://www.cdc.gov/stop-overdose/caring/naloxone.html" rel="noopener">CDC: naloxone</a><a class="btn ghost" href="https://www.redcross.org/take-a-class/cpr" rel="noopener">Red Cross CPR classes</a></div></details></section>
<p class="small"><strong>Sources:</strong> {src}. Last checked: 5 Nov 2026.</p>
<p class="small">HomeCircle is a free support app, not medical care, and isn't part of any service listed here.</p>
<script src="assets/quick-exit.js" defer></script>"""
    page("overdose.html", "help.html", "What to do in an overdose – HomeCircle", "Signs of overdose and what to do: call 911, CPR, naloxone (Narcan), Good Samaritan laws. US sources.", body)

def build_support():
    body = f"""<h1>HomeCircle Support</h1>
<p class="lede">Help with the HomeCircle website, and how to contact us.</p>
<div class="notice"><strong>In crisis or need help now?</strong> HomeCircle is not an emergency service. Call <a href="tel:911">911</a> in an emergency, or call or text <a href="tel:988">988</a>. Open <a href="support-now.html">I need support now</a>, or see <a href="help.html">more helplines</a>.</div>
<h2>Contact us</h2>
<div class="card"><p>Email: <a href="mailto:{L["supportEmail"]}">{L["supportEmail"]}</a></p><p>Please include your device and a short description of the issue. This email is not a crisis line.</p></div>
<h2 id="website">About this website</h2>
<h3>Do I need an account?</h3><p>No. The website has no accounts and no sign-in, and everything on it is free.</p>
<h3>Does the website collect my data?</h3><p>Not through the site itself. There are no forms, cookies, ads, trackers, analytics or third-party scripts or fonts, and nothing you save is sent to HomeCircle. Like any website, our web host, GitHub, automatically receives request information when you open a page, including your IP address and the page you asked for. See the <a href="{PRIVACY}">Privacy Policy</a> and <a href="{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a>, and our <a href="{DATA_REQUEST}">health data request page</a> if you'd like to ask what we hold or have it deleted.</p>
<h3>What does the website save, and where?</h3><p>Only what you choose to save: {SAVED_FEATURES}. It stays in this browser's local storage, on this device, and doesn't record any health condition. Changing the setting back or clearing this site's data in your browser removes it.</p>
<h2>Privacy and terms</h2><p>Read the <a href="{PRIVACY}">Privacy Policy</a>, <a href="{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a> and <a href="{TERMS}">Terms of Use</a>. {E(BROWSER_ONLY)}</p>"""
    page("support.html", "support.html", "Support – HomeCircle", "Get help with the HomeCircle website: contact, FAQs and crisis support.", body)


# ---------- meetings (links to official finders) ----------
def meetings_list_slot():
    """Same place as the AU page's #finder / #results block.

    Return any future US meeting-list markup from here so both sites keep the
    same section order: title, list (when there is one), kinds, official finders.
    Emit nothing visible until there is a US list. No heading, placeholder or
    coming-soon box.
    """
    return ""

def build_meetings():
    """A links-only Find a meeting page. Finder cards are listed A to Z."""
    finders = [
        (
            "Al-Anon and Alateen",
            "Official Al-Anon meeting search for families and friends affected by someone else's drinking. The groups listed may meet in person, as a hybrid, or electronically. A separate official search lists Alateen meetings.",
            [
                ("Open Al-Anon meeting search", "https://al-anon.org/al-anon-meetings/find-an-al-anon-meeting/"),
                ("Open Alateen meeting search", "https://al-anon.org/al-anon-meetings/find-an-alateen-meeting/"),
            ],
        ),
        (
            "Alcoholics Anonymous",
            "aa.org's Find A.A. page points you to local AA offices and their meeting lists, and to the Meeting Guide app, which lists in-person and online meetings.",
            [
                ("Open Find A.A.", "https://www.aa.org/find-aa"),
                ("Open Meeting Guide app", "https://www.aa.org/meeting-guide-app"),
            ],
        ),
        (
            "Gamblers Anonymous",
            "Official Gamblers Anonymous Find a Meeting page, with US in-person, virtual and telephone meetings.",
            [("Open GA meeting finder", "https://gamblersanonymous.org/find-a-meeting/")],
        ),
        (
            "Narcotics Anonymous",
            "Official Find NA page. NA meetings can be in-person or virtual. It points you to local NA websites and phonelines, and has a virtual meeting search.",
            [("Open Find NA", "https://na.org/meetingsearch/")],
        ),
        (
            "Online Intergroup of Alcoholics Anonymous",
            "Official Online Intergroup of Alcoholics Anonymous directory of online meetings worldwide, in video, telephone, email or chat formats.",
            [("Open Online Intergroup directory", "https://aa-intergroup.org/oiaa/")],
        ),
        (
            "Porn Addicts Anonymous",
            "Official Porn Addicts Anonymous meetings calendar, including Discord meetings.",
            [("Open PAA meetings calendar", "https://parec.org/meetings")],
        ),
        (
            "SMART Recovery USA",
            "Official SMART Recovery meeting finder for in-person and online meetings in the United States.",
            [("Open SMART Recovery meeting finder", "https://meetings.smartrecovery.org/")],
        ),
    ]
    cards = []
    for title, blurb, links in finders:
        btns = "".join(
            f'<a class="btn ghost" href="{E(url)}" rel="noopener">{E(label)}</a>'
            for label, url in links
        )
        cards.append(
            f'<div class="card"><h3 class="mt0">{E(title)}</h3><p>{E(blurb)}</p>'
            f'<div class="btn-row">{btns}</div></div>'
        )
    kinds = [
        ("In person", "A meeting you go to in a room, or sometimes outdoors."),
        ("Online (video)", "A meeting you join on a video call."),
        ("Phone or audio only", "A meeting you join by telephone, or online with the camera off."),
        ("Open", "Anyone can sit in and listen, including family and friends."),
        ("Closed", "For people who want to stop drinking or using."),
    ]
    kind_cards = "".join(
        f'<div class="card"><h3 class="mt0">{E(title)}</h3><p>{E(blurb)}</p></div>'
        for title, blurb in kinds
    )
    # Section order matches the AU meetings page, so a future list can slot in
    # on both sites: title and lede, list slot, kinds / about, official finders.
    body = f"""<h1>Find a meeting</h1>
<p class="lede">Official meeting finders from the groups themselves.</p>
<p>New here? <a href="start-here.html">Start here</a> is a plain-language note on what a first meeting is like. If you need someone this minute, <a href="support-now.html">I need support now</a> puts 911 and 988 first.</p>
<p>Meeting times change, so check with the group before you go. For any health concern, talk to your doctor. HomeCircle is support, not medical care.</p>
{meetings_list_slot()}
<h2 id="kinds">Kinds of meetings</h2>
<p>Meetings may be in person, online (including video), or by phone. Some are open and some are closed. Other groups may use these words with their own rules. Check each meeting's listing to see if it's open or closed, and how you can attend.</p>
<div class="grid g2">{kind_cards}</div>
<p class="small">You can also read more about kinds of meetings on AA's own site: <a href="https://www.aa.org/information-about-meetings" rel="noopener">What to Expect at an A.A. Meeting</a>, and <a href="https://www.aa.org/faq/can-i-attend-meeting-online-or-phone" rel="noopener">attending a meeting online or by phone</a>.</p>
<h2 id="finders">Official meeting finders</h2>
<p>These are listed A to Z. A link here is not a recommendation or a ranking.</p>
<p>HomeCircle is independent and isn't affiliated with or endorsed by any group listed here.</p>
<div class="grid g3">{"".join(cards)}</div>"""
    page(
        "meetings.html",
        "meetings.html",
        "Find a meeting – HomeCircle",
        "Official US meeting finders for AA, NA, GA, SMART Recovery, Al-Anon, Alateen and Porn Addicts Anonymous. HomeCircle is independent and isn't affiliated with these groups.",
        body,
    )


def build_legal():
    # Hale's US legal review (5 Nov 2026), Hale's hosting/privacy review (7 Nov 2026), Hale's PR #1 exact-head
    # review, and Hale's US static wording file (10 Nov 2026). The 28 Nov 2026 redraft of Privacy, the Consumer
    # Health Data Privacy Policy and the request page is DRAFT FOR HALE (us-legal-fixes branch); see
    # homecircle-plans/us-legal/hale-recheck-request.md. Terms are unchanged.
    updated = "28 November 2026"
    terms_updated = "10 November 2026"
    mail = f'<a href="mailto:{L["supportEmail"]}">{L["supportEmail"]}</a>'
    gh_statement = '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub\'s privacy statement</a>'
    page("privacy.html", "", "Privacy Policy – HomeCircle", "HomeCircle US privacy policy: what our web host logs, what your browser saves, email, and consumer health data.", f"""<h1>Privacy Policy</h1>
<p><strong>Privacy Policy.</strong> Last updated {updated}. HomeCircle is run by Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897. Contact: {mail}.</p>
<h2>What we collect</h2><p>The site itself has no accounts, forms, cookies, ads, trackers or analytics, so it doesn't send us anything about you. We don't sell personal data or use it for ads, and we share it only with the service providers named below. Two things can still involve information about you: the technical records our web host receives when you visit, and any email you send us. Both are explained below.</p>
<h2>What your browser saves</h2><p>One feature saves a choice in this browser's local storage, on this device only: {E(SAVED_FEATURES)}. It's a single on/off choice and doesn't record any health condition. We can't see it. To delete it, change the setting back or clear this site's data in your browser. In most browsers, closing a private browsing window also removes it.</p>
<h2 id="host">Our web host</h2><p>The site is hosted on GitHub Pages, run by GitHub (part of Microsoft). When you open a page, your browser automatically sends GitHub request information, including your IP address, device and browser information, and the page and time requested. GitHub stores visitor IP addresses for security. GitHub also describes other uses of website-usage information, which it decides under {gh_statement}. We don't routinely see individual visitor logs, we don't keep our own visitor-log database, and we don't sell visitor information. GitHub hasn't published how long it keeps these records for GitHub Pages. Because this is a recovery website, a visit itself may say something about your health. Private browsing stops your browser keeping a history of the visit, but it doesn't stop GitHub receiving request information.</p>
<h2>If you email us</h2><p>We get your email address, what you write and standard email details such as the date. Our email is forwarded through ImprovMX to Gmail (Google). We use it only to reply to you and to handle any privacy request. We delete support emails within 90 days after our last reply, unless you ask us to keep the conversation open or the law requires us to keep it. Please don't send health details you'd rather keep private.</p>
<h2 id="health">Consumer health data</h2><p>See our <a href="{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a>. To ask what we hold, to delete it, or to appeal a decision, see <a href="{DATA_REQUEST}">How to make a health data request</a>.</p>
<h2>Adults only</h2><p>HomeCircle is for people 18 and over. We don't knowingly collect information from children under 13 (or anyone under 18).</p>
<h2>Changes</h2><p>We'll post any changes here with a new date.</p>""")
    page("terms.html", "", "Terms of Use – HomeCircle", "HomeCircle US terms of use.", f"""<h1>Terms of Use</h1>
<p><strong>Terms of Use.</strong> Last updated {terms_updated}. These terms are between you and Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897, who runs HomeCircle. Contact: {mail} (not a crisis line).</p>
<h2>18+ only</h2><p>You must be 18 or older to use HomeCircle.</p>
<h2>Support, not medical care</h2><p>HomeCircle is general wellness and peer-support information. It is not a medical device, not medical advice, diagnosis or treatment, and not an emergency or crisis service. In an emergency call <a href="tel:911">911</a>. For crisis support call or text <a href="tel:988">988</a>.</p>
<h2>Not affiliated</h2><p>HomeCircle is independent and isn't affiliated with or endorsed by Alcoholics Anonymous, Narcotics Anonymous, Gamblers Anonymous, Al-Anon, Nar-Anon or Porn Addicts Anonymous. Their names belong to them. Links go to their own sites, which we don't control.</p>
<h2>Free, as is</h2><p>HomeCircle is free. We try to keep it accurate and working, but we provide it "as is". We can't promise it will always be available, error-free, or that helpline details won't change. Check the service's own site.</p>
<h2>Our liability</h2><p>To the extent the law allows, we are not liable for indirect or consequential loss from using the site. Nothing in these terms limits liability that can't legally be limited, such as for gross negligence, willful misconduct, or death or personal injury caused by negligence. Nothing in these terms takes away rights you have under the consumer laws where you live.</p>
<h2>Law and disputes</h2><p>These terms are governed by the laws of Queensland, Australia. You may also be able to bring a claim in the courts where you live. There is no arbitration and no class-action waiver. Please email us first so we can try to sort it out.</p>
<h2>Changes</h2><p>We may update these terms and will post the new date here.</p>""")
    # Washington RCW 19.373.020 (policy contents) and .040 (rights, requests, appeals). DRAFT FOR HALE, 28 Nov 2026.
    page(HEALTH_PRIVACY, "", "Consumer Health Data Privacy Policy – HomeCircle", "HomeCircle's Consumer Health Data Privacy Policy for the US: what may be collected and why, sources, who it's shared with, your rights and how to use them, and appeals.", f"""<h1>Consumer Health Data Privacy Policy</h1>
<p><strong>Consumer Health Data Privacy Policy.</strong> Last updated {updated}. This policy covers consumer health data under Washington's My Health My Data Act and similar laws in Nevada, Connecticut and other states. HomeCircle is run by Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897. Contact: {mail} (not a crisis line).</p>
<h2 id="summary">In short</h2>
<p>The site has no accounts, forms, cookies, ads, trackers or analytics, and nothing you save on the site is sent to us. Two things can still involve information that may say something about your health: the technical records our web host receives when you open a page, and any email you choose to send us. We don't sell consumer health data and we don't use it for ads.</p>
<h2 id="categories">What may be collected, and why</h2>
<ul>
<li><strong>Visit records (collected by our web host).</strong> Your IP address, device and browser information, the page or file you asked for, the date and time, and the page that linked you here if your browser sends it. Because this is a recovery website, the page you visit (for example, a page about alcohol, drugs, gambling or overdose) could suggest something about your health. Purpose: to deliver the page to you and to keep the site secure. We don't use these records for anything else. GitHub also describes other uses of website-usage information under {gh_statement}, which GitHub, not HomeCircle, controls. We don't routinely see individual visitor logs and we don't keep our own visitor-log database. GitHub hasn't published how long it keeps these records for GitHub Pages.</li>
<li><strong>Emails you send us.</strong> Your email address, your name if you include it, what you write (including any health information you choose to share) and standard email details such as the date. Purpose: to reply to you and to handle any request you make under this policy. We delete support emails within 90 days after our last reply, unless you ask us to keep the conversation open or the law requires us to keep it. For each request under this policy we keep a short record (the date, the type of request and what we did, without your health details) for 24 months, so we can show we handled it.</li>
</ul>
<p>The "hide breath holds" setting stays in your browser on your device. It doesn't record any health condition, and we never receive it.</p>
<p>We don't collect any other consumer health data. If we ever want to collect a new category of consumer health data, or use it for a new purpose, we'll update this policy first and ask for your consent before we do.</p>
<h2 id="sources">Where it comes from</h2>
<ul>
<li>Visit records: automatically from your browser when it requests a page from our web host.</li>
<li>Emails: from you, when you choose to write to us.</li>
</ul>
<p>We don't buy or receive consumer health data from anyone else.</p>
<h2 id="sharing">Who it's shared with</h2>
<p>We don't have any affiliates. The categories of consumer health data that are shared, and the third parties that receive them, are:</p>
<ul>
<li><strong>Web hosting and security provider:</strong> GitHub, Inc. (part of Microsoft) receives visit records, because your browser requests every page from GitHub. Contact: <a href="https://support.github.com/contact/privacy" rel="noopener">GitHub privacy contact form</a>.</li>
<li><strong>Email forwarding provider:</strong> ImprovMX receives emails you send to our address and forwards them to our inbox. Contact: <a href="https://improvmx.com/contact/" rel="noopener">ImprovMX contact page</a>.</li>
<li><strong>Email provider:</strong> Google (Gmail) stores the emails you send us and our replies. Contact: <a href="https://support.google.com/policies/contact/general_privacy_form" rel="noopener">Google privacy contact form</a>.</li>
</ul>
<p>We would disclose consumer health data to anyone else only if the law requires it. We never sell it and never use it for ads.</p>
<h2 id="rights">Your rights</h2>
<p>You can ask us to:</p>
<ul>
<li>confirm whether we collect, share or sell consumer health data about you;</li>
<li>give you a copy of it, with a list of everyone we have shared it with and how to contact them;</li>
<li>delete it. We'll delete it from our records, including our email account and its deleted items, and tell ImprovMX, Google and GitHub about your request. We can't see or delete GitHub's visit records ourselves, so we'll pass your request to GitHub and tell you what we sent;</li>
<li>withdraw any consent you've given us.</li>
</ul>
<p>Requests are free, up to twice in any 12 months. You don't need an account.</p>
<h2 id="how">How to use your rights</h2>
<p>Email {mail} from the email address your request is about, and say what you'd like us to do. Our <a href="{DATA_REQUEST}">health data request page</a> has ready-made links and explains what to include. If we can't confirm the request is from you, we'll tell you why and may ask for a little more information. We won't ask for more than we need, and we'll use it only to check your request.</p>
<p>We'll reply within 45 days. If we need more time, we may take 45 more days once, and we'll tell you why within the first 45 days.</p>
<h2 id="appeals">Appeals</h2>
<p>If we refuse your request, you can appeal by replying to our answer with the word "Appeal", or by emailing {mail} with "Appeal" in the subject. We'll respond in writing within 45 days and explain what we did and why. If we deny your appeal, you can contact your state attorney general. For Washington: <a href="https://www.atg.wa.gov/file-complaint" rel="noopener">https://www.atg.wa.gov/file-complaint</a>.</p>
<h2>Adults only</h2>
<p>HomeCircle is for adults 18 and over and isn't directed to children.</p>
<h2>Changes</h2>
<p>We'll post any changes here with a new date.</p>""")
    # How to make a request (RCW 19.373.040(1)(d)-(h)). Email only: the US site has no forms or server. DRAFT FOR HALE.
    def req(subject, label):
        from urllib.parse import quote
        return f'<a class="btn ghost" href="mailto:{L["supportEmail"]}?subject={quote(subject)}">{E(label)}</a>'
    page(DATA_REQUEST, "", "Health data requests and appeals – HomeCircle", "How to ask HomeCircle what consumer health data it holds about you, ask for it to be deleted, withdraw consent, or appeal a decision.", f"""<h1>Health data requests and appeals</h1>
<p class="lede">How to ask what consumer health data we hold about you, have it deleted, withdraw consent, or appeal our decision. Last updated {updated}.</p>
<p>The site has no forms, so requests are made by email to {mail}. You don't need an account, and requests are free, up to twice in any 12 months. Read what we may hold in our <a href="{HEALTH_PRIVACY}">Consumer Health Data Privacy Policy</a>.</p>
<h2 id="send">1. Send your request</h2>
<p>Each button opens a new email to us with the subject filled in.</p>
<div class="btn-row">{req("Health data request: confirm and copy", "Ask what you hold and for a copy")}{req("Health data request: delete", "Ask you to delete it")}{req("Health data request: withdraw consent", "Withdraw my consent")}</div>
<p>If the buttons don't open your email app, email {mail} yourself and put "Health data request" in the subject.</p>
<h2 id="include">2. What to include</h2>
<ul>
<li>What you'd like us to do (confirm, copy, delete or withdraw consent).</li>
<li>Send it from the email address you used to write to us, if your request is about an email.</li>
<li>If your request is about GitHub's visit records, the approximate dates you visited. You can include your IP address if you know it, but you don't have to. We can't see those records ourselves, so we'll pass your request to GitHub and tell you what we sent.</li>
</ul>
<p>Please don't send ID documents, health details or anything else we don't need.</p>
<h2 id="next">3. What happens next</h2>
<ul>
<li>We'll check the request comes from you, usually by replying to the email address it came from. If we can't confirm it, we'll tell you why and may ask for a little more information.</li>
<li>We'll reply within 45 days. If we need more time, we may take 45 more days once, and we'll tell you why within the first 45 days.</li>
<li>If you ask us to delete, we'll delete what we hold and tell ImprovMX, Google and GitHub about your request.</li>
</ul>
<h2 id="appeal">4. Appeal a decision</h2>
<p>If we refuse your request, reply to our answer with the word "Appeal", or use the button below. We'll respond in writing within 45 days and explain what we did and why. If we deny your appeal, you can contact your state attorney general. For Washington: <a href="https://www.atg.wa.gov/file-complaint" rel="noopener">https://www.atg.wa.gov/file-complaint</a>.</p>
<div class="btn-row">{req("Appeal: health data request", "Appeal a decision")}</div>
<p class="small">This email is not a crisis line.</p>""")

def action_row(btns):
    return "".join(
        f'<a class="btn ghost" href="{E(href)}"{" rel=\"noopener\"" if href.startswith("http") else ""}>{E(label)}</a>'
        for href, label in btns
    )

def build_support_now():
    """Crisis lines first, then a static grounding/breath block, then the meetings finder.

    911 and 988 are in the first bytes of <main>, before the h1 and before any exercise.
    Numbers are plain tel:/sms: links, not inside <details>. The slow out-breath is the
    default and has no hold. Box and 4-7-8 stay in the existing circle; site.js hides
    those options when hideHolds is set. Nothing new is written to localStorage.
    """
    ground = ITEMS["guide-54321"]
    slow = ITEMS["breath-46"]
    ground_steps = "".join(f"<li><strong>{E(s['title'])}.</strong> {E(s['cue'])}</li>" for s in ground["steps"])
    breath_steps = "".join(f"<li><strong>{E(s['title'])}.</strong> {E(s['cue'])}</li>" for s in slow["steps"])
    # 988 and SAMHSA are already in the top block. The cards are the other lines on the site.
    others = [US_LINES[i] for i in (1, 3, 4, 5)]
    cards = []
    for name, one, btns, _info, url in others:
        extra = ""
        if name.startswith("National Domestic"):
            extra = "<p class=\"small\">If someone may check your phone or browser, their site has its own quick-exit button.</p>"
        cards.append(
            f'<div class="card"><h3>{E(name)}</h3><p class="one">{E(one)}</p>'
            f'<div class="btn-row">{action_row(btns)}</div>{extra}'
            f'<p class="small"><a href="{E(url)}" rel="noopener">{E(domain_of(url))}</a></p></div>'
        )
    body = f"""<div id="now" class="btn-row">
<a class="btn danger" href="tel:911" aria-label="Call 911, emergency">Call 911</a>
<a class="btn" href="tel:988" aria-label="Call 988, Suicide and Crisis Lifeline">Call 988</a>
<a class="btn ghost" href="sms:988" aria-label="Text 988, Suicide and Crisis Lifeline">Text 988</a>
<a class="btn ghost" href="tel:18006624357" aria-label="Call SAMHSA's National Helpline, 1-800-662-4357">Call SAMHSA 1-800-662-4357</a>
</div>
<p><strong>911</strong> is for emergencies: police, fire, or ambulance. <strong>988</strong> is the Suicide &amp; Crisis Lifeline. Call or text 988 any time, day or night. You don't have to be suicidal to reach out. You can also <a href="https://988lifeline.org/chat/" rel="noopener">chat with 988 online</a>. <strong>SAMHSA's National Helpline</strong> is <a href="tel:18006624357">1-800-662-4357</a> (TTY <a href="tel:18004874889">1-800-487-4889</a>), free and confidential, 24/7, for treatment referral and information in English and Spanish. It doesn't provide counseling.</p>
<p>If someone might be overdosing, call <a href="tel:911">911</a> first. Then see <a href="overdose.html">what to do in an overdose</a>.</p>
<h1>I need support now</h1>
<p class="lede">You can use the lines above right now. The other lines on this site are next, then a short grounding exercise you can do here. Nothing you notice is saved, and you don't need an account.</p>
<h2>Other lines</h2>
<p>These are the other lines from the Help page. The number is on the button. You don't have to open anything else to reach them.</p>
<div class="grid g2">{"".join(cards)}</div>
<p class="small"><a href="help.html">More detail on the Help page</a>, including lines for family and friends. Hours and numbers can change, so check the service's own website. Checked 4 November 2026.</p>
<section id="ground" aria-labelledby="ground-h">
<h2 id="ground-h">A minute on the ground</h2>
<p>{E(web(ground["paragraphs"][0]))}</p>
<p>{E(web(ground["paragraphs"][1]))}</p>
<div class="note">{E(L["trauma"])}</div>
<ol class="steps-list">{ground_steps}</ol>
<p>This list stays on the page after it loads. It doesn't ask you to sign in, and it doesn't save what you name.</p>
<p><a href="{item_href("guide-54321")}">5-4-3-2-1 grounding in the library</a>, if you want the same steps with pictures.</p>
</section>
<section id="breathe" aria-labelledby="breathe-h">
<h2 id="breathe-h">A slow breath, if you want one</h2>
<div class="note"><strong>Before you start.</strong> {E(L["beforeYouStart"])}</div>
<div class="notice"><strong>Breath holds.</strong> {E(L["breathHold"])} The slow out-breath has no hold. Skip this if focusing on your breath doesn't feel right.</div>
<p>{E(web(slow["paragraphs"][0]))} {E(web(slow["paragraphs"][1]))}</p>
<ol class="steps-list">{breath_steps}</ol>
<p>Repeat a few times, or stop and breathe normally. These two counts are not a treatment.</p>
<h3>Follow the circle</h3>
<p>The circle is optional. The counts above already work if the circle doesn't. Press Start to follow it, and Stop or Esc to end. The slow out-breath is selected to begin with. Box breathing and 4-7-8 include a hold, so they drop out of the list when breath holds are hidden in this browser.</p>
{breath_widget(["breath-46", "breath-box", "breath-478"], "", "breath-46")}
<p class="note small" data-holds-hidden-note hidden>Breath holds are hidden in this browser, so box breathing and 4-7-8 are left out of the circle. The slow out-breath has no hold. You can change this with the setting below.</p>
{holds_toggle("")}
</section>
<section id="meeting" aria-labelledby="meeting-h">
<h2 id="meeting-h">A meeting, when you want one</h2>
<p>Walking in a few minutes late is completely fine. You can just sit and listen. You don't have to speak.</p>
<p>HomeCircle does not host meetings. <a href="meetings.html">Find a meeting</a> links straight to each group's own official finder. A link there is not a recommendation or a ranking.</p>
<p><a class="btn" href="meetings.html">Find a meeting</a></p>
<p>New to this? <a href="start-here.html">Start here</a> is a longer, calmer note on a first meeting.</p>
<p class="small">{E(L["notAffiliated"])} HomeCircle isn't affiliated with or endorsed by SMART Recovery, or by any other group linked from Find a meeting.</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])}</p>
</section>"""
    page("support-now.html", "support-now.html", "I need support now – HomeCircle",
         "911, 988, SAMHSA's National Helpline, and other US lines, then a short grounding exercise and a link to official meeting finders. Free, no account.",
         body)

def build_start_here():
    """A first-visit path in HomeCircle's own words. No fellowship literature, no stored notes."""
    weeks = [
        ("Week 1", "Show up once", "One meeting.",
         "Open Find a meeting and pick a time you can reach. You can listen the whole time. A few minutes late is fine. You can leave when you need to."),
        ("Week 2", "One steady thing", "One ordinary repeat.",
         "Choose one small thing to come back to on most days: a meal you sit down for, a bedtime, a short walk, or a message to someone you trust. If you want to remember it, use paper. This page does not save it. Missing a day is not a failure. The next day is a new try."),
        ("Week 3", "Listen, or say a little", "A second visit, only if you want one.",
         "You can return to the same meeting or try a different one. You still don't have to speak. If you say your first name, or that you are new, that is plenty."),
        ("Week 4", "One thing to return to", "What you might use again.",
         "Notice what helped even slightly: a meeting, a person, or a quiet practice on this site, such as the slow out-breath. Plan to use that once in the week ahead. That is the whole task."),
    ]
    week_cards = "".join(
        f'<div class="card"><p class="num">{E(label)}</p><h3>{E(title)}</h3><p><strong>Focus:</strong> {E(focus)}</p><p>{E(prompt)}</p></div>'
        for label, title, focus, prompt in weeks
    )
    body = f"""<div id="now" class="btn-row">
<a class="btn danger" href="tel:911" aria-label="Call 911, emergency">Call 911</a>
<a class="btn" href="tel:988" aria-label="Call 988, Suicide and Crisis Lifeline">Call 988</a>
<a class="btn ghost" href="sms:988" aria-label="Text 988, Suicide and Crisis Lifeline">Text 988</a>
</div>
<div class="notice" id="safety"><strong>Do not stop heavy drinking, or sedatives such as benzodiazepines (benzos), suddenly without a doctor.</strong> Stopping either one all at once can be dangerous. Talk with a doctor before you cut down or stop. This page can't tell you how to do that, and it won't give a day-by-day timeline. For treatment referrals, call <a href="tel:18006624357">SAMHSA's National Helpline, 1-800-662-4357</a>. If this is an emergency, call <a href="tel:911">911</a>. If you are in crisis, call or text <a href="tel:988">988</a>. If this note doesn't apply to you, you can keep reading.</div>
<h1>Start here</h1>
<p class="lede">If this is your first visit, you can go slowly. This page is a plain path: what a first meeting is like, where to find one, and an optional four-week outline. It is free. There is no account. Nothing you decide here is stored in this browser.</p>
{doors("#start-path", "Stay on this page and follow the numbered path below.", "families.html", "If you are worried about a partner, family member or friend. Safety lines come first, then a calm conversation.")}
<h2 id="start-path-h">A numbered path</h2>
<ol class="start-path" id="start-path">
<li><h3>Safety first</h3><p>If you are in danger, call <a href="tel:911">911</a>. If you are in crisis, call or text <a href="tel:988">988</a>. Read the <a href="#safety">safety note</a> before you change how much you drink or use. {WITHDRAWAL}</p></li>
<li><h3>A calm tool</h3><p>Try the <a href="{item_href("breath-46")}">slow out-breath</a>. It has no breath hold. Or use <a href="support-now.html#ground">a minute on the ground</a>.</p></li>
<li><h3>A first meeting</h3><p>Read <a href="#first-meeting">what to expect</a>. You can sit and listen. You don't have to speak. A few minutes late is fine.</p></li>
<li><h3>Official meeting finders</h3><p><a href="meetings.html">Find a meeting</a> opens each group's own official finder. HomeCircle does not host the meeting.</p></li>
<li><h3>Family and supporters</h3><p>If this is for someone else, or you want a page to share with them, open <a href="families.html">Family and supporters</a>.</p></li>
</ol>
<p class="note">{TRUST}</p>
<p>For after work, a party, or a holiday, see <a href="hard-moments.html">Hard moments</a>.</p>
<div class="btn-row"><a class="btn" href="meetings.html">Find a meeting</a><a class="btn ghost" href="support-now.html">I need support now</a></div>
<p>Walking in a few minutes late is completely fine. You can just sit and listen. You don't have to speak.</p>
<h2>You don't have to have it figured out</h2>
<p>You can read this and leave. You can open one link. You don't have to tell your story, make a promise, or decide today what comes next. HomeCircle is a website of guides and links to other groups. It is support, not medical care, and it is not a crisis service.</p>
<p>If you need a person right now, open <a href="support-now.html">I need support now</a>. 911 and 988 are at the top of that page, before any exercise.</p>
<section id="first-meeting" aria-labelledby="first-meeting-h">
<h2 id="first-meeting-h">What to expect at a first meeting</h2>
<p>Meetings are run by the groups themselves. HomeCircle does not host them, and no one from HomeCircle will be there to introduce you. The notes below are HomeCircle's own words, for someone who is unsure. They are not a script from any group. Each group sets its own format. Check that group's listing. Meeting times change.</p>
<ul>
<li><strong>You don't have to speak.</strong> Sitting and listening is a full way to be there.</li>
<li><strong>You can just listen.</strong> You don't have to share a story.</li>
<li><strong>Listening is free.</strong> You don't pay HomeCircle, and you don't need an account. You don't have to pay to sit and listen. Check the listing for anything that group wants you to know.</li>
<li><strong>A few minutes late is okay.</strong> Leaving when you need to is okay too.</li>
<li><strong>The listing says how you join.</strong> Some meetings are in a room, some are online, and some are by phone. Some welcome anyone who wants to listen, including family and friends. Some are only for people who want to stop.</li>
</ul>
<p>HomeCircle is an independent directory. A link is not a recommendation or a ranking. <a href="meetings.html">Find a meeting</a> opens each group's own official finder.</p>
<p><a class="btn" href="meetings.html">Find a meeting</a></p>
<div class="card mt"><h3 class="mt0">Keep your details private</h3><p>{E(L["privateDetails"])}</p></div>
</section>
<section id="first-30-days" aria-labelledby="first-30-h">
<h2 id="first-30-h">First 30 days, if you want a loose outline</h2>
<p>Optional. Four weeks of simple prompts, in HomeCircle's own words. This is not a program you join, not a worksheet from any fellowship, and not medical advice. Nothing here is saved. There is no account, no streak, and nothing to tick. Skip a week, repeat a week, or ignore this section.</p>
<p>These are weekly prompts, not a day-by-day plan. They don't describe what your body will do, and they don't promise how you will feel.</p>
<div class="twelve">{week_cards}</div>
<p>If a week goes badly, you can start that week again. If the safety note at the top applies to you, it still applies in every week. If you are in danger, call <a href="tel:911">911</a>. If you need to talk, call or text <a href="tel:988">988</a>.</p>
<p><a class="btn" href="meetings.html">Find a meeting</a> <a class="btn ghost" href="support-now.html">I need support now</a></p>
</section>
<h2>What HomeCircle is, and isn't</h2>
<p>{E(L["gpLine"])} {E(L["notMedicalDevice"])} In an emergency call <a href="tel:911">911</a>. For crisis support call or text <a href="tel:988">988</a>.</p>
<p>{E(L["notAffiliated"])} HomeCircle isn't affiliated with or endorsed by SMART Recovery, or by any other group linked from <a href="meetings.html">Find a meeting</a>. HomeCircle does not host meetings.</p>
<p>The only choice this website can keep in the browser is the optional "hide breath holds" setting, on pages that include that switch. This page doesn't add a journal, a list of labels, or a health record.</p>
<div class="btn-row"><a class="btn ghost" href="library.html">Library</a><a class="btn ghost" href="meditations.html">Breathing</a><a class="btn ghost" href="help.html">Helplines</a><a class="btn ghost" href="families.html">Family and supporters</a><a class="btn ghost" href="hard-moments.html">Hard moments</a><a class="btn ghost" href="support.html">Website help</a></div>"""
    page("start-here.html", "start-here.html", "Start here – HomeCircle",
         "A plain-language first visit: what a first meeting is like, a link to official US meeting finders, and an optional four-week outline. Free, no account. HomeCircle does not host meetings.",
         body)

def build_families():
    """US family page. Danger and family-violence lines come before any conversation tips."""
    body = f"""<h1>Family and supporters</h1>
<p class="lede">If someone you care about is drinking, using drugs, or gambling, you can use this page. It is support, not medical care. It is not a promise that a talk will go well.</p>
<section id="danger" aria-labelledby="danger-h">
<h2 id="danger-h">If someone is in danger right now</h2>
<p>These lines come first. Read them before any conversation or boundary tips on this page.</p>
<div class="btn-row">
<a class="btn danger" href="tel:911">Call 911</a>
<a class="btn" href="tel:18007997233">Call 1-800-799-7233</a>
<a class="btn ghost" href="sms:88788&amp;body=START">Text START to 88788</a>
<a class="btn" href="tel:988">Call 988</a>
<a class="btn ghost" href="sms:988">Text 988</a>
<a class="btn ghost" href="tel:18006624357">Call SAMHSA 1-800-662-4357</a>
</div>
<ul>
<li><strong>911</strong> is for emergencies: police, fire, or ambulance. If a life is in danger, call <a href="tel:911">911</a>.</li>
<li><strong>National Domestic Violence Hotline</strong>: call <a href="tel:18007997233">1-800-799-7233</a> or text START to <a href="sms:88788&amp;body=START">88788</a>. Free and confidential. If you are in immediate danger, call 911. Their own site is <a href="https://www.thehotline.org/" rel="noopener">thehotline.org</a>.</li>
<li><strong>988</strong> is the Suicide &amp; Crisis Lifeline. Call or text <a href="tel:988">988</a> any time.</li>
<li><strong>SAMHSA's National Helpline</strong> is <a href="tel:18006624357">1-800-662-4357</a>, for treatment referral and information. <a href="https://www.samhsa.gov/find-help/helplines/national-helpline" rel="noopener">samhsa.gov</a></li>
<li><strong>Al-Anon</strong> is for people worried about someone else's drinking. Official site: <a href="https://al-anon.org/" rel="noopener">al-anon.org</a>.</li>
<li><strong>Nar-Anon</strong> is for family and friends affected by someone else's drug use. Official site: <a href="https://nar-anon.org/" rel="noopener">nar-anon.org</a>.</li>
</ul>
<div class="notice"><strong>Don't confront someone while they are intoxicated or if you feel unsafe.</strong> Leave, call 911 if you need to, and talk when you are both safer and they are sober.</div>
</section>
<p class="note">{TRUST}</p>
<h2>Starting a calm conversation</h2>
<p>Pick a time when you are both sober, not in a rush, and not in front of other people if that would shame them. If you feel unsafe, skip this section and use the lines above.</p>
<p>Say one thing you saw, and how it landed for you. Two sentences is enough. "I was scared when you did not come home last night" is clearer than a list of everything they have ever done.</p>
<p>Ask one question, then leave a pause. "Do you want to tell me how this feels for you?" You can offer one next step: a helpline, <a href="meetings.html">a meeting finder</a>, or sitting with them while they call. You cannot take the step for them.</p>
<p>If they get angry or go quiet, you can pause the talk. "I care about you. We can leave this here for today."</p>
<h2>Setting a boundary</h2>
<p>A boundary is what you will do. It is not a rule you invent for them. You might say, in your own words:</p>
<ul>
<li>"I will not lend money that might go to alcohol, drugs, or gambling."</li>
<li>"I will not get in the car if you have been drinking or using."</li>
<li>"I will leave the room if there is shouting."</li>
</ul>
<p>Say it once, when you are safe. You do not have to debate it. A boundary you do not keep turns into a suggestion. You are allowed to protect your sleep, your money, and anyone in your care.</p>
<h2>Looking after yourself</h2>
<p>You did not cause this, and you cannot fix it by being perfect. Eat, sleep, and talk to someone who is not in the middle of it: a friend, an Al-Anon meeting, or a helpline on this page.</p>
<p>If you feel in danger, leave and call <a href="tel:911">911</a>. Your safety comes before the conversation. It is okay to take a day where you do not carry this. That is not giving up on them.</p>
<p>For the person themselves, <a href="hard-moments.html">Hard moments</a> is a short guide to after work, a party, or a holiday. <a href="start-here.html">Start here</a> is the numbered path for a first meeting.</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])} {E(L["notAffiliated"])}</p>"""
    page("families.html", "", "Family and supporters – HomeCircle",
         "For family and friends in the United States: 911, the National Domestic Violence Hotline, 988, SAMHSA, Al-Anon and Nar-Anon, then notes on a calm conversation, boundaries, and looking after yourself.",
         body)

def build_hard_moments():
    """US situational guide. Any mention of cutting back or stopping sits with the withdrawal warning."""
    body = f"""<h1>Hard moments</h1>
<p class="lede">Some parts of a week are louder than others. This page is for three of them: after work, a social event, and a holiday. It is a practical note, not a lecture, and not medical advice.</p>
<div class="notice" id="safety"><strong>If you are thinking about cutting back or stopping, talk with a doctor first.</strong> {WITHDRAWAL} This page can't tell you how to do that, and it won't give a day-by-day timeline. For treatment referrals, call <a href="tel:18006624357">SAMHSA's National Helpline, 1-800-662-4357</a>. If this is an emergency, call <a href="tel:911">911</a>. If you are in crisis, call or text <a href="tel:988">988</a>.</div>
<p class="note">{TRUST}</p>
<div class="btn-row">
<a class="btn danger" href="tel:911">Call 911</a>
<a class="btn" href="tel:988">Call 988</a>
<a class="btn ghost" href="sms:988">Text 988</a>
<a class="btn ghost" href="tel:18006624357">SAMHSA 1-800-662-4357</a>
</div>
<h2>After work</h2>
<p>The hour after work is a common rough patch. You are tired, and the usual place on the way home is right there. Before you leave, pick the first thing you will do when you get in: a shower, a meal you actually sit down for, a call to someone steady, or the <a href="{item_href("breath-46")}">slow out-breath</a> on this site.</p>
<p>If the urge shows up in the car or on the bus, you can pull over or step off, text one person, or call <a href="tel:988">988</a>. You do not have to sort out the whole night. The next hour is enough.</p>
<h2>Social events and parties</h2>
<p>You can go to a party and leave when you want. Eat before you arrive. Stand where you can reach the door. If you want something in your hand, choose a drink that is not alcohol. If someone presses you, "Not tonight" is a complete answer. You do not owe a story.</p>
<p>If the room gets loud, step outside and breathe out slowly once. Then you can go back in, or you can go home. The <a href="support-now.html#ground">grounding exercise</a> on the support page works in a hallway.</p>
<h2>Holidays</h2>
<p>A holiday can put family, money, and old habits in the same room. You can skip one gathering. You can leave early. You can tell one person the hour that is usually hardest and ask them to expect a text.</p>
<p>If the day goes badly, the next morning is still a new day. You do not have to explain your whole history at the table. If you are there for someone else, <a href="families.html">Family and supporters</a> keeps the danger lines at the top.</p>
<p>When you want a meeting, <a href="meetings.html">Find a meeting</a> opens each group's own official finder. HomeCircle does not host meetings. <a href="start-here.html">Start here</a> is the longer first-visit path.</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])} {E(L["notAffiliated"])}</p>"""
    page("hard-moments.html", "", "Hard moments – HomeCircle",
         "A practical United States guide for after-work urges, social events, and holidays, with 911, 988, and SAMHSA. Not medical advice.",
         body)

# ---------- sitemap and robots ----------
def build_sitemap():
    urls = "".join(f"  <url><loc>{canonical(p)}</loc></url>\n" for p in sorted(BUILT))
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")


# ---------- before you drive ----------
DRIVE = json.loads((ROOT / "before-you-drive.json").read_text())
DRIVE_AFFIL = "These are independent official pages. HomeCircle is not affiliated with them."

def drive_figures():
    cards = []
    for fig in DRIVE["figures"]:
        words = "".join(f"<p>{E(w)}</p>" for w in fig["wording"])
        note = f'<p class="small">{E(fig["note"])}</p>' if fig.get("note") else ""
        period = f'<p class="small">{E("Period: " + fig["period"])}</p>' if fig.get("period") else ""
        cards.append(
            f'<div class="card" id="{E(fig["id"])}"><h3 class="mt0">{E(fig["title"])}</h3>{words}{note}{period}'
            f'<p class="small">{E("Source: " + fig["source"])} <a href="{E(fig["url"])}" rel="noopener">Open the official page</a>. '
            f'{E("Checked " + fig["checkedOn"] + ".")}</p></div>'
        )
    return '<div class="grid g2">' + "".join(cards) + "</div>"

def build_drive():
    body = f"""<div id="now" class="btn-row"><a class="btn danger" href="tel:911">Call 911</a><a class="btn" href="tel:988">Call 988</a><a class="btn ghost" href="sms:988">Text 988</a></div>
<p>Call 911 in an emergency. Call or text 988 for crisis or emotional distress, including a substance use crisis. 988 is not for road emergencies.</p>
<h1>Before you drive</h1>
<p class="lede">If you're not sure you're okay to drive, pause and use another way home. Feeling fine is not the same as being safe to drive.</p>
<div class="card sage" id="alternatives"><h2 class="mt0">Other ways home</h2>
<p>If you're not sure, you don't have to drive.</p>
<ul>
<li>Call someone you trust to drive you.</li>
<li>Book a taxi or rideshare.</li>
<li>Take public transit.</li>
<li>Wait until you're sure, or don't drive today.</li>
</ul></div>
<h2>What alcohol and drugs can do</h2>
<ul>
<li>Slow your reactions.</li>
<li>Affect your vision.</li>
<li>Make it harder to judge distance and speed.</li>
<li>Make you feel more sure of yourself than you should.</li>
</ul>
<p>Some prescription and over-the-counter medicines can affect driving. Ask your doctor or pharmacist if you're unsure.</p>
<p class="small">Source: NHTSA, <a href="https://www.nhtsa.gov/risky-driving/drug-impaired-driving" rel="noopener">Drug-Impaired Driving</a>. Checked 12 November 2026. {DRIVE_AFFIL}</p>
<h2>The figures</h2>
<p>These figures come from the official sources linked below. They were checked 12 November 2026.</p>
{drive_figures()}
<p>People often think they're fine after several drinks, but failing to recognize impairment is often a symptom of impairment.</p>
<p>It is illegal everywhere in the United States to drive impaired by alcohol, marijuana, opioids, meth, or any potentially impairing drug, prescribed or over-the-counter.</p>
<p>A national count of drug-impaired driving deaths is not known, because of data limitations.</p>
<p class="small">Source: NHTSA, <a href="https://www.nhtsa.gov/risky-driving/drunk-driving" rel="noopener">Drunk Driving</a> and <a href="https://www.nhtsa.gov/risky-driving/drug-impaired-driving" rel="noopener">Drug-Impaired Driving</a>; CDC, <a href="https://www.cdc.gov/impaired-driving/facts/" rel="noopener">Impaired Driving Facts</a>. Checked 12 November 2026. {DRIVE_AFFIL}</p>
<h2>Legal limits</h2>
<p>The legal limit for blood alcohol concentration (BAC) is .08 in every state except Utah, where it's .05. A legal limit isn't a safe level, and you can be impaired below it. Check the <a href="https://www.nhtsa.gov/risky-driving/drunk-driving" rel="noopener">official NHTSA Drunk Driving page</a>.</p>
<h2>Questions to ask yourself</h2>
<p>If you're deciding whether to drive, you might ask yourself:</p>
<ul>
<li>Do I feel fine, or am I actually fine to drive?</li>
<li>Is there another way home tonight?</li>
<li>If something happened on the drive, would it be worth having on my conscience?</li>
<li>Would I be happy for someone I care about to be in the car with me right now?</li>
</ul>
<div class="card sage" id="support-not-medical"><h2 class="mt0">Support, not medical care</h2>
<p>{E(L["gpLine"])} {E(L["notMedicalDevice"])}</p>
<p>Call <a href="tel:911">911</a> in an emergency. Call or text <a href="tel:988">988</a> for crisis or emotional distress, including a substance use crisis. 988 is not for road emergencies.</p>
<p class="small">{DRIVE_AFFIL}</p></div>"""
    page("before-you-drive.html", "", "Before you drive – HomeCircle",
         "If you're not sure you're okay to drive, here are other ways home, what alcohol and drugs can do, and official US figures.",
         body)


build_home(); build_library(); build_steps(); build_meditations(); build_meetings(); build_help(); build_overdose(); build_drive(); build_support(); build_support_now(); build_start_here(); build_families(); build_hard_moments(); build_legal()
for i in C["items"]:
    build_item(i)
build_books()
import importlib.util
_spec = importlib.util.spec_from_file_location("nz_build", ROOT / "tools" / "nz_build.py")
_nz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_nz)
_nz.build_all(globals())
build_sitemap()
print("built")
