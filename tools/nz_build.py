"""New Zealand pages under nz/. Called from build.py. No Washington MHMDA text, no US or AU crisis numbers."""

CHECKED = "28 November 2026"
UPDATED = "30 November 2026"


def build_all(g):
    page = g["page"]
    E = g["E"]
    L = g["L"]
    C = g["C"]
    tile = g["tile"]
    more_card = g["more_card"]
    nz_item = g["nz_item"]
    item_href = g["item_href"]
    HERO = g["HERO"]
    ITEMS = g["ITEMS"]
    art_img = g["art_img"]
    breath_widget = g["breath_widget"]
    holds_toggle = g["holds_toggle"]
    HOLDS_NOTE = g["HOLDS_NOTE"]
    BOOKS_HREF = g["BOOKS_HREF"]
    NZ_INDEPENDENCE = g["NZ_INDEPENDENCE"]
    NZ_NO_APP = g["NZ_NO_APP"]
    NZ_TRAUMA = g["NZ_TRAUMA"]
    CGA = g["CGA_SAVINGS"]
    nz_plain = g["nz_plain"]
    web = g["web"]
    ROOT = g["ROOT"]
    doors = g["doors"]
    TRUST = g["TRUST"]
    WITHDRAWAL = g["WITHDRAWAL"]
    mail = '<a href="mailto:support@homecircle.au">support@homecircle.au</a>'

    def line(name, one, btns, info, url):
        return more_card(name, one, btns, info, url)

    # ---------- home ----------
    feats = [
        ("meditations.html", "Breathe now", "An animated breathing guide: box, 4-7-8 or a slow out-breath.", "Breathing", "breatheIn"),
        ("library.html", "Library", "Guides, breathing, meditation and links to each group's own site.", "Library", "oneThing"),
        ("twelve-steps.html", "The 12 Steps", "Plain-language notes, with links to AA and NA in Aotearoa New Zealand.", "12 Steps", "dayPlan"),
        ("help.html", "Helplines", "111, 1737, Lifeline Aotearoa, TAUTOKO, Healthline and the Alcohol Drug Helpline.", "Help", "handOnChest"),
    ]
    tiles = "".join(tile(h, t, s, tg, a, "../") for h, t, s, tg, a in feats)
    page("nz/index.html", "index.html", "HomeCircle – Support for your recovery journey in Aotearoa",
         "HomeCircle New Zealand is a free recovery support website: breathing guides, the 12 Steps, helplines and links to official meeting finders. No accounts. No New Zealand iOS app.",
         f"""
<section class="hero">
  <div>
    <p class="eyebrow">Free · Aotearoa New Zealand · No sign-in</p>
    <h1><span class="grad-text">Support for your recovery journey</span></h1>
    <p class="lede">HomeCircle is a free recovery support website for people in Aotearoa New Zealand. Breathe along with a guide, read plain-language guides and the 12 Steps, and open links to each group's own meeting finder.</p>
    <div class="btn-row"><a class="btn" href="start-here.html">Start here</a><a class="btn ghost" href="support-now.html">I need support now</a><a class="btn ghost" href="meditations.html">Breathe now</a><a class="btn ghost" href="library.html">Open the Library</a><a class="btn ghost" href="help.html">Get help</a></div>
    <p class="small">Everything here is free. There are no accounts and no tracking cookies. {NZ_NO_APP} HomeCircle is support, not medical care. {NZ_INDEPENDENCE}</p>
  </div>
  <div class="hero-art"><img src="../assets/logo-192.png" alt="HomeCircle logo: three people with arms raised inside a circle" width="260" height="260"><p>You're not alone.</p></div>
</section>
<div class="notice"><strong>Need help right now?</strong> {E(L["notMedicalDevice"])} In an emergency call <a href="tel:111">111</a>. You can call or text <a href="tel:1737">1737</a> any time. 1737 is not a crisis team. <a href="support-now.html">I need support now</a> puts 111 first.</div>
{doors("start-here.html", "A numbered path: safety first, a calm tool, a first meeting, and official meeting finders.", "families.html", "If you are worried about a partner, family member, friend, or someone in your whānau. Safety lines come first.")}
<h2>What you can do here</h2>
<div class="grid g4">{tiles}</div>
<div class="grid g2 mt">
<div class="card sage"><h2 class="mt0">Start here</h2><p>A calm path if this is your first visit, including what a first meeting is like and an optional four-week outline.</p><a class="btn" href="start-here.html">Start here</a></div>
<div class="card"><h2 class="mt0">I need support now</h2><p>111, 1737, Lifeline Aotearoa, TAUTOKO, Healthline and the Alcohol Drug Helpline, then a grounding exercise you can use on the page.</p><a class="btn danger" href="support-now.html">I need support now</a></div>
</div>
<div class="card mt"><h2 class="mt0">Hard moments</h2><p>After work, a party, or a holiday can be the loud part of the week. <a href="hard-moments.html">Hard moments</a> is a short practical guide for those patches.</p><a class="btn ghost" href="hard-moments.html">Hard moments</a></div>
<div class="card sage mt"><h3>Support, not medical care</h3><p>{E(L["gpLine"])}</p><p>{NZ_INDEPENDENCE}</p><p>{NZ_NO_APP} HomeCircle never reproduces the Big Book or NA literature. We link to the free official pages instead.</p></div>""")

    # ---------- library hub ----------
    sections = [
        ("guide", "Guides", [i for i in C["items"] if i["category"] == "guide"]),
        ("breathing", "Breathing", [i for i in C["items"] if i["category"] == "breathing"]),
        ("meditation", "Meditation", [i for i in C["items"] if i["category"] == "meditation"]),
        ("fellowship", "Fellowships", [i for i in C["items"] if i["category"] == "fellowship"]),
    ]
    chips = '<div class="filters" role="group" aria-label="Show category" hidden><button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="chip" type="button" data-filter="{k}" aria-pressed="false">{t}</button>' for k, t, _ in sections) + "</div>"
    out = []
    for k, t, items in sections:
        cards = []
        if k == "fellowship":
            cards.append(tile("twelve-steps.html", "The 12 Steps", "Plain-language notes, with links to AA and NA in Aotearoa New Zealand.", "Fellowship", "dayPlan", "../"))
            cards.append(tile(BOOKS_HREF, C["booksCopy"]["title"], "Free reading on the fellowships' own sites, plus AA NZ and NA NZ.", "Fellowship", None, "../"))
        for i in items:
            src = nz_item(i)
            cards.append(tile(item_href(i["id"]), src["title"], src["summary"], i["tag"], HERO.get(i["id"]), "../", i["minutes"], i.get("breathHold")))
        out.append(f'<section data-cat="{k}" aria-labelledby="h-{k}"><h2 id="h-{k}">{t}</h2><div class="grid g4">{"".join(cards)}</div></section>')
    page("nz/library.html", "library.html", "Library – HomeCircle",
         "Free recovery guides, breathing, meditation and links to AA NZ, NA NZ and other groups' own sites. HomeCircle does not host meetings.",
         f"""<h1>Library</h1>
<p class="lede">Guides, breathing, meditation and fellowships, with links to AA and NA in Aotearoa New Zealand and to other groups' own sites. Free to use here. HomeCircle does not host meetings.</p>
{chips}
{HOLDS_NOTE}
{"".join(out)}
<p class="note small">{E(L["gpLine"])} {NZ_INDEPENDENCE}</p>""")

    for i in C["items"]:
        g["build_item"](i, "nz")

    # ---------- books ----------
    nz_cards = (
        '<a class="card tile" href="https://aa.org.nz/" rel="noopener"><div class="tbody"><span class="tag">opens aa.org.nz</span><h3>Alcoholics Anonymous Aotearoa New Zealand</h3><p>AA NZ\'s own site, including meetings. HomeCircle does not host the meetings or the literature.</p></div></a>'
        '<a class="card tile" href="https://nzna.org/" rel="noopener"><div class="tbody"><span class="tag">opens nzna.org</span><h3>Narcotics Anonymous Aotearoa NZ</h3><p>NA NZ\'s own site, including meetings. HomeCircle does not host the meetings or the literature.</p></div></a>'
    )
    cards = nz_cards + "".join(
        f'<a class="card tile" href="{E(b["url"])}" rel="noopener"><div class="tbody"><span class="tag">{E(b["opens"])}</span><h3>{E(b["title"])}</h3><p>{E(b["detail"])}</p></div></a>'
        for b in C["books"])
    page("nz/" + BOOKS_HREF, "library.html", "Recovery books (free to read) – HomeCircle",
         "Free reading on the fellowships' own sites. Links only. HomeCircle does not host the literature or meetings.",
         f"""<p class="crumbs"><a href="../library.html">Library</a> › Fellowships</p>
<h1>Recovery books (free to read)</h1>
<p class="lede">HomeCircle doesn't copy or host this literature. Each link opens the fellowship's own page. For meetings in Aotearoa New Zealand, start with aa.org.nz and nzna.org.</p>
<div class="grid g3">{cards}</div>
<div class="card mt"><h2 class="mt0">Where this comes from</h2><p>The book links go to free pages that Alcoholics Anonymous World Services or Narcotics Anonymous World Services hosts. Meeting links go to AA New Zealand and NA New Zealand. HomeCircle does not host meetings.</p></div>
<p class="small">{NZ_INDEPENDENCE}</p>""")

    # ---------- 12 steps ----------
    T = C["twelveStepsCopy"]
    step_cards = "".join(
        f'<div class="card"><p class="num">Step {s["number"]}</p><h3>{E(s["theme"])}</h3><p>{E(nz_plain(s["note"]))}</p><p class="reflect">{E(nz_plain(s["reflection"]))}</p></div>'
        for s in C["twelveSteps"])
    page("nz/twelve-steps.html", "twelve-steps.html", "The 12 Steps – HomeCircle",
         "HomeCircle's plain-language notes on the 12 Steps, with links to AA and NA in Aotearoa New Zealand. Not the official wording. HomeCircle does not host meetings.",
         f"""<div class="layout"><div>
<h1>The 12 Steps</h1>
<p class="lede">Many AA and NA members work through the 12 Steps over time, often with a sponsor. These are HomeCircle's own plain-language reflections, not the official wording of AA or NA. You can read AA's own wording on aa.org. Meetings in Aotearoa New Zealand are listed by AA NZ and NA NZ, not by HomeCircle.</p>
<div class="note"><strong>In HomeCircle's own plain-language words.</strong> These notes are not the official Steps. For AA's own wording, see <a href="{E(T["officialURL"])}" rel="noopener">aa.org</a>. For meetings here, use <a href="https://aa.org.nz/meetings/" rel="noopener">aa.org.nz</a> and <a href="https://nzna.org/meetings/" rel="noopener">nzna.org</a>.</div>
<div class="btn-row"><a class="btn" href="https://aa.org.nz/meetings/" rel="noopener">AA meetings in Aotearoa New Zealand</a><a class="btn ghost" href="https://nzna.org/meetings/" rel="noopener">NA meetings in Aotearoa NZ</a><a class="btn ghost" href="{E(T["officialURL"])}" rel="noopener">AA's own wording (aa.org)</a></div>
<div class="twelve">{step_cards}</div>
<p class="small">{NZ_INDEPENDENCE}</p>
</div><aside><figure class="figure">{art_img("dayPlan", "../", eager=True)}</figure><div class="card sage"><h3>Find a meeting</h3><p>Many people work the Steps with a sponsor they meet at meetings. HomeCircle does not host meetings.</p><p><a href="meetings.html">Find a meeting</a> opens each group's own finder.</p></div></aside></div>""")

    # ---------- meditations ----------
    br = ["breath-46", "breath-box", "breath-478"]
    meds = [i for i in C["items"] if i["category"] == "meditation"]
    tiles_b = "".join(tile(item_href(i), ITEMS[i]["title"], nz_plain(web(ITEMS[i]["summary"])), "Breathing", HERO.get(i), "../", ITEMS[i]["minutes"], ITEMS[i]["breathHold"]) for i in br)
    tiles_m = "".join(tile(item_href(i["id"]), i["title"], nz_plain(web(i["summary"])), "Meditation", HERO.get(i["id"]), "../", i["minutes"]) for i in meds)
    page("nz/meditations.html", "meditations.html", "Meditations and breathing – HomeCircle",
         "A free animated breathing guide and short practices for people in New Zealand. Support, not medical care.",
         f"""<h1>Meditations and breathing</h1>
<p class="lede">Breathe along with the circle: it grows as you breathe in and shrinks as you breathe out. Then try a short practice.</p>
<div class="note"><strong>Before you start.</strong> {E(L["beforeYouStart"])}</div>
<div class="notice"><strong>Breath holds.</strong> {E(L["breathHold"])} The slow out-breath has no hold.</div>
<h2>Breathing guide</h2>
{breath_widget(br, "../", "breath-46")}
{holds_toggle("../")}
<h2>Breathing practices</h2>{HOLDS_NOTE}<div class="grid g3">{tiles_b}</div>
<h2>Meditations</h2><p>Each one is a few short steps. Eyes can stay open. Stop if you feel unwell.</p><div class="grid g3">{tiles_m}</div>
<p class="note small">{NZ_TRAUMA} {E(L["gpLine"])}</p>""")

    # ---------- help ----------
    lines = [
        line("111 Emergency Services",
             "Call 111 for Police, Fire or Ambulance. Calls are free, including from a mobile that is out of credit.",
             [("tel:111", "Call 111")],
             ["The operator asks which service you need.",
              "If you are not sure it is an emergency and you are still worried, call 111 and ask.",
              "You can also go to the nearest emergency department."],
             "https://www.police.govt.nz/call-111"),
        line("1737, Need to talk?",
             "Call or text 1737, 24 hours a day, 7 days a week. 1737 is not a crisis team, and it is not a mental health service for people with severe mental illness or psychological distress.",
             [("tel:1737", "Call 1737"), ("sms:1737", "Text 1737"), ("tel:080017371737", "Call 0800 1737 1737")],
             ["Free and confidential. Run by Whakarongorau Aotearoa and funded by Health New Zealand.",
              "It offers brief support and can help you connect to other services.",
              "If a life is in danger, call 111. For a mental health emergency, contact your local crisis team.",
              "Peer support by phone is a shorter window: daily 2pm to 10pm. Call or text to a counsellor is 24 hours."],
             "https://www.1737.org.nz/how-1737-works"),
        line("Lifeline Aotearoa",
             "Call 0800 543 354 (0800 LIFELINE) or text HELP to 4357. Open 7:00am to midnight, seven days. No service between midnight and 7:00am.",
             [("tel:0800543354", "Call 0800 543 354"), ("sms:4357&body=HELP", "Text HELP to 4357")],
             ["Free, confidential support.",
              "The service page lists the numbers and does not itself print clock hours.",
              "Lifeline's hours notice of 6 November 2025 says 7:00am to midnight, seven days, for the helpline, TAUTOKO and text 4357.",
              "A July 2026 funding note did not say those hours had been restored. This page follows the hours notice."],
             "https://www.lifeline.org.nz/services/lifeline-helpline"),
        line("TAUTOKO, Suicide Crisis Helpline",
             "Call 0508 828 865 (0508 TAUTOKO). The same hours notice as Lifeline Aotearoa: 7:00am to midnight, seven days.",
             [("tel:0508828865", "Call 0508 828 865")],
             ["A free nationwide service for people in suicidal crisis. Trained practitioners answer.",
              "The service page says it is available 7 days a week and does not print clock hours. Use the 7:00am to midnight notice until Lifeline publishes a newer one.",
              "If a life is in danger, call 111."],
             "https://www.lifeline.org.nz/services/suicide-crisis-helpline"),
        line("Healthline",
             "Call 0800 611 116, 24 hours a day, 7 days a week, for free health advice from nurses and paramedics. This is health advice, not a mental-health crisis line.",
             [("tel:0800611116", "Call 0800 611 116")],
             ["Funded by Health New Zealand and provided by Whakarongorau Aotearoa.",
              "A Māori clinician option is listed for 8am to 8pm.",
              "Use 111 if a life is in danger."],
             "https://www.healthnz.govt.nz/online-phone-healthcare/healthline"),
        line("Alcohol Drug Helpline",
             "Call 0800 787 797 or text 8681, 24 hours a day, 7 days a week, to speak with a trained counsellor. Free and confidential.",
             [("tel:0800787797", "Call 0800 787 797"), ("sms:8681", "Text 8681")],
             ["Advice, information and support about drinking or other drug use.",
              "Health NZ and Healthpoint also list a Māori line on 0800 787 798 and a Pasifika line on 0800 787 799.",
              "The operator homepage checked on 28 November 2026 showed the main number 0800 787 797. Check the service's own site before you rely on a specialist number.",
              "A youth 0800 is not listed here. Two official directories disagree on that number."],
             "https://alcoholdrughelp.org.nz/"),
        line("Gambling Helpline",
             "Call 0800 654 655 or text 8006. Gambling Helpline describes the main line as a 24-hour freephone, for you or someone you are worried about.",
             [("tel:0800654655", "Call 0800 654 655"), ("sms:8006", "Text 8006")],
             ["Text is described as available any time.",
              "Specialist lines listed on the contact page: Māori 0800 654 656, Vai Lelei Pasifika 0800 654 657, Gambling Debt 0800 654 658, Youth 0800 654 659.",
              "If a life is in danger, call 111. This helpline is not a substitute for 111."],
             "https://gamblinghelpline.co.nz/about"),
        line("Depression Helpline",
             "Call 0800 111 757 or text 4202. Health New Zealand describes this as a free service with trained counsellors, 24 hours a day, 7 days a week.",
             [("tel:0800111757", "Call 0800 111 757"), ("sms:4202", "Text 4202")],
             ["These hours are taken from Health New Zealand's where-to-get-help page.",
              "The operator site could not be opened when these notes were checked, so this card follows Health New Zealand."],
             "https://www.healthnz.govt.nz/health-topics/mental-health/where-to-get-help"),
        line("Samaritans Aotearoa New Zealand",
             "Call 0800 72 66 66. Samaritans describes a confidential help line that operates 24 hours a day, 7 days a week.",
             [("tel:0800726666", "Call 0800 72 66 66")],
             ["Volunteer-run, non-judgemental support.",
              "If a life is in danger, call 111."],
             "https://www.samaritans.org.nz/"),
        line("Youthline",
             "Free call 0800 376 633, free text 234, or webchat, 24 hours a day, 7 days a week. For any young person in New Zealand, or someone supporting a young person.",
             [("tel:0800376633", "Call 0800 376 633"), ("sms:234", "Text 234")],
             ["You do not have to be in crisis to get in touch.",
              "WhatsApp is listed as 09 886 56 96. That is a local number, not a free 0800."],
             "https://youthline.co.nz/get-help/helpline/"),
        line("0800 What's Up",
             "Free call 0800 942 8787 for kids and teens. The phone line is open 11am to 11pm every day. It is not open all night.",
             [("tel:08009428787", "Call 0800 942 8787")],
             ["Barnardos runs this line.",
              "Chat on the site is listed as 11am to 10:30pm.",
              "Hours are from the operator's own page, checked 28 November 2026."],
             "https://whatsup.co.nz/need-help"),
    ]
    safety = [
        line("Women's Refuge Crisisline",
             "Call 0800 733 843 (0800 REFUGE), 24 hours a day, 7 days a week. If you need urgent help, call 111 first.",
             [("tel:0800733843", "Call 0800 733 843")],
             ["The crisis line connects you with a local Refuge advocate."],
             "https://womensrefuge.org.nz/get-help/"),
        line("Are You OK?",
             "Call 0800 456 450. Police describe this as free, confidential support, 24 hours a day, 7 days a week, for anyone experiencing family violence or worried about someone else.",
             [("tel:0800456450", "Call 0800 456 450")],
             ["If you are in immediate danger, call 111.",
              "The same 0800 is also used by Change is Possible, for people who want to change their own behaviour."],
             "https://www.police.govt.nz/advice/family-violence/help"),
        line("Shine Helpline",
             "Call 0508 744 633, 24 hours a day, seven days a week, for family-violence support and referrals. If you are in immediate danger, call 111.",
             [("tel:0508744633", "Call 0508 744 633")],
             ["Provided by Whakarongorau Aotearoa."],
             "https://2shine.org.nz/what-we-do/shine-helpline"),
        line("Safe to Talk",
             "Call 0800 044 334 or text 4334 if you are worried about sexual harm, or about your own behaviour. Clock hours were not confirmed on the operator site for this page, so none are stated here.",
             [("tel:0800044334", "Call 0800 044 334"), ("sms:4334", "Text 4334")],
             ["Police list this as a free, confidential sexual-harm helpline.",
              "Email support@safetotalk.nz is the service's address, not HomeCircle's.",
              "If you are in immediate danger, call 111."],
             "https://www.police.govt.nz/advice/family-violence/help"),
        line("Shakti",
             "Call 0800 742 584 (0800 SHAKTI). Police describe a free 24-hour multi-lingual crisis line for migrant and refugee women.",
             [("tel:0800742584", "Call 0800 742 584")],
             ["If you are in immediate danger, call 111."],
             "https://www.police.govt.nz/advice/family-violence/help"),
        line("Elder Abuse Response Service",
             "Call 0800 32 668 65 (0800 EA NOT OK) or text 5032. Police describe a free, confidential line that operates 24 hours a day, 7 days a week.",
             [("tel:08003266865", "Call 0800 32 668 65"), ("sms:5032", "Text 5032")],
             ["For older people who are frightened, at risk, or worried about how they are being treated.",
              "If you are in immediate danger, call 111."],
             "https://www.police.govt.nz/advice/family-violence/help"),
    ]
    fam = [
        line("Al-Anon and Alateen New Zealand",
             "For people affected by someone else's drinking. Meetings, including Alateen where it is listed, are on al-anon.org.nz.",
             [("https://al-anon.org.nz/al-anon-meetings/", "Open al-anon.org.nz")],
             ["A member contact number, 0508 425 266 (0508 4 AL-ANON), is for talking to a member nearby.",
              "That number is not the New Zealand General Service Office, and it is not a crisis line.",
              "HomeCircle does not host these meetings."],
             "https://al-anon.org.nz/al-anon-meetings/"),
        line("Nar-Anon Family Groups",
             "For family and friends affected by someone else's drug addiction. This card links the international site. A separate New Zealand meetings list was not confirmed for this page.",
             [("https://nar-anon.org/", "Open nar-anon.org")],
             ["HomeCircle is not part of Nar-Anon and does not host meetings.",
              "No US office phone number is listed on this New Zealand page."],
             "https://nar-anon.org/"),
    ]
    finders = """<ul>
<li><a href="https://www.healthpoint.co.nz/mental-health-addictions/" rel="noopener">Healthpoint, Mental Health and Addictions</a></li>
<li><a href="https://alcoholdrughelp.org.nz/" rel="noopener">Alcohol Drug Helpline</a></li>
<li><a href="https://www.aodcollaborative.org.nz/directory-of-services" rel="noopener">AOD Collaborative directory of services</a></li>
<li><a href="https://www.safergambling.org.nz/" rel="noopener">Safer Gambling Aotearoa</a></li>
</ul>"""
    page("nz/help.html", "help.html", "Get help – HomeCircle",
         "New Zealand helplines: 111, 1737, Lifeline Aotearoa, TAUTOKO, Healthline 0800 611 116 and the Alcohol Drug Helpline 0800 787 797. HomeCircle is not these services.",
         f"""<div id="now" class="btn-row"><a class="btn danger" href="tel:111">Call 111</a><a class="btn" href="tel:1737">Call 1737</a><a class="btn ghost" href="sms:1737">Text 1737</a><a class="btn ghost" href="tel:0800611116">Healthline 0800 611 116</a></div>
<h1>Get help</h1>
<p class="lede">If you are in Aotearoa New Zealand and you need a person, start with the lines on this page. You are not alone.</p>
<p><strong>{E(L["notMedicalDevice"])} HomeCircle is support, not medical care.</strong></p>
<div class="notice"><strong>Call 111</strong> if a life is in danger. That is Police, Fire or Ambulance. <strong>1737 is not a crisis team</strong>, and it is not a mental health service for people with severe mental illness or psychological distress. Call or text 1737 any time for someone to talk to. If you are not safe, call 111 first.</div>
<p><a href="support-now.html">I need support now</a> keeps 111 at the top of the page, then these lines, then a short grounding exercise.</p>
<h2>Helplines</h2>
<div class="grid g2">{"".join(lines)}</div>
<p class="small">These are independent services. HomeCircle is not affiliated with them and does not run them. Hours and numbers can change, so check the service's own website. Checked {CHECKED}. Lifeline Aotearoa's hours notice of 6 November 2025 was still the published hours statement when this page was written on {UPDATED}.</p>
<h2 id="safety">If you are not safe</h2>
<p>Call <a href="tel:111">111</a> if you are in immediate danger. The lines below are for family violence and sexual harm. They are not a substitute for 111.</p>
<div class="grid g2">{"".join(safety)}</div>
<h2 id="family">Family and whānau</h2>
<p><a href="families.html">Family and supporters</a> puts danger lines first, then notes on a calm conversation, boundaries, and looking after yourself. <a href="hard-moments.html">Hard moments</a> covers after work, a party, and a holiday.</p>
<div class="note">This is not medical advice. For a health concern, talk to a doctor or call Healthline on <a href="tel:0800611116">0800 611 116</a>. If a life is in danger, call 111.</div>
<div class="grid g2">{"".join(fam)}</div>
<h2>Find a service</h2>
<p>These directories are not HomeCircle services, and a link is not an endorsement.</p>
{finders}
<h2>A quiet tool</h2>
<div class="grid g4">{tile(item_href("guide-54321"), "5-4-3-2-1 grounding", "Eyes open. Name what you can sense.", "Guide", "groundSee", "../")}{tile("meditations.html", "Breathe now", "A slow out-breath, with no hold.", "Breathing", "breatheOut", "../")}</div>
<div class="emergency-card mt"><h2 class="mt0">Call 111</h2><p>If a life is in danger, call 111 or go to the nearest emergency department.</p><a class="btn" href="tel:111">Call 111</a></div>
<p class="small">{E(L["gpLine"])} {NZ_INDEPENDENCE}</p>""")

    # ---------- meetings ----------
    finders_m = [
        ("Al-Anon and Alateen",
         "Official Al-Anon Family Groups New Zealand meetings page, including electronic, hybrid and in-person meetings, and Alateen where it is listed. A member contact, 0508 425 266, is for a member nearby. It is not a crisis line and not the General Service Office.",
         [("Open Al-Anon NZ meetings", "https://al-anon.org.nz/al-anon-meetings/")]),
        ("Alcoholics Anonymous",
         "Official AA meetings in Aotearoa New Zealand. AA NZ's helpline is 0800 229 6757 (0800 AA WORKS). That number belongs to AA, not to HomeCircle.",
         [("Find a meeting", "https://aa.org.nz/meetings/"), ("AA meetings and the helpline", "https://aa.org.nz/a-a-meetings/")]),
        ("Gamblers Anonymous",
         "Official international Gamblers Anonymous meeting finder. For gambling harm support in New Zealand, call the Gambling Helpline on 0800 654 655 or text 8006.",
         [("Open the GA meeting finder", "https://gamblersanonymous.org/find-a-meeting/"), ("Gambling Helpline", "https://gamblinghelpline.co.nz/")]),
        ("Narcotics Anonymous",
         "Official NA meetings in Aotearoa New Zealand. The phoneline is 0800 628 632 (0800 NA TODAY). If you leave a message, NA says it aims to contact you within 24 hours. That number belongs to NA, not to HomeCircle.",
         [("Meetings in Aotearoa NZ", "https://nzna.org/meetings/"), ("Your first NA meeting", "https://nzna.org/your-first-na-meeting/")]),
        ("Nar-Anon",
         "International Nar-Anon site for family and friends affected by someone else's drug use. A separate New Zealand meetings list was not confirmed for this page. HomeCircle does not host meetings.",
         [("Open nar-anon.org", "https://nar-anon.org/")]),
        ("Online Intergroup of Alcoholics Anonymous",
         "Official directory of online AA meetings worldwide, by video, phone, email or chat. This does not replace the AA New Zealand list.",
         [("Open the Online Intergroup directory", "https://aa-intergroup.org/oiaa/")]),
        ("Porn Addicts Anonymous",
         "Official Porn Addicts Anonymous meetings calendar. HomeCircle does not host these meetings.",
         [("Open the PAA meetings calendar", "https://parec.org/meetings")]),
        ("SMART Recovery",
         "Official international SMART Recovery meeting finder. HomeCircle is not affiliated with SMART Recovery and does not host its meetings.",
         [("Open the SMART Recovery finder", "https://meetings.smartrecovery.org/")]),
    ]
    mcards = []
    for title, blurb, links in finders_m:
        btns = "".join(f'<a class="btn ghost" href="{E(url)}" rel="noopener">{E(label)}</a>' for label, url in links)
        extra = ""
        if title == "Gamblers Anonymous":
            extra = '<div class="btn-row"><a class="btn ghost" href="tel:0800654655">Call 0800 654 655</a><a class="btn ghost" href="sms:8006">Text 8006</a></div>'
        mcards.append(f'<div class="card"><h3 class="mt0">{E(title)}</h3><p>{blurb}</p><div class="btn-row">{btns}</div>{extra}</div>')
    kinds = [
        ("In person", "A meeting you go to in a room."),
        ("Online", "A meeting you join on a video call, or another way the listing describes."),
        ("Phone", "A meeting you join by telephone."),
        ("Open", "Anyone can sit in, including family and friends. Check the listing."),
        ("Closed", "For people who want to stop. Check that group's own rules."),
    ]
    kind_cards = "".join(f'<div class="card"><h3 class="mt0">{E(t)}</h3><p>{E(b)}</p></div>' for t, b in kinds)
    page("nz/meetings.html", "meetings.html", "Find a meeting – HomeCircle",
         "Official meeting finders for AA NZ, NA NZ, Al-Anon NZ, Gamblers Anonymous and others. HomeCircle is an independent directory and does not host meetings.",
         f"""<h1>Find a meeting</h1>
<p class="lede">Official meeting finders from the groups themselves. HomeCircle does not host meetings.</p>
<p>New here? <a href="start-here.html">Start here</a> is a plain-language note on a first meeting. If you need someone this minute, <a href="support-now.html">I need support now</a> puts 111 first.</p>
<p>Meeting times change, so check with the group before you go. {E(L["gpLine"])}</p>
<h2 id="kinds">Kinds of meetings</h2>
<p>Names like open and closed can mean different things in different groups. Check the listing. HomeCircle's notes below are only a rough guide.</p>
<div class="grid g2">{kind_cards}</div>
<h2 id="finders">Official meeting finders</h2>
<p>Listed A to Z. A link is not a recommendation or a ranking.</p>
<p>{NZ_INDEPENDENCE}</p>
<div class="grid g2">{"".join(mcards)}</div>
<h2 id="events">Fellowship events</h2>
<p>These calendars belong to the fellowships. HomeCircle does not copy them into a feed.</p>
<div class="btn-row"><a class="btn ghost" href="https://aa.org.nz/events/" rel="noopener">AA events in Aotearoa New Zealand</a><a class="btn ghost" href="https://nzna.org/events-2/" rel="noopener">NA events in Aotearoa NZ</a></div>
<p class="small">Gambling Helpline: <a href="tel:0800654655">0800 654 655</a> or text <a href="sms:8006">8006</a>. AA NZ helpline <a href="tel:08002296757">0800 229 6757</a>. NA NZ phoneline <a href="tel:0800628632">0800 628 632</a>. Those numbers belong to those services, not to HomeCircle.</p>""")

    # ---------- support now ----------
    ground = ITEMS["guide-54321"]
    slow = ITEMS["breath-46"]
    ground_steps = "".join(f"<li><strong>{E(s['title'])}.</strong> {E(nz_plain(web(s['cue'])))}</li>" for s in ground["steps"])
    breath_steps = "".join(f"<li><strong>{E(s['title'])}.</strong> {E(nz_plain(web(s['cue'])))}</li>" for s in slow["steps"])
    others = "".join([
        line("Lifeline Aotearoa",
             "Call 0800 543 354 or text HELP to 4357. Open 7:00am to midnight, seven days. No service between midnight and 7:00am.",
             [("tel:0800543354", "Call 0800 543 354"), ("sms:4357&body=HELP", "Text HELP to 4357")],
             ["If a life is in danger, call 111."],
             "https://www.lifeline.org.nz/services/lifeline-helpline"),
        line("TAUTOKO",
             "Call 0508 828 865. Same hours as Lifeline Aotearoa: 7:00am to midnight, seven days.",
             [("tel:0508828865", "Call 0508 828 865")],
             ["If a life is in danger, call 111."],
             "https://www.lifeline.org.nz/services/suicide-crisis-helpline"),
        line("Healthline",
             "Call 0800 611 116, 24 hours a day, 7 days a week, for health advice from nurses and paramedics. Not a mental-health crisis line.",
             [("tel:0800611116", "Call 0800 611 116")],
             ["If a life is in danger, call 111."],
             "https://www.healthnz.govt.nz/online-phone-healthcare/healthline"),
        line("Alcohol Drug Helpline",
             "Call 0800 787 797 or text 8681, 24 hours a day, 7 days a week.",
             [("tel:0800787797", "Call 0800 787 797"), ("sms:8681", "Text 8681")],
             ["Free and confidential."],
             "https://alcoholdrughelp.org.nz/"),
        line("Gambling Helpline",
             "Call 0800 654 655 or text 8006. A 24-hour freephone.",
             [("tel:0800654655", "Call 0800 654 655"), ("sms:8006", "Text 8006")],
             ["For you or someone you are worried about."],
             "https://gamblinghelpline.co.nz/about"),
    ])
    page("nz/support-now.html", "support-now.html", "I need support now – HomeCircle",
         "111 first, then 1737, Lifeline Aotearoa, TAUTOKO, Healthline and the Alcohol Drug Helpline, then a short grounding exercise. Free. No account. 1737 is not a crisis team.",
         f"""<div id="now" class="btn-row">
<a class="btn danger" href="tel:111" aria-label="Call 111, emergency">Call 111</a>
<a class="btn" href="tel:1737" aria-label="Call 1737, Need to Talk? 1737 is not a crisis team">Call 1737</a>
<a class="btn ghost" href="sms:1737" aria-label="Text 1737">Text 1737</a>
<a class="btn ghost" href="tel:0800787797" aria-label="Call the Alcohol Drug Helpline, 0800 787 797">Alcohol Drug 0800 787 797</a>
<a class="btn ghost" href="tel:0800611116" aria-label="Call Healthline, 0800 611 116">Healthline 0800 611 116</a>
</div>
<p><strong>111</strong> is for emergencies in New Zealand: Police, Fire or Ambulance. Calls are free. <strong>1737</strong> is Need to Talk? You can call or text 1737, 24 hours a day, 7 days a week. 1737 is not a crisis team, and it is not a mental health service for people with severe mental illness or psychological distress. If a life is in danger, call 111.</p>
<p><strong>Lifeline Aotearoa</strong> is <a href="tel:0800543354">0800 543 354</a>, or text HELP to <a href="sms:4357&amp;body=HELP">4357</a>, from 7:00am to midnight, seven days. There is no service between midnight and 7:00am. <strong>TAUTOKO</strong> is <a href="tel:0508828865">0508 828 865</a>, with the same hours. <strong>Healthline</strong> is <a href="tel:0800611116">0800 611 116</a>, 24 hours a day, for health advice. The <strong>Alcohol Drug Helpline</strong> is <a href="tel:0800787797">0800 787 797</a>, 24 hours a day.</p>
<p>If someone might be overdosing, call <a href="tel:111">111</a> and follow the dispatcher. This page does not give first-aid steps.</p>
<h1>I need support now</h1>
<p class="lede">You can use the lines above right now. Nothing you notice on this page is saved, and you don't need an account.</p>
<h2>Other lines</h2>
<div class="grid g2">{others}</div>
<p class="small"><a href="help.html">More detail on the Help page</a>, including lines for family and whānau. Checked {CHECKED}.</p>
<section id="ground" aria-labelledby="ground-h">
<h2 id="ground-h">A minute on the ground</h2>
<p>{E(nz_plain(web(ground["paragraphs"][0])))}</p>
<p>{E(nz_plain(web(ground["paragraphs"][1])))}</p>
<div class="note">{NZ_TRAUMA}</div>
<ol class="steps-list">{ground_steps}</ol>
<p>This list stays on the page. It doesn't ask you to sign in, and it doesn't save what you name.</p>
<p><a href="{item_href("guide-54321")}">5-4-3-2-1 grounding in the library</a></p>
</section>
<section id="breathe" aria-labelledby="breathe-h">
<h2 id="breathe-h">A slow breath, if you want one</h2>
<div class="note"><strong>Before you start.</strong> {E(L["beforeYouStart"])}</div>
<div class="notice"><strong>Breath holds.</strong> {E(L["breathHold"])} The slow out-breath has no hold. Skip this if focusing on your breath doesn't feel right.</div>
<p>{E(nz_plain(web(slow["paragraphs"][0])))} {E(nz_plain(web(slow["paragraphs"][1])))}</p>
<ol class="steps-list">{breath_steps}</ol>
<p>Repeat a few times, or stop and breathe normally. These two counts are not a treatment.</p>
<h3>Follow the circle</h3>
<p>The circle is optional. Press Start to follow it, and Stop or Esc to end. The slow out-breath is selected to begin with. Box breathing and 4-7-8 include a hold, so they drop out of the list when breath holds are hidden in this browser. That switch is the only thing this site can save, and it stays on this device.</p>
{breath_widget(["breath-46", "breath-box", "breath-478"], "", "breath-46")}
<p class="note small" data-holds-hidden-note hidden>Breath holds are hidden in this browser, so box breathing and 4-7-8 are left out of the circle. The slow out-breath has no hold.</p>
{holds_toggle("")}
</section>
<section id="meeting" aria-labelledby="meeting-h">
<h2 id="meeting-h">A meeting, when you want one</h2>
<p>Walking in a few minutes late is completely fine. You can just sit and listen. You don't have to speak.</p>
<p>HomeCircle does not host meetings. <a href="meetings.html">Find a meeting</a> links to each group's own official finder.</p>
<p><a class="btn" href="meetings.html">Find a meeting</a></p>
<p class="small">{NZ_INDEPENDENCE}</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])} {NZ_NO_APP}</p>
</section>""")

    # ---------- start here ----------
    weeks = [
        ("Week 1", "Show up once", "One meeting.",
         "Open Find a meeting and pick a time you can reach. You can listen the whole time. A few minutes late is fine. You can leave when you need to."),
        ("Week 2", "One steady thing", "One ordinary repeat.",
         "Choose one small thing to come back to on most days: a meal you sit down for, a bedtime, a short walk, or a message to someone you trust. If you want to remember it, use paper. This page does not save it."),
        ("Week 3", "Listen, or say a little", "A second visit, only if you want one.",
         "You can return to the same meeting or try a different one. You still don't have to speak. If you say your first name, or that you are new, that is plenty."),
        ("Week 4", "One thing to return to", "What you might use again.",
         "Notice what helped even slightly: a meeting, a person, or a quiet practice on this site, such as the slow out-breath. Plan to use that once in the week ahead."),
    ]
    week_cards = "".join(
        f'<div class="card"><p class="num">{E(label)}</p><h3>{E(title)}</h3><p><strong>Focus:</strong> {E(focus)}</p><p>{prompt}</p></div>'
        for label, title, focus, prompt in weeks)
    page("nz/start-here.html", "start-here.html", "Start here – HomeCircle",
         "A first visit for people in New Zealand: 111, 1737, Lifeline Aotearoa, TAUTOKO, Healthline and the Alcohol Drug Helpline, then what a first meeting is like. HomeCircle does not host meetings.",
         f"""<div id="now" class="btn-row">
<a class="btn danger" href="tel:111" aria-label="Call 111, emergency">Call 111</a>
<a class="btn" href="tel:1737" aria-label="Call 1737. 1737 is not a crisis team">Call 1737</a>
<a class="btn ghost" href="sms:1737">Text 1737</a>
<a class="btn ghost" href="tel:0800611116">Healthline 0800 611 116</a>
</div>
<div class="notice" id="safety"><strong>Do not stop heavy drinking, or sedatives such as benzodiazepines (benzos), suddenly without a doctor.</strong> Stopping either one all at once can be dangerous. Talk with a doctor before you cut down or stop. This page can't tell you how to do that, and it won't give a day-by-day timeline. For health advice, call <a href="tel:0800611116">Healthline on 0800 611 116</a> (24 hours a day). For advice about alcohol or other drugs, call the <a href="tel:0800787797">Alcohol Drug Helpline on 0800 787 797</a> (24 hours a day). If this is an emergency, call <a href="tel:111">111</a>. If this note doesn't apply to you, you can keep reading.</div>
<h1>Start here</h1>
<p class="lede">If this is your first visit, you can go slowly. This page is a plain path: what a first meeting is like, where to find one, and an optional four-week outline. It is free. There is no account. Nothing you decide here is stored in this browser. {NZ_NO_APP}</p>
<p>You can call or text <a href="tel:1737">1737</a> any time. 1737 is not a crisis team, and it is not a mental health service for people with severe mental illness or psychological distress. If a life is in danger, call <a href="tel:111">111</a>. Lifeline Aotearoa is <a href="tel:0800543354">0800 543 354</a> and TAUTOKO is <a href="tel:0508828865">0508 828 865</a>, both from 7:00am to midnight, seven days. Healthline is <a href="tel:0800611116">0800 611 116</a>. The Alcohol Drug Helpline is <a href="tel:0800787797">0800 787 797</a>.</p>
{doors("#start-path", "Stay on this page and follow the numbered path below.", "families.html", "If you are worried about a partner, family member, friend, or someone in your whānau. Safety lines come first.")}
<h2 id="start-path-h">A numbered path</h2>
<ol class="start-path" id="start-path">
<li><h3>Safety first</h3><p>If a life is in danger, call <a href="tel:111">111</a>. You can call or text <a href="tel:1737">1737</a>. 1737 is not a crisis team. Read the <a href="#safety">safety note</a> before you change how much you drink or use. {WITHDRAWAL}</p></li>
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
<p>You can read this and leave. HomeCircle is a website of guides and links. It is support, not medical care, and it is not a crisis service. {NZ_INDEPENDENCE}</p>
<p>If you need a person right now, open <a href="support-now.html">I need support now</a>. 111 is at the top of that page, before any exercise.</p>
<section id="first-meeting" aria-labelledby="first-meeting-h">
<h2 id="first-meeting-h">What to expect at a first meeting</h2>
<p>Meetings are run by the groups themselves. HomeCircle does not host them. The notes below are HomeCircle's own words. They are not a script from any group. Check that group's listing. Meeting times change.</p>
<ul>
<li><strong>You don't have to speak.</strong> Sitting and listening is a full way to be there.</li>
<li><strong>Listening is free.</strong> You don't pay HomeCircle, and you don't need an account.</li>
<li><strong>A few minutes late is okay.</strong> Leaving when you need to is okay too.</li>
<li><strong>The listing says how you join.</strong> Some meetings are in a room, some are online, and some are by phone.</li>
</ul>
<p><a class="btn" href="meetings.html">Find a meeting</a></p>
<div class="card mt"><h3 class="mt0">Keep your details private</h3><p>{E(L["privateDetails"])}</p></div>
</section>
<section id="first-30-days" aria-labelledby="first-30-h">
<h2 id="first-30-h">First 30 days, if you want a loose outline</h2>
<p>Optional. Four weeks of simple prompts, in HomeCircle's own words. This is not a programme you join, and not medical advice. Nothing here is saved. Skip a week, repeat a week, or ignore this section.</p>
<p>These are weekly prompts, not a day-by-day plan. They don't describe what your body will do.</p>
<div class="twelve">{week_cards}</div>
<p>If the safety note at the top applies to you, it still applies in every week. If you are in danger, call <a href="tel:111">111</a>. For health advice, call Healthline on <a href="tel:0800611116">0800 611 116</a>.</p>
<p><a class="btn" href="meetings.html">Find a meeting</a> <a class="btn ghost" href="support-now.html">I need support now</a></p>
</section>
<h2>What HomeCircle is, and isn't</h2>
<p>{E(L["gpLine"])} {E(L["notMedicalDevice"])} In an emergency in New Zealand call <a href="tel:111">111</a>.</p>
<p>{NZ_INDEPENDENCE} {NZ_NO_APP}</p>
<p>The only choice this website can keep in the browser is the optional "hide breath holds" setting, on pages that include that switch. This page doesn't add anything else.</p>
<div class="btn-row"><a class="btn ghost" href="library.html">Library</a><a class="btn ghost" href="meditations.html">Breathing</a><a class="btn ghost" href="help.html">Helplines</a><a class="btn ghost" href="families.html">Family and supporters</a><a class="btn ghost" href="hard-moments.html">Hard moments</a><a class="btn ghost" href="support.html">Website help</a></div>""")

    # ---------- support ----------
    page("nz/support.html", "support.html", "Support – HomeCircle",
         "Help with the HomeCircle New Zealand website. No accounts. No New Zealand iOS app. Support, not medical care.",
         f"""<h1>HomeCircle support</h1>
<p class="lede">Help with this website, and how to contact Luke Endrody. This email is not a crisis line.</p>
<div class="notice"><strong>In crisis or need help now?</strong> HomeCircle is not an emergency service. Call <a href="tel:111">111</a>. You can also open <a href="support-now.html">I need support now</a> or the <a href="help.html">Help page</a>. 1737 is not a crisis team.</div>
<h2>Contact</h2>
<div class="card"><p>Email: {mail}</p><p>Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897, runs HomeCircle. This New Zealand section is for people in New Zealand. Please include a short description of the issue. Don't send health details you'd rather keep private.</p></div>
<h2 id="website">About this website</h2>
<h3>Is there a New Zealand iOS app?</h3><p>{NZ_NO_APP} This website is the New Zealand service. It does not ask you to download an app.</p>
<h3>Do I need an account?</h3><p>No. The website has no accounts and no sign-in, and everything on it is free. There are no tracking cookies.</p>
<h3>Does the website collect my data?</h3><p>The pages themselves have no forms, tracking cookies, ads or analytics, and nothing you save is sent to HomeCircle. Information does leave New Zealand. GitHub Pages, in the United States, receives standard request data when you open a page: your IP address, the page URL and the time. Luke does not see or control those logs. If you email {mail}, that message passes through ImprovMX to Gmail. Both are overseas. Support emails are kept for 90 days after the last reply. See the <a href="privacy.html">Privacy Policy</a>.</p>
<h3>What does the website save, and where?</h3><p>Only what you choose to save: the "hide breath holds" setting. It stays in this browser, on this device. These New Zealand pages do not add any other saved setting.</p>
<h3>Is this medical care?</h3><p>No. {E(L["gpLine"])} {E(L["notMedicalDevice"])} {NZ_INDEPENDENCE}</p>
<h2>Privacy and terms</h2><p>Read the <a href="privacy.html">Privacy Policy</a> and <a href="terms.html">Terms of Use</a> for this New Zealand section. They are separate from the United States privacy and terms pages.</p>""")

    # ---------- privacy (Privacy Act 2020, not Washington MHMDA) ----------
    page("nz/privacy.html", "", "Privacy Policy – HomeCircle",
         "Privacy Policy for the HomeCircle New Zealand section. Privacy Act 2020. Luke Endrody, Queensland, Australia. GitHub Pages logs visits in the United States.",
         f"""<h1>Privacy Policy</h1>
<p><strong>Privacy Policy for the New Zealand section of HomeCircle.</strong> Last updated {UPDATED}. This page is for people using <a href="index.html">homecirclerecovery.com/nz</a>. It is not the United States privacy policy.</p>
<p>HomeCircle is run by Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897. Contact: {mail}. That address is not a crisis line. In an emergency in New Zealand call 111.</p>
<h2>In short</h2>
<p>The site has no accounts, no tracking cookies, no ads and no analytics. There is no chat assistant on these pages. The only thing saved in your browser is the "hide breath holds" setting, and it stays on your device. Information does leave New Zealand: GitHub Pages receives your visit in the United States, and email you send us is handled overseas.</p>
<h2>What we collect</h2>
<p>The pages do not ask you to create an account, fill in a form, or accept a tracking cookie. We don't sell personal information. Two things can still involve information about you: the technical records our web host receives when you open a page, and any email you send us.</p>
<h2>What your browser saves</h2>
<p>One feature can save a choice in this browser, on this device only: the "hide breath holds" setting. It is a single on/off choice. It does not record a health condition. We can't see it. These New Zealand pages do not add any other saved setting. To delete it, turn the setting off or clear this site's data in your browser.</p>
<h2 id="host">Our web host</h2>
<p>The site is hosted on GitHub Pages, which runs in the United States (GitHub, part of Microsoft). When you open a page, your browser sends GitHub standard request data: your IP address, the page URL, and the time, along with ordinary device and browser details. Luke does not see or control those logs, and HomeCircle does not keep its own copy of them. GitHub hasn't published how long it keeps GitHub Pages logs. Because this is a recovery website, the page you open may say something about your health. Private browsing limits what your own browser keeps. It does not stop GitHub receiving the request.</p>
<p>GitHub describes its own handling of website-usage information in <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub's privacy statement</a>.</p>
<h2>If you email us</h2>
<p>If you write to {mail}, we receive your email address, what you write, and ordinary email details such as the date. The message passes through ImprovMX to Gmail (Google). ImprovMX and Gmail are overseas. They are not in New Zealand. We use the email to reply to you and to handle a privacy request. We delete support emails within 90 days after our last reply, unless you ask us to keep the conversation open or the law requires us to keep it. Please don't send health details you'd rather keep private.</p>
<h2>Your rights under the Privacy Act 2020</h2>
<p>The Privacy Act 2020 gives you rights over personal information that HomeCircle holds about you. Ask Luke in writing first, at {mail}, if you want access to that information or if you want a correction. You don't need an account. Tell us what you are asking for, and write from the email address the request is about if it concerns an email you sent.</p>
<p>We can only answer for information we actually hold, such as an email you sent us. We can't see GitHub's visit logs. If your request is about those logs, we will tell you that and point you to GitHub.</p>
<p>If you are not satisfied with the reply, you can complain to the Office of the Privacy Commissioner: <a href="https://www.privacy.org.nz/" rel="noopener">privacy.org.nz</a>.</p>
<p>Personal information may be held outside New Zealand, as described above. We don't control GitHub's logs.</p>
<h2>Our Facebook Page</h2>
<p>If you visit, follow, comment on or message a HomeCircle Facebook Page, Meta (Facebook) handles your information under Meta's own Privacy Policy, overseas. Please don't share private health details in public comments or Facebook messages, and don't use Facebook for a crisis — call 111 in an emergency.</p>
<h2>Adults only</h2>
<p>HomeCircle is for people 18 and over. We don't knowingly collect information from children.</p>
<h2>Changes</h2>
<p>We'll post any changes on this page with a new date.</p>""")

    # ---------- terms ----------
    page("nz/terms.html", "", "Terms of Use – HomeCircle",
         "Terms of Use for the HomeCircle New Zealand section. Queensland, Australia law, and New Zealand consumer rights that cannot be excluded. 18 and over. Support, not medical care.",
         f"""<h1>Terms of Use</h1>
<p><strong>Terms of Use for the New Zealand section of HomeCircle.</strong> Last updated {UPDATED}. These terms are between you and Luke Endrody (sole trader), Queensland, Australia, ABN 53 687 374 897, who runs HomeCircle. Contact: {mail} (not a crisis line).</p>
<h2>18 and over</h2>
<p>You must be 18 or older to use HomeCircle.</p>
<h2>Support, not medical care</h2>
<p>HomeCircle is general support information. It is not medical advice, not a diagnosis, and not treatment. It is not an emergency or crisis service. In an emergency in New Zealand call <a href="tel:111">111</a>. HomeCircle is not a medical device and doesn't give medical advice.</p>
<h2>Independent directory</h2>
<p>{NZ_INDEPENDENCE} Names of those groups belong to them. Links go to their own sites, which we don't control.</p>
<h2>No New Zealand iOS app</h2>
<p>{NZ_NO_APP} This website does not ask you to install an app, and it is not a New Zealand version of an app.</p>
<h2>Free, as is</h2>
<p>This section is free. We try to keep it accurate and working, but we provide it as is. We can't promise it will always be available, or that a helpline's hours won't change. Check the service's own site. Lifeline Aotearoa is not described here as open all night.</p>
<h2>New Zealand consumer law</h2>
<p>{CGA}</p>
<h2>Our liability</h2>
<p>To the extent the law allows, we are not liable for indirect or consequential loss from using the site. Nothing in these terms limits liability that can't legally be limited.</p>
<h2>Law and disputes</h2>
<p>These terms are governed by the laws of Queensland, Australia. You may also be able to bring a claim in the courts where you live. There is no arbitration and no class-action waiver. Please email us first so we can try to sort it out.</p>
<h2>Changes</h2>
<p>We may update these terms and will post the new date here.</p>""")

    page("nz/families.html", "", "Family and supporters – HomeCircle",
         "For family and friends in New Zealand: 111, Women's Refuge, Are You OK, 1737, Lifeline Aotearoa from 7:00am to midnight, the Alcohol Drug Helpline, and Al-Anon NZ. 1737 is not a crisis team.",
         f"""<h1>Family and supporters</h1>
<p class="lede">If someone you care about is drinking, using drugs, or gambling, you can use this page. It is for family, whānau, and friends in Aotearoa New Zealand. It is support, not medical care. It is not a promise that a talk will go well.</p>
<section id="danger" aria-labelledby="danger-h">
<h2 id="danger-h">If someone is in danger right now</h2>
<p>These lines come first. Read them before any conversation or boundary tips on this page.</p>
<div class="btn-row">
<a class="btn danger" href="tel:111">Call 111</a>
<a class="btn" href="tel:0800733843">Call 0800 733 843</a>
<a class="btn" href="tel:0800456450">Call 0800 456 450</a>
<a class="btn" href="tel:1737">Call 1737</a>
<a class="btn ghost" href="sms:1737">Text 1737</a>
</div>
<ul>
<li><strong>111</strong> is for emergencies in New Zealand: Police, Fire or Ambulance. If a life is in danger, call <a href="tel:111">111</a>.</li>
<li><strong>Women's Refuge</strong>: call <a href="tel:0800733843">0800 733 843</a>, 24 hours a day, 7 days a week. <a href="https://womensrefuge.org.nz/get-help/" rel="noopener">womensrefuge.org.nz</a></li>
<li><strong>Are You OK?</strong>: call <a href="tel:0800456450">0800 456 450</a>. Police describe this as free, confidential support, 24 hours a day, 7 days a week, for anyone experiencing family violence or worried about someone else. <a href="https://www.police.govt.nz/advice/family-violence/help" rel="noopener">police.govt.nz</a></li>
<li><strong>1737, Need to talk?</strong> Call or text <a href="tel:1737">1737</a>, 24 hours a day, 7 days a week. 1737 is not a crisis team, and it is not a mental health service for people with severe mental illness or psychological distress. If a life is in danger, call 111. 1737 is not a substitute for 111.</li>
</ul>
<p>The next line runs from the morning until midnight only. It is not an all-night service. If a life is in danger, call 111 first.</p>
<ul>
<li><strong>Lifeline Aotearoa</strong>: call <a href="tel:0800543354">0800 543 354</a> or text HELP to <a href="sms:4357&amp;body=HELP">4357</a>. Open 7:00am to midnight, seven days. There is no service between midnight and 7:00am. <a href="https://www.lifeline.org.nz/services/lifeline-helpline" rel="noopener">lifeline.org.nz</a></li>
</ul>
<ul>
<li><strong>Alcohol Drug Helpline</strong>: call <a href="tel:0800787797">0800 787 797</a> or text <a href="sms:8681">8681</a>, 24 hours a day, 7 days a week. <a href="https://alcoholdrughelp.org.nz/" rel="noopener">alcoholdrughelp.org.nz</a></li>
<li><strong>Al-Anon New Zealand</strong> is for people affected by someone else's drinking. The official meetings page is <a href="https://al-anon.org.nz/al-anon-meetings/" rel="noopener">al-anon.org.nz</a>.</li>
</ul>
<div class="notice"><strong>Don't confront someone while they are intoxicated or if you feel unsafe.</strong> Leave, call 111 if you need to, and talk when you are both safer and they are sober.</div>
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
<p>If you feel in danger, leave and call <a href="tel:111">111</a>. Your safety comes before the conversation. It is okay to take a day where you do not carry this. That is not giving up on them.</p>
<p>For the person themselves, <a href="hard-moments.html">Hard moments</a> is a short guide to after work, a party, or a holiday. <a href="start-here.html">Start here</a> is the numbered path for a first meeting.</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])} {NZ_INDEPENDENCE} {NZ_NO_APP}</p>""")

    page("nz/hard-moments.html", "", "Hard moments – HomeCircle",
         "A practical New Zealand guide for after-work urges, social events, and holidays. 111 first. 1737 is not a crisis team. Lifeline Aotearoa is open 7:00am to midnight.",
         f"""<h1>Hard moments</h1>
<p class="lede">Some parts of a week are louder than others. This page is for three of them: after work, a social event, and a holiday. It is a practical note for people in Aotearoa New Zealand, not a lecture, and not medical advice.</p>
<div class="notice" id="safety"><strong>If you are thinking about cutting back or stopping, talk with a doctor first.</strong> {WITHDRAWAL} This page can't tell you how to do that, and it won't give a day-by-day timeline. For health advice, call <a href="tel:0800611116">Healthline on 0800 611 116</a> (24 hours a day). For advice about alcohol or other drugs, call the <a href="tel:0800787797">Alcohol Drug Helpline on 0800 787 797</a> or text <a href="sms:8681">8681</a> (24 hours a day). If this is an emergency, call <a href="tel:111">111</a>.</div>
<p class="note">{TRUST}</p>
<div class="btn-row">
<a class="btn danger" href="tel:111">Call 111</a>
<a class="btn" href="tel:1737">Call 1737</a>
<a class="btn ghost" href="sms:1737">Text 1737</a>
<a class="btn ghost" href="tel:0800787797">Alcohol Drug 0800 787 797</a>
</div>
<p>You can call or text <a href="tel:1737">1737</a> any time. 1737 is not a crisis team, and it is not a mental health service for people with severe mental illness or psychological distress. If a life is in danger, call 111.</p>
<p>The next line runs from the morning until midnight only. It is not an all-night service. Call 111 if a life is in danger.</p>
<p><strong>Lifeline Aotearoa</strong> is <a href="tel:0800543354">0800 543 354</a>, or text HELP to <a href="sms:4357&amp;body=HELP">4357</a>. Open 7:00am to midnight, seven days. There is no service between midnight and 7:00am.</p>
<h2>After work</h2>
<p>The hour after work is a common rough patch. You are tired, and the usual place on the way home is right there. Before you leave, pick the first thing you will do when you get in: a shower, a meal you actually sit down for, a call to someone steady, or the <a href="{item_href("breath-46")}">slow out-breath</a> on this site.</p>
<p>If the urge shows up in the car or on the bus, you can pull over or step off, text one person, or call <a href="tel:1737">1737</a>. 1737 is not a crisis team. If a life is in danger, call <a href="tel:111">111</a>. You do not have to sort out the whole night. The next hour is enough.</p>
<h2>Social events and parties</h2>
<p>You can go to a party and leave when you want. Eat before you arrive. Stand where you can reach the door. If you want something in your hand, choose a drink that is not alcohol. If someone presses you, "Not tonight" is a complete answer. You do not owe a story.</p>
<p>If the room gets loud, step outside and breathe out slowly once. Then you can go back in, or you can go home. The <a href="support-now.html#ground">grounding exercise</a> on the support page works in a hallway.</p>
<h2>Holidays</h2>
<p>A holiday can put family, whānau, money, and old habits in the same room. You can skip one gathering. You can leave early. You can tell one person the hour that is usually hardest and ask them to expect a text.</p>
<p>If the day goes badly, the next morning is still a new day. You do not have to explain your whole history at the table. If you are there for someone else, <a href="families.html">Family and supporters</a> keeps the danger lines at the top.</p>
<p>When you want a meeting, <a href="meetings.html">Find a meeting</a> opens each group's own official finder. HomeCircle does not host meetings. <a href="start-here.html">Start here</a> is the longer first-visit path.</p>
<p class="small">{E(L["gpLine"])} {E(L["notMedicalDevice"])} {NZ_INDEPENDENCE} {NZ_NO_APP}</p>""")

    _assert_nz(g)


