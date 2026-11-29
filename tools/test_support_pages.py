#!/usr/bin/env python3
"""Start here and I need support now. python3 tools/test_support_pages.py

911 and 988 stay above the grounding section and above the first-meeting section.
No new browser storage, no fellowship worksheet, no body-healing timeline.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = 0

def bad(msg):
    global fails
    fails += 1
    print("FAIL", msg)

def main_of(name):
    raw = (ROOT / name).read_text()
    return raw, raw.split("<main", 1)[1].split("</main>", 1)[0]

def before_id(main, ident):
    marker = f'id="{ident}"'
    i = main.find(marker)
    if i < 0:
        bad(f"missing id={ident}")
        return ""
    return main[:i]

support_raw, support = main_of("support-now.html")
start_raw, start = main_of("start-here.html")

# Crisis lines are the first thing in the page body, before the title and before grounding.
support_top = support.split("<h1", 1)[0]
for href in ('href="tel:911"', 'href="tel:988"', 'href="sms:988"', 'href="tel:18006624357"'):
    if href not in support_top:
        bad(f"support-now: {href} is not above the h1")
if "Do not stop suddenly." not in support_top:
    bad("support-now: safety note is not above the h1")
pre_ground = before_id(support, "ground")
for needle in (
    "tel:911",
    "tel:988",
    "sms:988",
    "tel:18006624357",
    "sms:741741&amp;body=HOME",
    "tel:18007997233",
    "sms:88788&amp;body=START",
    "tel:+18006973738",
    "sms:+18006973738",
    "Call or text 1-800-MY-RESET (1-800-697-3738)",
    "tel:8552225542",
    "tel:18002221222",
    "https://988lifeline.org/chat/",
    "benzodiazepines",
    "benzos",
):
    if needle not in pre_ground:
        bad(f"support-now: {needle} is not above the grounding section")
if 'id="ground"' not in support or "Name five things in sight." not in support:
    bad("support-now: grounding steps are missing")
if 'data-breath="breath-46"' not in support:
    bad("support-now: slow out-breath player is missing")
for hold in ("breath-box", "breath-478", "data-health="):
    if hold in support:
        bad(f"support-now: hold practice or new saved control present ({hold})")
if "data-holds-hidden-note" not in support:
    bad("support-now: does not respect the hideHolds note")
if "meetings.html#finders" not in support:
    bad("support-now: missing direct meetings finder link")
if "Walking in a few minutes late, or just sitting and listening, is completely fine." not in support:
    bad("support-now: missing the late-or-listen reassurance")
if "does not host meetings" not in support.lower():
    bad("support-now: must say HomeCircle does not host meetings")

start_top = start.split("<h1", 1)[0]
for href in ('href="tel:911"', 'href="tel:988"', 'href="sms:988"'):
    if href not in start_top:
        bad(f"start-here: {href} is not above the h1")
pre_meeting = before_id(start, "first-meeting")
for needle in ("heavy drinking", "benzodiazepines", "benzos", "sedatives", "tel:911", "tel:988", "sms:988"):
    if needle not in pre_meeting:
        bad(f"start-here: safety note missing {needle} above the first-meeting section")
if "first-30-days" not in start:
    bad("start-here: missing the first 30 days section")
for banned in ("fully accessible", "your body heals", "Day 1", "Day 2", "withdrawal timeline", "localStorage", "hc.health"):
    if banned.lower() in start.lower() or banned.lower() in support.lower():
        bad(f"banned phrase {banned!r}")
if re.search(r"\bkai\b", start + support, re.I):
    bad("Kai is named on a new page")
for page, raw in (("start-here.html", start), ("support-now.html", support)):
    if "<form" in raw or "<textarea" in raw or "<input" in raw:
        bad(f"{page}: form control that could store a note")
    if "does not host meetings" not in raw.lower():
        bad(f"{page}: must say HomeCircle does not host meetings")
    if "isn't affiliated" not in raw and "isn&#x27;t affiliated" not in raw:
        bad(f"{page}: missing the independent-directory line")
if "meetings.html#finders" not in start:
    bad("start-here: missing direct meetings finder link")
if "You don't have to speak." not in start or "Arriving late is okay." not in start:
    bad("start-here: missing first-meeting expectations")
if "no account" not in start.lower():
    bad("start-here: must say no account is needed")

# Wired from home, header, footer, meetings, help, and the sitemap.
home = (ROOT / "index.html").read_text()
header = home.split("<header", 1)[1].split("</header>", 1)[0]
footer = home.split("<footer", 1)[1].split("</footer>", 1)[0]
for href in ("start-here.html", "support-now.html"):
    if href not in header:
        bad(f"header nav missing {href}")
    if href not in footer:
        bad(f"footer missing {href}")
    if href not in home.split("<main", 1)[1]:
        bad(f"homepage main missing {href}")
    if f"https://homecirclerecovery.com/{href}" not in (ROOT / "sitemap.xml").read_text():
        bad(f"sitemap missing {href}")
if "start-here.html#first-meeting" not in (ROOT / "meetings.html").read_text():
    bad("meetings page does not link to what to expect")
if "support-now.html" not in (ROOT / "help.html").read_text():
    bad("help page does not link to I need support now")

# The only saved browser value is still hideHolds. These pages must not add keys.
js = (ROOT / "assets" / "site.js").read_text()
if "localStorage" in support_raw or "localStorage" in start_raw:
    bad("new pages must not touch localStorage themselves")
if js.count("localStorage.setItem") != 1:
    bad("site.js should still save in exactly one place")

print(f"support pages checked, {fails} failure(s)")
sys.exit(1 if fails else 0)