def _assert_nz(g):
    """Fail the build if a New Zealand page picks up another country's crisis system."""
    import re
    from pathlib import Path
    root = Path(g["ROOT"]) / "nz"
    banned = (
        "tel:911", "tel:988", "sms:988", "SAMHSA", "1-800-MY-RESET", "1-800-662-4357",
        "My Health My Data", "RCW", "health-privacy.html", "health-data-request.html",
        "apps.apple.com", "24/7", "gamblersanonymous.org.nz", "13 11 14", "131114",
        "Lifeline Australia", "triple zero", "no data leaves", "fully accessible",
        "App Store", "counselor",
    )
    bad = []
    files = list(root.rglob("*.html"))
    if len(files) < 20:
        bad.append(f"only {len(files)} nz html files")
    for f in files:
        text = f.read_text()
        rel = f.relative_to(root.parent).as_posix()
        if re.search(r"kai", text, re.I):
            bad.append(f"{rel}: kai")
        for b in banned:
            if b in text:
                bad.append(f"{rel}: {b}")
        if 'href="tel:111"' not in text:
            bad.append(f"{rel}: missing tel:111")
        if "New Zealand" not in text.split("</title>", 1)[0]:
            bad.append(f"{rel}: title is not country-specific")
    required_paths = g["NZ_SITE_PATHS"]
    for rel in sorted(required_paths):
        if not (Path(g["ROOT"]) / "nz" / rel).is_file():
            bad.append(f"missing nz/{rel}")
    if bad:
        raise SystemExit("NZ build failed:\n  " + "\n  ".join(bad[:40]))
