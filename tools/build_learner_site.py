#!/usr/bin/env python3
"""Builds the learner side of pullaway.co.uk: home, borough, town, postcode, test-centre, lesson-type and price pages.

   Run from the repo root:   python3 -B tools/build_learner_site.py

   Sources:
     tools/gm_data.py                     areas, roads, prices, contact details (hand-written; check before changing)
     tools/data/dvsa_centres_gm.json      DVSA pass rates and test numbers (GOV.UK, Open Government Licence v3.0)
     tools/data/outcodes.json             wards and position of each postcode district (postcodes.io, ONS data)
     tools/learn.tpl.js                   the booking form and animations

   Rules: no invented reviews or statistics; every number comes from the files above. Every page ends with "Owned by DriveSQ".
"""
import json, math, os, re, html, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
import gm_data as G
import gm_more as M
import gm_roads as RD

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = "https://pullaway.co.uk"
TODAY = datetime.date.today().isoformat()
esc = html.escape
dvsa = json.load(open(os.path.join(ROOT, "tools/data/dvsa_centres_gm.json")))
OUT = json.load(open(os.path.join(ROOT, "tools/data/outcodes.json")))
YR = "2025-26"
NAT = dvsa["national"]["years"][YR]["p"]
P = G.PRICES
PAGES = []   # (url, priority)


def miles(a1, o1, a2, o2):
    R = 3958.8; d = math.radians
    x = math.sin(d(a2 - a1) / 2) ** 2 + math.cos(d(a1)) * math.cos(d(a2)) * math.sin(d(o2 - o1) / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(x), math.sqrt(1 - x))


def nearest(lat, lon, k=2):
    return sorted(((max(1, round(miles(lat, lon, c["lat"], c["lon"]))), key) for key, c in G.CENTRES.items()))[:k]


def cstats(key):
    c = dvsa["centres"][key]; y = c["years"]; cur = y[YR]; prev = y["2024-25"]
    ages = [a for a in c.get("age", []) if (a.get("n") or 0) >= 150 and a.get("p") is not None]
    months = [m for m in c.get("months", []) if (m.get("n") or 0) >= 300 and m.get("p") is not None]
    return dict(p=cur["p"], n=cur["n"], m=cur.get("m"), f=cur.get("f"), pp=prev["p"], pn=prev["n"],
                first=c["first"][YR]["p"], firstn=c["first"][YR]["n"], auto=c["auto"][YR]["p"], auton=c["auto"][YR]["n"],
                best=max(ages, key=lambda a: a["p"]) if ages else None, bm=max(months, key=lambda m: m["p"]) if months else None,
                wm=min(months, key=lambda m: m["p"]) if months else None, years=[(k, y[k]["p"], y[k]["n"]) for k in sorted(y)[-5:]])


CS = {k: cstats(k) for k in G.CENTRES}
low = lambda r: ('the ' + r[4:]) if r.startswith('The ') else r
money = lambda n: "£" + format(n, ",")
num = lambda n: format(n, ",")

# ---- which district belongs to which town ----
D2T = {}
for t in G.T:
    for pc in t["pcs"]:
        D2T.setdefault(pc, t)
COVER = {}
for d, o in OUT.items():
    t = D2T.get(d); extra = G.EXTRA_AREA.get(d)
    if not t and not extra: continue
    area = t["name"] if t else extra[0]; bor = G.BOROUGHS[t["borough"] if t else extra[1]]["name"]
    mi, ck = nearest(o["latitude"], o["longitude"], 1)[0]
    COVER[d] = [area, bor, G.CENTRES[ck]["name"], mi, CS[ck]["p"], ""]
missing = [d for d in D2T if d not in OUT]
assert not missing, missing


def burl(b): return f"/driving-lessons/{b}/"
def turl(t): return f"/driving-lessons/{t['borough']}/{t['slug']}/"
def purl(d): return f"/driving-lessons/postcode/{d.lower()}/"
def curl(k): return f"/driving-test-centres/{k}/"
pc_key = lambda x: (re.sub(r"\d", "", x), int(re.sub(r"\D", "", x)))
POSTCODE_PAGES = sorted([d for d in COVER if d in D2T], key=pc_key)   # every covered district that belongs to a town
LESSONS = [("automatic-driving-lessons", "Automatic driving lessons"), ("intensive-driving-courses", "Intensive and crash driving courses"),
           ("refresher-driving-lessons", "Refresher and motorway lessons"), ("nervous-drivers", "Lessons for nervous drivers"),
           ("female-driving-instructors", "Female driving instructors")] + [(k, v["label"]) for k, v in M.LESSON_COPY_MORE.items()]
BOROUGH_LESSONS = ["automatic-driving-lessons", "manual-driving-lessons", "intensive-driving-courses", "refresher-driving-lessons", "nervous-drivers", "female-driving-instructors", "driving-instructors", "driving-lessons-in-urdu", "driving-lessons-in-punjabi"]
def lburl(slug, k): return f"/{slug}/{k}/"
def nurl(n): return f"/driving-lessons/{G.TOWNS[n[2]]['borough']}/{n[0]}/"
def gurl(g): return f"/guides/{g['slug']}/"
TOWN_LESSONS = ["automatic-driving-lessons", "intensive-driving-courses"]
def lturl(slug, t): return f"/{slug}/{t['borough']}/{t['slug']}/"
def plurl(p): return f"/driving-lessons/near/{p[0]}/"
def wcurl(t): return f"/driving-test-centres/for/{t['slug']}/"
def bturl(k): return f"/driving-test-centres/{k}/best-time/"

# ---------------------------------------------------------------- shared pieces
WA_LINK = f"https://wa.me/{G.WHATSAPP}?text=" + "Hi%2C%20I%20found%20you%20on%20PullAway%20and%20I%20want%20to%20book%20driving%20lessons."


def head(title, desc, path, schema):
    graph = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False, separators=(",", ":"))
    return f"""<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="google-site-verification" content="EGlRbP4_S4khGYxh0Dq1bIfHO1AY54irbDvlfPr_ySM">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="#10221A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PullAway">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/learn.css?v={TODAY}">
<script type="application/ld+json">{graph}</script>
</head>
<body>
<a class="skip" href="#main">Skip to the main content</a>
<header class="nav"><div class="wrap nav-in">
  <a class="brand" href="/"><img src="/assets/icon-192.png" width="34" height="34" alt="">PullAway</a>
  <ul class="nav-links">
    <li><a href="/#areas">Areas</a></li><li><a href="/prices/">Prices</a></li><li><a href="/driving-test-centres/">Test centres</a></li>
    <li><a href="/automatic-driving-lessons/">Automatic</a></li><li><a href="/intensive-driving-courses/">Intensive</a></li><li><a href="/for-schools/">For driving schools</a></li>
  </ul>
  <a class="btn btn-lime btn-sm" href="#bk" data-book>Book lessons</a>
</div></header>
<main id="main">"""


def booking(pc=""):
    o = lambda name, val, small="": f'<label class="opt"><input type="radio" name="{name}" value="{esc(val)}"><span>{esc(val)}{("<small>" + esc(small) + "</small>") if small else ""}</span></label>'
    c = lambda val: f'<label class="opt"><input type="checkbox" name="times" value="{esc(val)}"><span>{esc(val)}</span></label>'
    return f"""<div class="bk" id="bk" data-pc="{esc(pc)}">
  <div class="steps" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <div class="pane" data-step="1">
    <h2>Check your postcode</h2><p class="sub">See if we cover your street, then book in about a minute.</p>
    <label class="f" for="bkPc">Your postcode</label>
    <div class="pc-row"><input class="inp" id="bkPc" name="postcode" autocomplete="postal-code" inputmode="text" placeholder="e.g. M20 2AB" maxlength="9"><button class="btn btn-go" type="button" id="bkCheck">Check</button></div>
    <div class="msg" id="bkPcMsg" role="status" aria-live="polite"></div>
    <div class="bk-nav"><button class="btn btn-lime" type="button" id="bkGo2" hidden>Continue to book</button></div>
    <p class="fine"><b>Lessons are {P['min_hours']} hours minimum ({money(P['hour'] * P['min_hours'])}).</b> No payment is taken on this site. Lessons are provided by DriveSQ instructors.</p>
  </div>
  <div class="pane" data-step="2">
    <h2>Your lessons</h2><p class="sub">Three quick questions.</p>
    <label class="f">Manual or automatic?</label><div class="opts three">{o("gear", "Manual")}{o("gear", "Automatic")}{o("gear", "Not sure")}</div>
    <label class="f">What do you want to book?</label><div class="opts">{o("lesson", "Weekly lessons", f"{money(P['hour'])} an hour, {P['min_hours']} hours minimum")}{o("lesson", "Intensive course", f"from {money(P['int10'])}")}{o("lesson", "Refresher lessons", "already have a licence")}{o("lesson", "Motorway lessons", "after you pass")}</div>
    <label class="f">How much driving have you done?</label><div class="opts">{o("exp", "Complete beginner")}{o("exp", "Had some lessons")}{o("exp", "Test booked")}{o("exp", "Have a full licence")}</div>
    <div class="msg" id="bkMsg2" role="alert"></div>
    <div class="bk-nav"><button class="btn btn-line back" type="button" data-back>Back</button><button class="btn btn-go" type="button" id="bkGo3">Continue</button></div>
  </div>
  <div class="pane" data-step="3">
    <h2>Your details</h2><p class="sub">So an instructor can contact you.</p>
    <label class="f" for="bkName">Your name</label><input class="inp" id="bkName" autocomplete="name">
    <label class="f" for="bkPhone">Mobile number</label><input class="inp" id="bkPhone" type="tel" autocomplete="tel" inputmode="tel" placeholder="07…">
    <label class="f" for="bkEmail">Email (optional)</label><input class="inp" id="bkEmail" type="email" autocomplete="email">
    <label class="f">Best times for lessons (optional)</label><div class="opts three">{c("Weekday daytime")}{c("Weekday evening")}{c("Weekend")}</div>
    <label class="f" for="bkNote">Anything we should know? (optional)</label><textarea class="inp" id="bkNote" maxlength="500"></textarea>
    <input id="bkWeb" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;height:0;width:0;opacity:0">
    <div class="msg" id="bkMsg3" role="alert"></div>
    <div class="bk-nav"><button class="btn btn-line back" type="button" data-back>Back</button><button class="btn btn-go" type="button" id="bkGo4">Check and send</button></div>
  </div>
  <div class="pane" data-step="4">
    <h2>Check and send</h2><p class="sub">Is everything right?</p>
    <ul class="sum" id="bkSum"></ul>
    <div class="msg" id="bkMsg4" role="alert"></div>
    <div class="bk-nav"><button class="btn btn-line back" type="button" data-back>Back</button><button class="btn btn-lime" type="button" id="bkSend">Send my booking request</button></div>
    <p class="fine"><b>Lessons are {P['min_hours']} hours minimum ({money(P['hour'] * P['min_hours'])}).</b> By sending this you agree that DriveSQ may contact you about your lessons, and that lessons are booked under <a href="/terms/">DriveSQ's terms and conditions</a>. See the <a href="{G.DRIVESQ_PRIVACY}">DriveSQ privacy notice</a>. Nothing is charged now.</p>
  </div>
  <div class="pane" data-step="5">
    <div class="done"><svg viewBox="0 0 74 74" aria-hidden="true"><circle class="ring" cx="37" cy="37" r="30" fill="none" stroke="#0E7A55" stroke-width="5"/><path class="tick" d="M23 38l10 10 19-21" fill="none" stroke="#0E7A55" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>
    <h2>Thank you, <span id="bkDoneName"></span></h2><p class="sub">Your request has reached DriveSQ. An instructor or the office will contact you to arrange your first lesson. You have not been charged.</p>
    <a class="btn btn-go" id="bkDoneWa" href="{WA_LINK}" rel="noopener">Message us on WhatsApp</a></div>
  </div>
</div>"""


ROAD = """<svg class="road" viewBox="0 0 1200 90" preserveAspectRatio="none" aria-hidden="true"><path class="tar" d="M-40 62 C 220 10, 420 96, 640 54 S 1040 12, 1240 60"/><path class="dash" d="M-40 62 C 220 10, 420 96, 640 54 S 1040 12, 1240 60"/><g class="car"><rect x="-17" y="-9" width="34" height="18" rx="6" fill="#B8E986"/><rect x="-6" y="-6.5" width="13" height="13" rx="3" fill="#10221A"/></g></svg>"""


def hero(crumbs, h1, lead, ticks, pc=""):
    cr = " › ".join(f'<a href="{u}">{esc(n)}</a>' if u else esc(n) for n, u in crumbs)
    return f"""<section class="hero" style="padding-bottom:0"><span class="glow g1"></span><span class="glow g2"></span>
<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb">{cr}</nav>
<div class="hero-grid"><div class="hc"><h1>{h1}</h1><p class="lead">{lead}</p>
<ul class="ticks">{"".join(f"<li>{esc(t)}</li>" for t in ticks)}</ul>
<a class="rev" href="{G.DRIVESQ}" aria-label="Rated 5 out of 5 from more than 220 Google reviews"><span class="st" aria-hidden="true">★★★★★</span><span><b>5/5</b> from <b>220+ Google reviews</b></span></a>
<div class="contact"><a class="btn btn-ghost btn-sm" href="tel:{G.PHONE_TEL}">Call {G.PHONE_SHOW}</a><a class="btn btn-ghost btn-sm" href="{WA_LINK}" rel="noopener">WhatsApp us</a></div></div>
{booking(pc)}</div></div>{ROAD}</section>"""


def sec(inner, cls="", ident=""):
    return f'<section class="{cls}"{f" id={chr(34)}{ident}{chr(34)}" if ident else ""}><div class="wrap">{inner}</div></section>'


def h(eye, title, sub=""):
    return f'<div class="rv"><span class="eye">{esc(eye)}</span><h2>{title}</h2>{f"<p class=lead>{sub}</p>" if sub else ""}</div>'


def price_table(short=False):
    rows = [("One lesson hour, manual or automatic", money(P["hour"])), (f"One {P['min_hours']}-hour lesson (the minimum booking)", money(P["hour"] * P["min_hours"])),
            ("10-hour block", money(P["block10"])), ("Intensive course, 10 hours", money(P["int10"])), ("Intensive course, 20 hours", money(P["int20"]))]
    if not short: rows += [("Intensive course, 30 hours", money(P["int30"])), ("Intensive course, 40 hours", money(P["int40"]))]
    return ('<div class="tbl rv"><table><thead><tr><th>Lesson</th><th class="n">Price</th></tr></thead><tbody>' + "".join(f"<tr><td>{esc(a)}</td><td class=n>{b}</td></tr>" for a, b in rows) +
            f'</tbody></table></div><div class="note rv" style="margin-top:14px"><b>{P["min_hours"]}-hour minimum:</b> every lesson is at least {P["min_hours"]} hours, so the smallest booking is {money(P["hour"] * P["min_hours"])}. One hour leaves too little driving time once you have been picked up and settled in.</div><p class="fine rv">Prices are DriveSQ\'s own and are the same on this site and on <a href="{G.DRIVESQ}">drivesq.co.uk</a>. Intensive hours are {money(P["int_hour"])} each. DriveSQ sometimes runs offers for new learners, NHS staff and students: ask when you book. You pay DriveSQ or your instructor, never this website.</p>')


def centre_cards(keys_with_miles, detail=True):
    out = []
    for i, (mi, k) in enumerate(keys_with_miles):
        c = G.CENTRES[k]; s = CS[k]; diff = round(s["p"] - NAT, 1)
        vs = f"{abs(diff)} points {'above' if diff > 0 else 'below'} the national {NAT}%" if diff else f"the same as the national {NAT}%"
        out.append(f"""<div class="card rv d{i}"><h3>{esc(c['name'])} test centre{f" · about {mi} mile{'s' if mi != 1 else ''} away" if mi else ""}</h3>
<div class="stat" data-count="{s['p']}" data-suf="%">{s['p']}%</div><div class="stat-l">pass rate, April 2025 to March 2026, from {num(s['n'])} tests ({vs})</div>
<div class="bar"><i data-w="{s['p']}"></i></div>
<p style="margin-top:12px">First attempts: {s['first']}%. Automatic cars: {s['auto']}%.{f" Address: {esc(c['addr'])}." if c['addr'] else ""} <a href="{curl(k)}">Full {esc(c['name'])} figures</a></p></div>""")
    return f'<div class="grid g2c">{"".join(out)}</div><p class="fine rv">Figures: DVSA car driving test data by test centre, published on GOV.UK under the Open Government Licence v3.0. A pass rate describes everyone who took a test there, not what will happen on your test.</p>'


PORTAL = sec(h("Included with your lessons", "PullAway uses the DriveSQ Student Portal", "PullAway's own app is in development. Today, every learner who books here uses DriveSQ's Student Portal and app, at no extra cost.") + f"""
<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>Your lessons</h3><p>See your booked lessons and ask to move one, from your phone.</p></div>
<div class="card rv d1"><h3>Your progress</h3><p>Your instructor marks each skill as you improve, so you can see how close you are to test standard.</p></div>
<div class="card rv d2"><h3>Learning resources</h3><p>Theory practice, mock tests, hazard perception help, road signs, show me tell me questions and videos to use between lessons.</p></div></div>
<div class="contact rv"><a class="btn btn-lime" href="/drivesq-portal/">What is in the portal</a><a class="btn btn-ghost" href="{G.DRIVESQ_RESOURCES}">DriveSQ Learning Centre</a><a class="btn btn-ghost" href="{G.APP_STORE}" rel="noopener">App Store</a></div>""", "dark")

COMPARE = sec(h("Compare", "Manual or automatic, weekly or intensive") + f"""<div class="grid g2c" style="margin-top:22px;align-items:start">
<div class="tbl rv"><table><thead><tr><th></th><th>Manual</th><th>Automatic</th></tr></thead><tbody>
<tr><td>Price</td><td>{money(P['hour'])} an hour</td><td>{money(P['hour'])} an hour</td></tr>
<tr><td>Gears and clutch</td><td>You change gear</td><td>The car does it</td></tr>
<tr><td>Licence lets you drive</td><td>Manual and automatic</td><td>Automatic only</td></tr>
<tr><td>Usually suits</td><td>Anyone who may need to drive a manual car or van</td><td>Nervous learners, busy city driving, electric cars</td></tr>
<tr><td>Hours needed</td><td>Often more, because of clutch control</td><td>Often fewer, but it varies by person</td></tr></tbody></table></div>
<div class="tbl rv d1"><table><thead><tr><th></th><th>Weekly lessons</th><th>10-hour block</th><th>Intensive course</th></tr></thead><tbody>
<tr><td>Price</td><td>{money(P['hour'])} an hour</td><td>{money(P['block10'])}</td><td>{money(P['int10'])} for 10 hours</td></tr>
<tr><td>Per hour</td><td>{money(P['hour'])}</td><td>{money(P['block10'] // 10)} ({money(P['block10_new'] // 10)} on a new learner's first block)</td><td>{money(P['int_hour'])} (less on bigger courses)</td></tr>
<tr><td>Pace</td><td>One {P['min_hours']}-hour lesson a week is typical</td><td>Same pace, paid together</td><td>Several lessons a week</td></tr>
<tr><td>Usually suits</td><td>School, college or work around it</td><td>Learners who know they will carry on</td><td>A deadline, or time off to focus</td></tr></tbody></table></div></div>
<p class="fine rv">New learners pay {money(P['block10_new'])} for a first 10-hour block, and NHS staff and students {money(P['block10_nhs'])}. Every lesson is at least {P['min_hours']} hours.</p>""")

HOW = sec(h("How it works", "Book in three steps") + """<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>1. Enter your postcode</h3><p>We tell you straight away whether we cover your street, the price, and your nearest test centre.</p></div>
<div class="card rv d1"><h3>2. Choose your lessons</h3><p>Manual or automatic, weekly lessons or an intensive course, and when you are free. Lesson times are flexible, including evenings and weekends. Lessons are 2 hours minimum.</p></div>
<div class="card rv d2"><h3>3. We contact you</h3><p>Your request goes straight to DriveSQ, who match you with a local instructor and arrange your first lesson. No payment is taken here.</p></div></div>""", "soft")


def faq_block(qa):
    return sec(h("Questions", "Common questions") + '<div style="margin-top:20px" class="narrow rv">' + "".join(f"<details><summary>{esc(q)}</summary><div class=a>{a}</div></details>" for q, a in qa) + "</div>", "", "faq")


def cta(place):
    return sec(f"""<div class="cta rv"><div><h2>Ready to start in {esc(place)}?</h2><p>Check your postcode and send a booking request in about a minute.</p></div>
<div class="contact" style="margin:0"><a class="btn btn-lime" href="#bk" data-book>Check my postcode</a><a class="btn btn-ghost" href="{WA_LINK}" rel="noopener">WhatsApp</a><a class="btn btn-ghost" href="tel:{G.PHONE_TEL}">Call {G.PHONE_SHOW}</a></div></div>""")


def footer():
    bl = "".join(f'<li><a href="{burl(k)}">Driving lessons in {esc(b["name"])}</a></li>' for k, b in G.BOROUGHS.items())
    ll = "".join(f'<li><a href="/{s}/">{esc(n)}</a></li>' for s, n in LESSONS)
    return f"""</main>
<footer><div class="wrap"><div class="fgrid">
<div><a class="brand" href="/"><img src="/assets/icon-192.png" width="34" height="34" alt="">PullAway</a>
<p style="margin-top:12px">Book driving lessons across Greater Manchester. Lessons are provided by DriveSQ instructors. PullAway never takes a payment.</p>
<p><a href="tel:{G.PHONE_TEL}">Call {G.PHONE_SHOW}</a><br><a href="{WA_LINK}" rel="noopener">WhatsApp {G.PHONE_SHOW}</a></p></div>
<div><h3>Areas</h3><ul>{bl}</ul></div>
<div><h3>Lessons</h3><ul>{ll}<li><a href="/prices/">Prices</a></li><li><a href="/driving-test-centres/">Test centres and pass rates</a></li><li><a href="/guides/">Learner guides</a></li><li><a href="/about/">About PullAway</a></li><li><a href="/learning-hub/">Learning hub</a></li><li><a href="/hard-junctions/">Hard junctions</a></li><li><a href="/pass-stories/">Pass stories</a></li><li><a href="/greater-manchester-driving-test-report/">Test report 2026</a></li><li><a href="/learner-tools/">Free learner tools</a></li><li><a href="/driving-lesson-cost-calculator/">Cost calculator</a></li><li><a href="/am-i-ready-for-my-driving-test/">Am I test ready?</a></li><li><a href="/drivesq-portal/">DriveSQ Student Portal</a></li><li><a href="/become-a-driving-instructor/">Become a driving instructor</a></li></ul></div>
<div><h3>DriveSQ</h3><ul><li><a href="{G.DRIVESQ}">DriveSQ driving school</a></li><li><a href="https://www.drivesq.co.uk/driving-lessons-manchester.html">Driving lessons in Manchester: prices and pass rates</a></li><li><a href="https://sqdrivingschool.com/driving-test-pass-rates-manchester.html">Driving test pass rates Manchester: all 9 centres</a></li><li><a href="https://sqdrivingschool.com/driving-school-manchester.html">Driving school Manchester: the full cost</a></li><li><a href="https://sqdrivingschool.com/driving-test-cancellations-manchester.html">Driving test cancellations Manchester</a></li><li><a href="https://sqdrivingschool.com/how-much-are-driving-lessons-manchester.html">How much are driving lessons in Manchester?</a></li><li><a href="https://sqdrivingschool.com/driving-school-with-app-manchester.html">The Manchester driving school with its own app</a></li><li><a href="https://sqdrivingschool.com/how-we-teach.html">The 42 topics a learner is taught</a></li><li><a href="{G.DRIVESQ_RESOURCES}">Free learner resources</a></li><li><a href="{G.DRIVESQ_REVIEWS}">DriveSQ reviews</a></li><li><a href="/terms/">Terms and conditions</a></li><li><a href="{G.DRIVESQ_PRIVACY}">Privacy notice</a></li><li><a href="/for-schools/">PullAway for driving schools</a></li></ul></div>
</div>
<div class="owned"><strong>Owned by <a href="{G.DRIVESQ}">DriveSQ</a> · <a href="{G.DRIVESQ}">www.drivesq.co.uk</a></strong><span>Also from DriveSQ: <a href="https://sqdrivingschool.com/">SQ Driving School</a>. Website by <a href="https://www.sqwebsites.co.uk/">SQ Websites</a>.</span><span>Test-centre figures: DVSA, Open Government Licence v3.0. © {TODAY[:4]} PullAway.</span></div>
</div></footer>
<div class="mbar" id="mbar"><a class="btn btn-go" href="#bk" data-book>Check postcode</a><a class="btn btn-line" href="{WA_LINK}" rel="noopener">WhatsApp</a><a class="btn btn-line" href="tel:{G.PHONE_TEL}">Call</a></div>
<script src="/assets/learn.js?v={TODAY}" defer></script>
</body></html>
"""


def crumbs_ld(crumbs, path):
    items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or path)} for i, (n, u) in enumerate(crumbs)]
    return {"@type": "BreadcrumbList", "itemListElement": items}


def faq_ld(qa):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qa]}


def service_ld(name, area, path, kind="Driving lessons"):
    return {"@type": "Service", "@id": SITE + path + "#service", "name": name, "serviceType": kind, "url": SITE + path,
            "provider": {"@type": "DrivingSchool", "@id": "https://www.drivesq.co.uk/#school", "name": "DriveSQ", "url": G.DRIVESQ, "telephone": G.PHONE_TEL},
            "areaServed": {"@type": "Place", "name": area},
            "offers": {"@type": "Offer", "price": str(P["hour"]), "priceCurrency": "GBP", "description": "One hour, manual or automatic", "url": SITE + path}}


def write(path, body, priority=0.6):
    d = os.path.join(ROOT, path.strip("/")); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(body)
    PAGES.append((path, priority))


def chips(items): return '<ul class="chips rv">' + "".join(f'<li><a href="{u}">{esc(n)}</a></li>' if u else f"<li><span>{esc(n)}</span></li>" for n, u in items) + "</ul>"


def pcs_text(pcs): return ", ".join(pcs[:-1]) + (" and " if len(pcs) > 1 else "") + pcs[-1]


def common_faq(place, near):
    mi, k = near[0]; c = G.CENTRES[k]; s = CS[k]
    return [
        (f"How much are driving lessons in {place}?", f"{money(P['hour'])} an hour for manual or automatic. Lessons are {P['min_hours']} hours minimum, so a first lesson is {money(P['hour'] * P['min_hours'])}. A 10-hour block is {money(P['block10'])}. These are DriveSQ's prices and they are the same here as on drivesq.co.uk."),
        (f"Which test centre will I use if I learn in {place}?", f"Most learners here use {c['name']}, about {mi} mile{'s' if mi != 1 else ''} away. From April 2025 to March 2026 its pass rate was {s['p']}% across {num(s['n'])} tests (DVSA figures). You can choose a different centre, and your instructor will tell you honestly which one suits you."),
        ("Is there a minimum lesson length?", f"Yes. Every lesson is at least {P['min_hours']} hours, so the smallest booking is {money(P['hour'] * P['min_hours'])}. One hour leaves too little driving time once you have been picked up and settled in. You can book longer lessons if you want to progress faster."),
        ("What if I need to cancel or move a lesson?", f"It is free if you give more than 24 hours' notice before the lesson starts. With less than 24 hours' notice, or if you do not turn up, DriveSQ charges for the time reserved at {money(P['hour'])} for each hour booked. These are DriveSQ's terms, and the same terms apply to bookings made here. See the <a href='/terms/'>terms and conditions</a>."),
        ("Do I pay anything on this website?", "No. PullAway never takes a payment. You send a booking request, DriveSQ contacts you, and you pay DriveSQ or your instructor directly."),
        ("Who gives the lessons?", f"DriveSQ, a Greater Manchester driving school. PullAway is owned by DriveSQ, and every booking made here goes straight to the DriveSQ office. You can read about the school at <a href='{G.DRIVESQ}'>drivesq.co.uk</a>."),
        ("Can I learn in an automatic?", f"Yes. Automatic and manual lessons are the same price, {money(P['hour'])} an hour. At {c['name']} the pass rate in automatic cars was {s['auto']}% in the same year, compared with {s['p']}% overall."),
        ("How soon can I start?", "It depends on instructor diaries in your area, so we do not promise a date on this page. Send your postcode and best times and DriveSQ will tell you the earliest real start date."),
        ("Will I be picked up from home?", "Yes, from your home, work, college or university, as long as it is in the postcode you book for. Tell us in the notes if you want a different pick-up point."),
        ("Can I ask for a female instructor?", "Yes, write it in the notes when you book. DriveSQ will tell you honestly whether a female instructor is free in your area and how long the wait is."),
    ]


# ---------------------------------------------------------------- pages
# One link from each PullAway page to the DriveSQ page on the same subject. DriveSQ owns PullAway and gives the lessons, so its page is the fuller source.
DSQ_SITE = "https://www.drivesq.co.uk/"
DSQ_MORE = {"automatic-driving-lessons": ("automatic-driving-lessons-manchester.html", "automatic driving lessons in Manchester", "The month-by-month share of learners asking for automatic, and the automatic pass rate at every Greater Manchester test centre, are on DriveSQ's"),
            "intensive-driving-courses": ("https://sqdrivingschool.com/intensive.html", "intensive driving course Manchester", "The test waiting time at every Greater Manchester centre, the best month to take a test and pass rates by age are on SQ Driving School's (also owned by DriveSQ)"),
            "female-driving-instructors": ("female-driving-instructor-manchester.html", "female driving instructors in Manchester", "DriveSQ gives these lessons. How to ask for a female instructor, and the areas covered, are on DriveSQ's"),
            "driving-instructors": ("driving-instructor-manchester.html", "driving instructors in Manchester", "DriveSQ's instructors give every lesson booked here. Read about them on DriveSQ's"),
            "manual-driving-lessons": ("manual-driving-lessons-manchester.html", "manual driving lessons in Manchester", "Manual pass rates at every Greater Manchester test centre, and DriveSQ's manual lesson prices, are on DriveSQ's"),
            "nervous-drivers": ("nervous-driver-lessons-manchester.html", "lessons for nervous drivers in Manchester", "How DriveSQ paces lessons for nervous learners is on DriveSQ's"),
            "refresher-driving-lessons": ("refresher-driving-lessons-manchester.html", "refresher driving lessons in Manchester", "What a DriveSQ refresher covers, and its prices, are on DriveSQ's"),
            "pass-plus": ("pass-plus-manchester.html", "Pass Plus in Manchester", "The six Pass Plus modules and DriveSQ's price are on DriveSQ's")}
DSQ_BORO = {k: (f"driving-lessons-{k}.html", f"driving lessons in {k.capitalize()}") for k in ("manchester", "salford", "trafford", "stockport", "tameside", "oldham", "rochdale", "bury", "bolton")}


def dsq_note(page, label, lead):
    return f'<div class="note rv"><b>More from DriveSQ:</b> {lead} <a href="{page if page.startswith("http") else DSQ_SITE + page}">{label}</a> page.</div>'


def build_town(t):
    b = G.BOROUGHS[t["borough"]]; path = turl(t); name = t["name"]; near = nearest(t["lat"], t["lon"]); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]
    crumbs = [("PullAway", "/"), (f"{b['name']}", burl(t["borough"])), (name, None)]
    title = f"Driving Lessons in {name} | {money(P['hour'])} an Hour | PullAway"
    desc = f"Book driving lessons in {name} ({', '.join(t['pcs'])}). {money(P['hour'])} an hour, manual or automatic, with a DriveSQ instructor. Nearest test centre: {c['name']}, {s['p']}% pass rate. Check your postcode."
    qa = common_faq(name, near) + [(f"Which roads will I drive on in {name}?", "Early lessons use " + t["spots"][0][0].lower() + t["spots"][0][1:] + ". As you improve you move on to " + ", ".join(r[0] for r in t["roads"][:3]) + ". Your instructor chooses the route to match what you are ready for."),
                                   (f"What do learners find hardest in {name}?", t["watch"] + " Your instructor covers this before you meet it on a test route.")]
    sib = [x for x in G.T if x["borough"] == t["borough"] and x["slug"] != t["slug"]]
    roads = "".join(f"<li class=rv><b>{esc(r)}</b><span>{esc(w)}</span></li>" for r, w in t["roads"])
    body = head(title, desc, path, [service_ld(f"Driving lessons in {name}", name, path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons in <em>{esc(name)}</em>", f"{esc(t['feel'][0].upper() + t['feel'][1:])}. Enter your postcode to check we cover your street, then book in about a minute.",
                 [f"{money(P['hour'])} an hour, manual or automatic", "Picked up from your door", "No payment to book"])
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{P['hour']}" data-pre="£">£{P['hour']}</div><div class="stat-l">an hour, manual or automatic</div></div>
<div class="card rv d1"><div class="stat" data-count="{s['p']}" data-suf="%">{s['p']}%</div><div class="stat-l">pass rate at {esc(c['name'])}, the nearest test centre</div></div>
<div class="card rv d2"><div class="stat" data-count="{mi}">{mi}</div><div class="stat-l">mile{'s' if mi != 1 else ''}, roughly, from {esc(name)} to that centre</div></div>
<div class="card rv d3"><div class="stat" data-count="{s['n']}">{num(s['n'])}</div><div class="stat-l">tests taken there, April 2025 to March 2026</div></div></div>""", "soft")
    body += sec(h(f"Learning to drive in {name}", f"The roads you will learn on in {esc(name)}", esc(b["learn"])) + f"""
<div class="grid g2c" style="margin-top:24px;align-items:start"><ol class="rd">{roads}</ol>
<div><div class="card rv"><h3>Where early lessons happen</h3><p>{esc(t['spots'][0])}, and {esc(t['spots'][1][0].lower() + t['spots'][1][1:])}. These are calmer places to learn moving off, stopping, steering and junctions before you meet heavier traffic.</p></div>
<div class="note warn rv" style="margin-top:16px"><b>What catches learners out here:</b> {esc(t['watch'])}</div>
<p class="fine rv">Postcode districts covered from this page: {esc(pcs_text(t['pcs']))}. Routes are chosen by your instructor on the day and depend on traffic and what you are ready for.</p></div></div>""")
    body += sec(h("Prices", f"What driving lessons cost in {esc(name)}", "Clear prices, the same for manual and automatic.") + '<div style="margin-top:20px" class="narrow">' + price_table(True) + "</div>", "soft", "prices")
    body += sec(h("Your driving test", f"Test centres near {esc(name)}", f"The two centres closest to {esc(name)}, with the DVSA's own figures.") + '<div style="margin-top:22px">' + centre_cards(near) + "</div>")
    body += HOW
    body += sec(h("Your first lessons", f"What the first few lessons look like in {esc(name)}") + f"""<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>Lesson one</h3><p>Your instructor picks you up and drives you to a quiet spot such as {esc(t['spots'][0][0].lower() + t['spots'][0][1:])}. You learn the controls, moving off and stopping.</p></div>
<div class="card rv d1"><h3>The next few</h3><p>Junctions, turning and meeting traffic on local roads, then short stretches of {esc(low(t['roads'][-1][0]))}.</p></div>
<div class="card rv d2"><h3>Building up</h3><p>{esc(t['roads'][0][0])} and {esc(t['roads'][1][0])}, roundabouts, manoeuvres and independent driving, at the pace you are ready for.</p></div></div>""")
    body += PORTAL
    near_links = [(f"{dict(LESSONS)[sl]} in {name}", lturl(sl, t)) for sl in TOWN_LESSONS] + [(f"Which test centre for {name}?", wcurl(t)), (f"Hard junctions near {G.CENTRES[nearest(t['lat'], t['lon'], 1)[0][1]]['name']} test centre", jxurl(nearest(t['lat'], t['lon'], 1)[0][1]))] + [(pl[1][0].upper() + pl[1][1:], plurl(pl)) for pl in M.PLACES if pl[5] == t["slug"]] + [(n[1], nurl(n)) for n in M.N if n[2] == t["slug"]] + [(x["name"], turl(x)) for x in sib] + [(f"{pc} postcode", purl(pc)) for pc in t["pcs"] if pc in POSTCODE_PAGES] + [(f"All of {b['name']}", burl(t["borough"])), (f"{c['name']} test centre", curl(ck))]
    body += sec(h("Nearby", f"Other areas near {esc(name)}") + chips(near_links), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.8)


def build_borough(k):
    b = G.BOROUGHS[k]; path = burl(k); name = b["name"]; towns = [t for t in G.T if t["borough"] == k]
    lat = sum(t["lat"] for t in towns) / len(towns); lon = sum(t["lon"] for t in towns) / len(towns); near = nearest(lat, lon)
    inb = [(0, ck) for ck, c in G.CENTRES.items() if c["borough"] == k]
    show = inb + [n for n in near if n[1] not in [x[1] for x in inb]][: max(0, 2 - len(inb))]
    pcs = sorted({pc for t in towns for pc in t["pcs"]}, key=lambda x: (re.sub(r"\d", "", x), int(re.sub(r"\D", "", x))))
    crumbs = [("PullAway", "/"), (name, None)]
    title = f"Driving Lessons in {name} | Every Town, {money(P['hour'])} an Hour | PullAway"
    desc = f"Driving lessons across {name}: {', '.join(t['name'] for t in towns[:4])} and more. {money(P['hour'])} an hour, manual or automatic, with DriveSQ instructors. Check your postcode and book."
    qa = common_faq(name, near) + [(f"Which parts of {name} do you cover?", "All of it: " + ", ".join(t["name"] for t in towns) + f". That is postcode districts {pcs_text(pcs)}.")]
    body = head(title, desc, path, [service_ld(f"Driving lessons in {name}", name, path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons in <em>{esc(name)}</em>", esc(b["blurb"]) + " Enter your postcode to check we cover your street.",
                 [f"{money(P['hour'])} an hour, manual or automatic", f"{len(towns)} towns and areas covered", "No payment to book"])
    cards = "".join(f'<a class="card rv d{i % 3}" href="{turl(t)}"><h3>{esc(t["name"])}</h3><p>{esc(t["feel"][0].upper() + t["feel"][1:])}. Postcodes {esc(", ".join(t["pcs"]))}.</p></a>' for i, t in enumerate(towns))
    body += sec(h(f"{name} areas", f"Choose your part of {esc(name)}", esc(b["learn"])) + f'<div class="grid g3c" style="margin-top:22px">{cards}</div>', "", "areas")
    body += sec(h("Prices", f"What driving lessons cost in {esc(name)}") + '<div style="margin-top:20px" class="narrow">' + price_table(True) + "</div>", "soft", "prices")
    body += sec(dsq_note(*DSQ_BORO[k], ("Prices, the full cost to pass, a postcode test centre tool and real pass rates for all 9 test centres are on DriveSQ's" if k == "manchester" else f"Prices and pass rates for the test centres near {esc(name)} are on DriveSQ's")))
    body += sec(h("Your driving test", f"Test centres for {esc(name)} learners", "Pass rates published by the DVSA.") + '<div style="margin-top:22px">' + centre_cards(show) + "</div>")
    body += HOW + PORTAL
    body += sec(h("Postcodes", f"Postcode districts we cover in {esc(name)}") + chips([(pc, purl(pc) if pc in POSTCODE_PAGES else None) for pc in pcs]) +
                h("Other boroughs", "Elsewhere in Greater Manchester") + chips([(x["name"], burl(kk)) for kk, x in G.BOROUGHS.items() if kk != k]), "soft")
    body += sec(h("Lessons", f"Kinds of lesson in {esc(name)}") + chips([(f"{dict(LESSONS)[sl]} in {name}", lburl(sl, k)) for sl in BOROUGH_LESSONS]) +
                h("Smaller areas", f"Neighbourhoods in {esc(name)}") + chips([(n[1], nurl(n)) for n in M.N if G.TOWNS[n[2]]["borough"] == k]) +
                h("Hospitals, colleges and workplaces", f"Lessons near where you work or study in {esc(name)}") + chips([(pl[1][0].upper() + pl[1][1:], plurl(pl)) for pl in M.PLACES if G.TOWNS[pl[5]]["borough"] == k]))
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.9)


def build_postcode(d):
    o = OUT[d]; t = D2T[d]; b = G.BOROUGHS[t["borough"]]; path = purl(d); near = nearest(o["latitude"], o["longitude"]); mi, ck = near[0]; c = G.CENTRES[ck]; s = CS[ck]
    gm = {x["name"] for x in G.BOROUGHS.values()}; outside = [a for a in o["admin_district"] if a not in gm]
    wards = [w for w in o["admin_ward"]]
    crumbs = [("PullAway", "/"), (b["name"], burl(t["borough"])), (t["name"], turl(t)), (d, None)]
    lead_w = ", ".join(wards[:3])
    title = f"Driving Lessons in {d} ({t['name']}) | {money(P['hour'])} an Hour | PullAway"
    desc = f"Driving lessons in the {d} postcode: {lead_w}. {money(P['hour'])} an hour, manual or automatic. Nearest test centre {c['name']} ({s['p']}% pass rate). Check your full postcode and book."
    qa = [(f"Do you cover every street in {d}?", f"We cover the {d} district in {b['name']}: {', '.join(wards)}." + (f" Parts of {d} are in {' and '.join(outside)}; type your full postcode and we will confirm." if outside else " Type your full postcode in the box and we will confirm straight away."))] + common_faq(d, near)[:8]
    pre = re.sub(r"\d", "", d); sibs = [x for x in POSTCODE_PAGES if x != d and (re.sub(r"\d", "", x) == pre or D2T[x]["borough"] == t["borough"])][:16]
    body = head(title, desc, path, [service_ld(f"Driving lessons in {d}", f"{d}, {b['name']}", path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons in <em>{d}</em>", f"{d} covers {esc(lead_w)}{' and nearby' if len(wards) > 3 else ''}. Finish your postcode below to check your street and book.",
                 [f"{money(P['hour'])} an hour, manual or automatic", f"Nearest test centre: {c['name']}", "No payment to book"], pc=d)
    body += sec(h(f"The {d} postcode", f"Where {d} is, and who we teach there", f"{d} is a postcode district in {esc(b['name'])}. It takes in these council wards:") + chips([(w, None) for w in wards]) + f"""
<div class="grid g2c" style="margin-top:24px;align-items:start"><div class="card rv"><h3>Roads learners in {d} use</h3><p>Lessons in {d} are run from the {esc(t['name'])} area, so you will get to know {esc(', '.join(r[0] for r in t['roads'][:3]))}. {esc(t['watch'])}</p><p style="margin-top:10px"><a href="{turl(t)}">Read the full {esc(t['name'])} guide</a></p></div>
<div class="card rv d1"><h3>Pick-up in {d}</h3><p>Your instructor collects you from your home, work or college anywhere in the district. Early lessons start on quieter streets close to where you live, so no time is lost driving across town.</p></div></div>""")
    body += sec(h("Your driving test", f"Test centres nearest to {d}") + '<div style="margin-top:22px">' + centre_cards(near) + "</div>", "soft")
    body += sec(h("Prices", f"What driving lessons cost in {d}") + '<div style="margin-top:20px" class="narrow">' + price_table(True) + "</div>", "", "prices")
    body += HOW + PORTAL
    body += sec(h("Nearby postcodes", "Other postcode districts nearby") + chips([(x, purl(x)) for x in sibs] + [(t["name"], turl(t)), (b["name"], burl(t["borough"]))]), "soft")
    body += faq_block(qa) + cta(d) + footer()
    write(path, body, 0.6)


def build_centre(k):
    c = G.CENTRES[k]; s = CS[k]; path = curl(k); name = c["name"]; b = G.BOROUGHS[c["borough"]]
    served = [t for t in G.T if nearest(t["lat"], t["lon"], 1)[0][1] == k]
    crumbs = [("PullAway", "/"), ("Test centres", "/driving-test-centres/"), (name, None)]
    diff = round(s["p"] - NAT, 1); ch = round(s["p"] - s["pp"], 1)
    title = f"{name} Driving Test Centre: {s['p']}% Pass Rate ({YR.replace('-', '/')}) | PullAway"
    desc = f"{name} driving test centre pass rate: {s['p']}% from {num(s['n'])} tests, April 2025 to March 2026 (DVSA). First attempts {s['first']}%, automatic {s['auto']}%. Lessons nearby from {money(P['hour'])} an hour."
    qa = [(f"What is the pass rate at {name} test centre?", f"{s['p']}% from April 2025 to March 2026, across {num(s['n'])} car tests. The year before it was {s['pp']}% across {num(s['pn'])} tests. The national figure for the latest year is {NAT}%. Source: DVSA, published on GOV.UK."),
          (f"Is {name} an easy test centre?", f"No centre is easy. {name}'s pass rate is {abs(diff)} points {'above' if diff > 0 else 'below'} the national figure, but the result depends on how ready you are, not on the building. Learners who know the local roads do better, which is why lessons near your test centre matter."),
          (f"What is the automatic pass rate at {name}?", f"{s['auto']}% across {num(s['auton'])} automatic tests in the same year, compared with {s['p']}% for all cars."),
          (f"What is the first-time pass rate at {name}?", f"{s['first']}% of first attempts passed, across {num(s['firstn'])} first-attempt tests."),
          (f"Where is {name} test centre?", (f"{esc(c['addr'])}. " if c["addr"] else f"It is in {b['name']}. ") + "Always check the address on your DVSA booking confirmation, because centres do move."),
          (f"Can I take lessons near {name} test centre?", f"Yes. DriveSQ instructors teach in {', '.join(t['name'] for t in served[:5]) if served else b['name']}. Lessons are {money(P['hour'])} an hour, manual or automatic. Enter your postcode above to check.")]
    body = head(title, desc, path, [{"@type": "Place", "name": f"{name} driving test centre", **({"address": c["addr"]} if c["addr"] else {}), "geo": {"@type": "GeoCoordinates", "latitude": c["lat"], "longitude": c["lon"]}}, crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"<em>{esc(name)}</em> driving test centre", f"Pass rate {s['p']}% from {num(s['n'])} tests in the year to March 2026. Learning nearby? Check your postcode and book lessons with a DriveSQ instructor.",
                 ["Official DVSA figures", f"Lessons from {money(P['hour'])} an hour", "No payment to book"])
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{s['p']}" data-suf="%">{s['p']}%</div><div class="stat-l">overall pass rate ({num(s['n'])} tests)</div><div class="bar"><i data-w="{s['p']}"></i></div></div>
<div class="card rv d1"><div class="stat" data-count="{s['first']}" data-suf="%">{s['first']}%</div><div class="stat-l">first attempts ({num(s['firstn'])} tests)</div><div class="bar"><i data-w="{s['first']}"></i></div></div>
<div class="card rv d2"><div class="stat" data-count="{s['auto']}" data-suf="%">{s['auto']}%</div><div class="stat-l">automatic cars ({num(s['auton'])} tests)</div><div class="bar"><i data-w="{s['auto']}"></i></div></div>
<div class="card rv d3"><div class="stat" data-count="{NAT}" data-suf="%">{NAT}%</div><div class="stat-l">national pass rate, same year</div><div class="bar"><i data-w="{NAT}"></i></div></div></div>
<p class="fine rv">All figures on this page: DVSA car driving test data by test centre, April 2025 to March 2026 unless stated, published on GOV.UK under the Open Government Licence v3.0.</p>""", "soft")
    yrs = "".join(f"<tr><td>{y.replace('-', ' to 20')}</td><td class=n>{p}%</td><td class=n>{num(n)}</td></tr>" for y, p, n in reversed(s["years"]))
    extra = []
    if s["m"] and s["f"]: extra.append(f"Men passed {s['m']}% of tests and women {s['f']}%.")
    if s["best"]: extra.append(f"By age, {s['best']['age']}-year-olds had the highest pass rate at {s['best']['p']}% ({num(s['best']['n'])} tests).")
    if s["bm"] and s["wm"]: extra.append(f"The best month was {s['bm']['mo']} ({s['bm']['p']}%) and the lowest was {s['wm']['mo']} ({s['wm']['p']}%).")
    body += sec(h("The figures", f"{esc(name)} pass rates, year by year", f"The latest rate is {abs(ch)} points {'higher' if ch > 0 else 'lower'} than the year before. " + " ".join(extra)) +
                f'<div style="margin-top:20px" class="narrow"><div class="tbl rv"><table><thead><tr><th>Year (April to March)</th><th class="n">Pass rate</th><th class="n">Tests</th></tr></thead><tbody>{yrs}</tbody></table></div></div>')
    if served:
        body += sec(h("Lessons nearby", f"Areas where {esc(name)} is the nearest centre", "Learn on the roads around your test centre.") + f'<div class="grid g3c" style="margin-top:22px">' +
                    "".join(f'<a class="card rv d{i % 3}" href="{turl(t)}"><h3>{esc(t["name"])}</h3><p>Postcodes {esc(", ".join(t["pcs"]))}. {money(P["hour"])} an hour.</p></a>' for i, t in enumerate(served)) + "</div>", "soft")
    body += HOW + PORTAL
    body += sec(h("Other centres", "Other Greater Manchester test centres") + chips([(f"{x['name']} ({CS[kk]['p']}%)", curl(kk)) for kk, x in G.CENTRES.items() if kk != k]))
    body += sec(h("More figures", f"{esc(name)} by age and month") + chips([(f"Hard junctions near {name} test centre", jxurl(k)), (f"{name} pass rates by age and month", bturl(k))] + [(f"Which test centre for {t['name']}?", wcurl(t)) for t in served]), "soft")
    body += faq_block(qa) + cta(f"the {name} area") + footer()
    write(path, body, 0.8)


def build_centres_index():
    path = "/driving-test-centres/"; crumbs = [("PullAway", "/"), ("Test centres", None)]
    ks = sorted(G.CENTRES, key=lambda k: -CS[k]["p"]); top = ks[0]; low = ks[-1]
    title = f"Greater Manchester Driving Test Centres: Pass Rates {YR.replace('-', '/')} | PullAway"
    desc = f"Pass rates for all {len(ks)} driving test centres we cover in Greater Manchester, from DVSA data. Highest: {G.CENTRES[top]['name']} {CS[top]['p']}%. Lowest: {G.CENTRES[low]['name']} {CS[low]['p']}%. National: {NAT}%."
    qa = [("Which Greater Manchester test centre has the highest pass rate?", f"Of the {len(ks)} centres on this page, {G.CENTRES[top]['name']} had the highest pass rate from April 2025 to March 2026: {CS[top]['p']}% across {num(CS[top]['n'])} tests."),
          ("Which has the lowest?", f"{G.CENTRES[low]['name']}, at {CS[low]['p']}% across {num(CS[low]['n'])} tests."),
          ("Should I travel to a centre with a higher pass rate?", "Usually not. A pass rate describes the people who took their test there. Learners do best on roads they have practised on, so the centre nearest to where you learn is normally the right one."),
          ("Why are some centres missing?", "Hyde, Failsworth, Middleton and Salford no longer have test centres. Atherton is in the borough of Wigan, which PullAway does not cover.")]
    rows = "".join(f'<tr><td><a href="{curl(k)}">{esc(G.CENTRES[k]["name"])}</a></td><td class=n>{CS[k]["p"]}%</td><td class=n>{CS[k]["first"]}%</td><td class=n>{CS[k]["auto"]}%</td><td class=n>{num(CS[k]["n"])}</td></tr>' for k in ks)
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Greater Manchester <em>test centres</em>", f"Pass rates for the {len(ks)} driving test centres in the eight boroughs we cover, taken from the DVSA's own figures.",
                 ["Official DVSA figures", "Year to March 2026", f"National rate {NAT}%"])
    body += sec(h("Compare", "Pass rates by test centre", "Highest first. Tap a centre for its full figures.") + f'<div style="margin-top:20px"><div class="tbl rv"><table><thead><tr><th>Test centre</th><th class="n">Pass rate</th><th class="n">First attempts</th><th class="n">Automatic</th><th class="n">Tests</th></tr></thead><tbody>{rows}<tr><td><b>National</b></td><td class=n>{NAT}%</td><td class=n></td><td class=n></td><td class=n>{num(dvsa["national"]["years"][YR]["n"])}</td></tr></tbody></table></div><p class="fine rv">DVSA car driving test data by test centre, April 2025 to March 2026, published on GOV.UK under the Open Government Licence v3.0.</p></div>')
    body += HOW + faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


LESSON_COPY = {
    "automatic-driving-lessons": dict(h1="<em>Automatic</em> driving lessons in Greater Manchester", kind="Automatic driving lessons",
        lead=f"No clutch and no gears to change. Automatic lessons are {money(P['hour'])} an hour, the same as manual. Check your postcode to book.",
        intro="In an automatic the car changes gear for you, so you can give all your attention to the road. Many learners reach test standard in fewer hours. The licence you get only covers automatic cars, so think about what you will drive afterwards. More learners are choosing it: DriveSQ, which owns PullAway and gives the lessons, counted 44% of its Greater Manchester enquiries asking for automatic between late August and December 2026, up from 30% in September.",
        points=[("Same price as manual", f"{money(P['hour'])} an hour, with the same block and intensive prices."), ("Easier in heavy traffic", "No stalling at lights or on hills, which helps on busy Greater Manchester roads."), ("An automatic-only licence", "If you pass in an automatic you cannot drive a manual car until you pass a manual test."), ("Electric cars are automatic", "If you expect to drive an electric car, an automatic licence covers it.")],
        qa=[("Is the automatic test easier to pass?", "The figures say no. At every Greater Manchester centre on this site the automatic pass rate is lower than the overall rate. The driving is simpler, but the test standard is the same."), ("Can I switch from manual to automatic part-way through?", "Yes. Tell DriveSQ and they will match you with an automatic instructor. The hours you have already done still count towards your skills.")], auto=True),
    "intensive-driving-courses": dict(h1="<em>Intensive</em> and crash driving courses in Greater Manchester", kind="Intensive driving course",
        lead=f"Learn in days or weeks, not months. Courses from {money(P['int10'])} for 10 hours. Check your postcode to book.",
        intro="An intensive course packs your lessons into a short period, often several hours a day. It suits people with a test date coming up, a job that needs a licence, or time off to focus. It is hard work, and it only helps if a test slot is available at the end.",
        points=[("10 hours", f"{money(P['int10'])}. For learners who are close to test standard and need polish."), ("20 hours", f"{money(P['int20'])}. For learners with some experience."), ("30 hours", f"{money(P['int30'])}. For learners with a little experience who want to finish quickly."), ("40 hours", f"{money(P['int40'])}. For complete beginners.")],
        qa=[("Is a crash course the same as an intensive course?", "Yes. 'Crash course', 'fast-track course' and 'intensive course' all mean the same thing: your lesson hours packed into days or weeks."), ("Does the price include the driving test?", "No. The DVSA test fee is paid to the DVSA when the test is booked. The course price covers your tuition hours."), ("Can you guarantee a test date at the end?", "No, and nobody honestly can. Test dates are released by the DVSA. DriveSQ will tell you what is realistic before you pay for anything."), ("How many hours do I need?", "It depends on what you can already do. Say how much driving you have done when you book and DriveSQ will recommend a course length.")], auto=False),
    "refresher-driving-lessons": dict(h1="<em>Refresher</em> and motorway lessons", kind="Refresher driving lessons",
        lead=f"Already have a licence? Get your confidence back, or learn the motorway properly. {money(P['hour'])} an hour. Check your postcode to book.",
        intro="Refresher lessons are for people who passed but have not driven for a while, have moved to the UK, or want help with one thing such as parking or roundabouts. Motorway lessons take you on to the M60, M62 or M56 with an instructor beside you.",
        points=[("Not driven for years", "Start on quiet roads and build back up at your own pace."), ("New to UK roads", "Roundabouts, lanes, signs and speed limits explained and practised."), ("Motorway driving", "Joining, lane discipline, overtaking, smart-motorway signs and leaving safely."), ("One thing you avoid", "Parallel parking, night driving, city-centre driving: choose what you want to fix.")],
        qa=[("Do I need my own car?", "No. Lessons are in the instructor's dual-controlled car. If you want to practise in your own car, ask when you book."), ("How many refresher lessons will I need?", "Many people need between two and six hours. Your instructor will tell you honestly after the first lesson.")], auto=False),
    "nervous-drivers": dict(h1="Driving lessons for <em>nervous</em> learners", kind="Driving lessons for nervous drivers",
        lead=f"Calm, patient lessons at your pace, {money(P['hour'])} an hour. Tell us you are nervous when you book and we match you with the right instructor.",
        intro="Feeling nervous about driving is normal, and it is one of the most common things learners tell DriveSQ. Lessons start somewhere quiet, nothing is rushed, and you only move on to busier roads when you say you are ready.",
        points=[("You set the pace", "No busy roads until you are ready for them."), ("Quiet places first", "Early lessons happen on calm residential streets near where you live."), ("Dual controls", "Your instructor can brake at any time, so you are never on your own."), ("Say it when you book", "Write that you are nervous in the notes and DriveSQ will choose an instructor who is known for patience.")],
        qa=[("I failed before and lost my confidence. Can you help?", "Yes. Tell us what went wrong and your instructor will rebuild from there, starting with the parts you find hardest."), ("Would an automatic be better for me?", "For many nervous learners, yes, because there is less to think about. The price is the same, so you can choose freely.")], auto=False),
    "female-driving-instructors": dict(h1="<em>Female</em> driving instructors in Greater Manchester", kind="Driving lessons with a female instructor",
        lead=f"Prefer to learn with a woman? Ask when you book. {money(P['hour'])} an hour, manual or automatic.",
        intro="Many learners prefer a female instructor, for comfort, faith or family reasons. DriveSQ takes these requests every week. Availability changes by area and by gearbox, so we do not promise it on this page: we tell you the truth for your postcode.",
        points=[("Ask in the notes", "Write 'female instructor please' in the last step of the booking form."), ("An honest answer", "DriveSQ will tell you whether a female instructor is free in your area, and the wait if there is one."), ("Same price", f"{money(P['hour'])} an hour. No extra charge for the request."), ("Your choice", "If the wait is too long you can choose to start with another instructor or to wait.")],
        qa=[("Do you have female instructors in every area?", "Not in every postcode at every time. Send your postcode and DriveSQ will tell you what is available now."), ("Can I ask for a female instructor for my daughter?", "Yes. Parents often book for a son or daughter. Put the learner's name and your contact number on the form.")], auto=False),
}


def build_lesson(slug, label):
    L = LESSON_COPY[slug]; path = f"/{slug}/"; crumbs = [("PullAway", "/"), (label, None)]
    near = [(0, "west-didsbury")]
    title = f"{label} in Greater Manchester | From {money(P['hour'] if slug != 'intensive-driving-courses' else P['int10'])} | PullAway"
    desc = re.sub(r"<[^>]+>", "", L["lead"])[:155]
    qa = L["qa"] + [x for x in common_faq("Greater Manchester", [(4, "west-didsbury")]) if x[0].startswith(("Is there a minimum", "What if I need to cancel", "Do I pay", "Who gives", "How soon", "Will I be"))]
    body = head(title, desc, path, [service_ld(label, "Greater Manchester", path, L["kind"]), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, L["h1"], L["lead"], ["Nine boroughs covered", "Picked up from your door", "No payment to book"])
    body += sec(h(label, "What to expect", esc(L["intro"])) + '<div class="grid g4c" style="margin-top:22px">' + "".join(f'<div class="card rv d{i}"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for i, (a, b) in enumerate(L["points"])) + "</div>")
    if slug in DSQ_MORE:
        body += sec(dsq_note(*DSQ_MORE[slug]))
    if L["auto"]:
        rows = "".join(f'<tr><td><a href="{curl(k)}">{esc(c["name"])}</a></td><td class=n>{CS[k]["auto"]}%</td><td class=n>{CS[k]["p"]}%</td><td class=n>{num(CS[k]["auton"])}</td></tr>' for k, c in G.CENTRES.items())
        body += sec(h("The figures", "Automatic pass rates at local test centres", "April 2025 to March 2026, DVSA.") + f'<div style="margin-top:20px" class="narrow"><div class="tbl rv"><table><thead><tr><th>Test centre</th><th class="n">Automatic</th><th class="n">All cars</th><th class="n">Automatic tests</th></tr></thead><tbody>{rows}</tbody></table></div></div>', "soft")
    body += sec(h("Prices", "What it costs") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "" if L["auto"] else "soft", "prices")
    body += HOW + PORTAL
    body += sec(h("Areas", "Where we teach") + chips([(b["name"], burl(k)) for k, b in G.BOROUGHS.items()]) + (h(f"{label} by borough", "Choose your borough") + chips([(f"{label} in {b['name']}", lburl(slug, k)) for k, b in G.BOROUGHS.items()]) if slug in BOROUGH_LESSONS else "") + h("More", "Other kinds of lesson") + chips([(n, f"/{s}/") for s, n in LESSONS if s != slug]) + h("Guides", "Helpful reading") + chips([(g["title"], gurl(g)) for g in M.GUIDES[:6]]), "soft")
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


def build_prices():
    path = "/prices/"; crumbs = [("PullAway", "/"), ("Prices", None)]
    title = f"Driving Lesson Prices in Greater Manchester | {money(P['hour'])} an Hour | PullAway"
    desc = f"Driving lesson prices: {money(P['hour'])} an hour manual or automatic, 10-hour block {money(P['block10'])}, intensive courses from {money(P['int10'])}. The same prices as DriveSQ. No payment on this site."
    qa = [("Is automatic more expensive than manual?", f"No. Both are {money(P['hour'])} an hour."), ("Why is the first lesson two hours?", f"Lessons are {P['min_hours']} hours minimum because one hour leaves too little driving time once you have been picked up and settled in. Two hours is {money(P['hour'] * P['min_hours'])}."),
          ("Are there any booking fees?", "No. There is no booking fee and nothing is paid on this website."), ("Are there discounts?", "DriveSQ sometimes runs offers for new learners, NHS staff and students. Ask when DriveSQ contacts you and they will tell you what applies."),
          ("What else will I need to pay for?", "The DVSA charges separately for the theory test and the practical test. Those fees go to the DVSA, not to DriveSQ or PullAway. Check GOV.UK for the current amounts.")] + common_faq("Greater Manchester", [(4, "west-didsbury")])[3:6]
    body = head(title, desc, path, [service_ld("Driving lessons in Greater Manchester", "Greater Manchester", path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Driving lesson <em>prices</em>", f"{money(P['hour'])} an hour, manual or automatic, everywhere we cover. The same prices as DriveSQ, with nothing to pay on this site.", ["No booking fee", "Same price manual or automatic", "Pay DriveSQ, not this website"])
    body += sec(h("Prices", "Every price, in one table") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "", "prices")
    body += COMPARE
    body += HOW + PORTAL + faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


def build_terms():
    path = "/terms/"; crumbs = [("PullAway", "/"), ("Terms and conditions", None)]; h35 = money(P["hour"]); two = money(P["hour"] * P["min_hours"])
    title = "Terms and Conditions | PullAway, owned by DriveSQ"
    desc = f"Lessons booked through PullAway are provided by DriveSQ under DriveSQ's terms and conditions: {P['min_hours']}-hour minimum, 24 hours' notice to cancel, 14-day cooling-off on blocks."
    qa = [("Whose terms apply when I book on PullAway?", "DriveSQ's. PullAway is owned by DriveSQ, your booking request goes to DriveSQ, and DriveSQ instructors give the lessons. The full terms are on drivesq.co.uk."),
          ("Does PullAway take payment?", "No. Nothing is paid on this website.")]
    T = lambda head_, rows: '<div class="tbl rv"><table><thead><tr>' + "".join(f"<th>{esc(x)}</th>" for x in head_) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</tbody></table></div>"
    L = lambda items: '<ul class="rv">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Terms and <em>conditions</em>", "Lessons booked through PullAway are provided by DriveSQ, under DriveSQ's own terms and conditions. The main points are below, in plain English.",
                 ["The same terms as DriveSQ", f"{P['min_hours']}-hour minimum lesson", "No payment on this site"])
    body += sec('<div class="narrow">' + h("Whose terms", "These are DriveSQ's terms") + f"""<p class="rv">PullAway is owned by DriveSQ Driving School. When you send a booking request on this site it goes to DriveSQ, and your lessons are with a DriveSQ instructor. Your agreement is with DriveSQ, on DriveSQ's terms and conditions. By booking you confirm you have read and agree to them.</p>
<div class="note rv"><b>The full terms:</b> this page is a summary. The complete and current terms are at <a href="{G.DRIVESQ_TERMS}">drivesq.co.uk/terms.html</a>. If this summary and the full terms ever differ, the full DriveSQ terms apply.</div>
<h2 class="rv" style="margin-top:34px">Lesson length and price</h2>""" + L([f"Every lesson is at least {P['min_hours']} hours. The smallest booking is {two}.", f"Lessons are {h35} an hour, manual or automatic. Intensive course hours are {money(P['int_hour'])} each.", "PullAway does not take payment. You pay DriveSQ, or your instructor, as explained below."]) +
        '<h2 class="rv" style="margin-top:34px">Cancelling or moving a lesson</h2>' + T(["Notice given", "Charge"], [["More than 24 hours before the lesson", "No charge. The lesson is moved free of charge."], ["Less than 24 hours before the lesson", f"Charged for the time reserved: {h35} for each hour booked (a 2-hour lesson is {two})."], ["You do not turn up, with no contact", f"Charged for the time reserved: {h35} for each hour booked."], ["Cancelled during the lesson", f"Charged for the time reserved: {h35} for each hour booked."]]) +
        L(["Tell your instructor directly, or WhatsApp DriveSQ on " + G.PHONE_SHOW + ".", "The 24 hours are counted from the lesson's start time, not from when the message is read.", "In a real emergency, such as a hospital stay or a bereavement, DriveSQ will use reasonable discretion and may ask for evidence.", "If DriveSQ or your instructor cancels with less than 24 hours' notice without good cause, your next lesson is free.", "Three or more late cancellations may end your booking. Unused block hours are refunded, less the lessons already taken.", "If you are late, the lesson still ends at the booked time and the full fee applies."]) +
        '<h2 class="rv" style="margin-top:34px">Refunds</h2>' + L(["You have 14 days from buying a block or package to cancel for a full refund, as long as no lessons have been taken.", f"After lessons have started, the lessons already taken are deducted at {h35} an hour and the rest is refunded.", "Refunds are made to the original payment method within 10 working days of being approved.", "Test fees, theory materials and bookings made with other companies on your behalf are not refunded.", "If DriveSQ cannot provide a suitable instructor in your area, unused lesson time is refunded in full."]) +
        '<h2 class="rv" style="margin-top:34px">Block bookings</h2>' + L(["Block hours must be used within 12 months of buying them.", "Block hours belong to the named learner and cannot be passed to someone else.", "If your instructor becomes unavailable, DriveSQ will try to give you a replacement within 7 days. Your unused paid hours are protected."]) +
        '<h2 class="rv" style="margin-top:34px">Who you pay</h2>' + L(["Money paid to the DriveSQ business account (the DriveSQ website, a DriveSQ payment link, or a bank transfer to DriveSQ) is DriveSQ's responsibility.", "Money paid directly to an instructor is a private arrangement between you and that instructor, and DriveSQ is not responsible for it.", "PullAway never takes or holds money."]) +
        '<h2 class="rv" style="margin-top:34px">What you need, and conduct in the car</h2>' + L(["You must be at least 17 and hold a valid UK provisional licence before your first lesson. Bring it to every lesson.", "You must be able to read a number plate from 20 metres, with glasses or contact lenses if you need them.", "You must be fit and legal to drive: sober, rested and not under the influence of anything.", "Your instructor can end a lesson if it is unsafe to continue, and the full lesson fee is charged.", "Phones are put away during lessons, and seatbelts are worn at all times.", "Abuse towards an instructor ends all bookings with no refund of unused hours."]) +
        f'<h2 class="rv" style="margin-top:34px">Questions</h2><p class="rv">WhatsApp or call DriveSQ on <a href="tel:{G.PHONE_TEL}">{G.PHONE_SHOW}</a>. The full terms also cover test bookings, liability and your data: read them at <a href="{G.DRIVESQ_TERMS}">drivesq.co.uk/terms.html</a>, and the <a href="{G.DRIVESQ_PRIVACY}">privacy notice</a>.</p><p class="fine rv">Summary checked against DriveSQ\'s terms on {TODAY}.</p></div>')
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.4)


def build_home():
    path = "/"; ks = sorted(G.CENTRES, key=lambda k: -CS[k]["p"])
    title = f"Driving Lessons in Greater Manchester | {money(P['hour'])} an Hour | PullAway"
    desc = f"Book driving lessons anywhere in Manchester, Salford, Trafford, Stockport, Tameside, Oldham, Rochdale, Bury and Bolton. {money(P['hour'])} an hour, manual or automatic, with DriveSQ instructors. Check your postcode."
    qa = common_faq("Greater Manchester", [(4, "west-didsbury")])[2:] + [("Which areas do you cover?", "Nine boroughs: " + ", ".join(b["name"] for b in G.BOROUGHS.values()) + ". We do not cover the borough of Wigan."),
        ("How much are lessons?", f"{money(P['hour'])} an hour for manual or automatic. A 10-hour block is {money(P['block10'])} and intensive courses start at {money(P['int10'])}. See the <a href='/prices/'>full price list</a>.")]
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": "PullAway", "url": SITE + "/", "logo": SITE + "/assets/icon-512.png", "telephone": G.PHONE_TEL,
           "parentOrganization": {"@type": "DrivingSchool", "@id": "https://www.drivesq.co.uk/#school", "name": "DriveSQ", "url": G.DRIVESQ}}
    web = {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "PullAway", "publisher": {"@id": SITE + "/#org"}}
    body = head(title, desc, path, [org, web, service_ld("Driving lessons in Greater Manchester", "Greater Manchester", path), faq_ld(qa)])
    body += hero([("Greater Manchester driving lessons", None)], "Driving lessons across <em>Greater Manchester</em>", f"Enter your postcode. We tell you if we cover your street, the price and your nearest test centre, then you book in about a minute.",
                 [f"{money(P['hour'])} an hour, manual or automatic", "Nine boroughs covered", "No payment to book"])
    names = [t["name"] for t in G.T]; mq = "".join(f"<span>{esc(n)}</span>" for n in names)
    body += f'<div class="marq" aria-hidden="true"><div>{mq}{mq}</div></div>'
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{P['hour']}" data-pre="£">£{P['hour']}</div><div class="stat-l">an hour, manual or automatic</div></div>
<div class="card rv d1"><div class="stat" data-count="{len(G.BOROUGHS)}">{len(G.BOROUGHS)}</div><div class="stat-l">boroughs covered</div></div>
<div class="card rv d2"><div class="stat" data-count="{len(G.T)}">{len(G.T)}</div><div class="stat-l">towns and areas with their own guide</div></div>
<div class="card rv d3"><div class="stat" data-count="{len(G.CENTRES)}">{len(G.CENTRES)}</div><div class="stat-l">local test centres, with official pass rates</div></div></div>""", "soft")
    cards = "".join(f'<a class="card rv d{i % 3}" href="{burl(k)}"><h3>{esc(b["name"])}</h3><p>{esc(b["blurb"])}</p></a>' for i, (k, b) in enumerate(G.BOROUGHS.items()))
    body += sec(h("Areas", "Choose your borough", "Each borough has a guide to its towns, the roads you will learn on and its nearest test centres.") + f'<div class="grid g3c" style="margin-top:22px">{cards}</div>', "", "areas")
    body += HOW
    body += sec(h("Lessons", "Every kind of lesson") + '<div class="grid g3c" style="margin-top:22px">' + "".join(f'<a class="card rv d{i % 3}" href="/{s}/"><h3>{esc(n)}</h3><p>{esc(re.sub("<[^>]+>", "", LESSON_COPY[s]["lead"]).split(". ")[0])}.</p></a>' for i, (s, n) in enumerate(LESSONS)) +
                f'<a class="card rv" href="/prices/"><h3>Prices</h3><p>{money(P["hour"])} an hour, blocks and intensive courses, in one clear table.</p></a></div>')
    body += sec(h("Prices", "Clear prices, shown up front", "No booking fee, and nothing to pay on this site.") + '<div style="margin-top:20px" class="narrow">' + price_table(True) + "</div>", "soft", "prices")
    body += sec(h("Your driving test", "Local test centres, with the real figures", f"National pass rate for the same year: {NAT}%.") + '<div style="margin-top:22px">' + centre_cards([(0, ks[0]), (0, ks[1])]) + "</div>" + chips([(f"{G.CENTRES[k]['name']} ({CS[k]['p']}%)", curl(k)) for k in ks] + [("Compare all centres", "/driving-test-centres/")]))
    body += PORTAL
    body += sec(h("Who we are", "Owned by DriveSQ, a real driving school", f"PullAway is owned and run by DriveSQ. Every booking made here goes to the DriveSQ office, and DriveSQ instructors give the lessons.") +
                f'<div class="contact rv"><a class="btn btn-go" href="{G.DRIVESQ}">Visit DriveSQ</a><a class="btn btn-line" href="{G.DRIVESQ_REVIEWS}">Read DriveSQ\'s reviews</a><a class="btn btn-line" href="/for-schools/">Run a driving school? See PullAway software</a></div>', "soft")
    body += PASSES
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(body); PAGES.append(("/", 1.0))


def build_js():
    sq = open("/home/user/sqdrivingschool/assets/js/sq.js", encoding="utf-8").read() if os.path.exists("/home/user/sqdrivingschool/assets/js/sq.js") else ""
    old = open(os.path.join(ROOT, "assets/learn.js"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "assets/learn.js")) else ""
    def pick(pat, text): m = re.search(pat, text); return m.group(1) if m else ""
    url = pick(r'sbUrl: "([^"]+)"', sq) or pick(r'sbUrl: "([^"]+)"', old); key = pick(r'sbKey: "([^"]+)"', sq) or pick(r'sbKey: "([^"]+)"', old); mail = pick(r'formspree: "([^"]+)"', sq) or pick(r'mail: "([^"]*)"', old)
    assert url and key, "booking settings not found (needs the SQ Driving School site checked out, or an existing assets/learn.js)"
    for d in COVER:
        t = D2T.get(d); COVER[d][5] = purl(d) if d in POSTCODE_PAGES else (turl(t) if t else "")
    js = open(os.path.join(ROOT, "tools/learn.tpl.js"), encoding="utf-8").read()
    js = (js.replace("__COVER__", json.dumps(COVER, separators=(",", ":"))).replace("__NOT__", json.dumps(G.NOT_COVERED_NOTE, separators=(",", ":")))
            .replace("__SBURL__", url).replace("__SBKEY__", key).replace("__MAIL__", mail).replace("__PRICE__", json.dumps({"hour": P["hour"], "min": P["min_hours"]})).replace("__WA__", G.WHATSAPP))
    assert not re.search(r"__[A-Z]+__", js), "placeholder left in learn.js"
    open(os.path.join(ROOT, "assets/learn.js"), "w", encoding="utf-8").write(js)


def fill(x):
    for a, b in (("{hour}", money(P["hour"])), ("{two}", money(P["hour"] * P["min_hours"])), ("{block}", money(P["block10"])), ("{nhs}", money(P["block10_nhs"])),
                 ("{int10}", money(P["int10"])), ("{int40}", money(P["int40"])), ("{res}", G.DRIVESQ_RESOURCES)):
        x = x.replace(a, b)
    return x


for _k, _v in M.LESSON_COPY_MORE.items():
    LESSON_COPY[_k] = dict(h1=_v["h1"], kind=_v["kind"], lead=fill(_v["lead"]), intro=fill(_v["intro"]), auto=_v["auto"],
                           points=[(a, fill(b)) for a, b in _v["points"]], qa=[(a, fill(b)) for a, b in _v["qa"]])


def centre_table(keys, auto=False):
    rows = "".join(f'<tr><td><a href="{curl(k)}">{esc(G.CENTRES[k]["name"])}</a></td><td class=n>{CS[k]["p"]}%</td><td class=n>{CS[k]["auto"]}%</td><td class=n>{CS[k]["first"]}%</td><td class=n>{num(CS[k]["n"])}</td></tr>' for k in keys)
    return f'<div class="tbl rv"><table><thead><tr><th>Test centre</th><th class="n">All cars</th><th class="n">Automatic</th><th class="n">First attempts</th><th class="n">Tests</th></tr></thead><tbody>{rows}</tbody></table></div><p class="fine rv">DVSA car driving test data, April 2025 to March 2026, Open Government Licence v3.0. National pass rate {NAT}%.</p>'


def borough_centres(k):
    towns = [t for t in G.T if t["borough"] == k]
    lat = sum(t["lat"] for t in towns) / len(towns); lon = sum(t["lon"] for t in towns) / len(towns)
    inb = [ck for ck, c in G.CENTRES.items() if c["borough"] == k]
    return (inb + [ck for _, ck in nearest(lat, lon, 3) if ck not in inb])[:3], nearest(lat, lon)


def build_lesson_borough(slug, k):
    L = LESSON_COPY[slug]; label = dict(LESSONS)[slug]; b = G.BOROUGHS[k]; name = b["name"]; path = lburl(slug, k)
    towns = [t for t in G.T if t["borough"] == k]; keys, near = borough_centres(k); ck = keys[0]; s = CS[ck]; c = G.CENTRES[ck]
    pcs = sorted({pc for t in towns for pc in t["pcs"]}, key=pc_key)
    crumbs = [("PullAway", "/"), (label, f"/{slug}/"), (name, None)]
    price = money(P["int10"]) if slug == "intensive-driving-courses" else money(P["hour"])
    title = f"{label} in {name} | From {price} | PullAway"
    desc = f"{label} in {name}: {', '.join(t['name'] for t in towns[:3])} and more. From {price}, with DriveSQ instructors. Nearest test centre {c['name']} ({s['p']}% pass rate). Check your postcode."
    local = {"automatic-driving-lessons": f"At {c['name']}, the automatic pass rate was {s['auto']}% across {num(s['auton'])} automatic tests, against {s['p']}% for all cars (DVSA, April 2025 to March 2026).",
             "manual-driving-lessons": f"At {c['name']}, {s['p']}% of all car tests were passed across {num(s['n'])} tests (DVSA, April 2025 to March 2026).",
             "intensive-driving-courses": f"An intensive course in {name} only works if a test date is available at {c['name']} or another nearby centre. DriveSQ will tell you what is realistic before you commit.",
             "refresher-driving-lessons": f"Refresher lessons in {name} start on roads you already know and build up to the faster ones. {b['learn']}",
             "nervous-drivers": f"Lessons for nervous learners in {name} start on quiet residential streets near your home and only move on when you say so.",
             "female-driving-instructors": f"Female instructor availability in {name} changes by postcode and by gearbox. Send your postcode and DriveSQ will tell you honestly what is free now.",
             "driving-instructors": f"DriveSQ instructors in {name} teach across {', '.join(t['name'] for t in towns[:4])} and know the roads around {c['name']} test centre."}.get(slug,
             f"Availability in {name} changes by postcode and by gearbox. Send your postcode and DriveSQ will tell you honestly which instructors are free in {', '.join(t['name'] for t in towns[:3])} and nearby.")
    qa = [(f"Do you offer {label[0].lower() + label[1:]} everywhere in {name}?", f"Yes, across {', '.join(t['name'] for t in towns)}. That is postcode districts {pcs_text(pcs)}. Type your postcode to check your street."),
          (f"Which test centre do {name} learners use?", f"Most use {c['name']}. Its pass rate from April 2025 to March 2026 was {s['p']}% across {num(s['n'])} tests, and {s['first']}% for first attempts (DVSA figures).")] + L["qa"] + \
         [x for x in common_faq(name, near) if x[0].startswith(("How much", "Is there a minimum", "What if I need to cancel", "Do I pay", "Who gives"))]
    body = head(title, desc, path, [service_ld(f"{label} in {name}", name, path, L["kind"]), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"{esc(label)} in <em>{esc(name)}</em>", L["lead"], [f"From {price}", f"{len(towns)} {name} areas covered", "No payment to book"])
    body += sec(h(f"{label} in {name}", f"What to expect in {esc(name)}", esc(L["intro"])) + f'<div class="note rv" style="margin-top:18px"><b>In {esc(name)}:</b> {esc(local)}</div><div class="grid g4c" style="margin-top:22px">' +
                "".join(f'<div class="card rv d{i}"><h3>{esc(a)}</h3><p>{esc(x)}</p></div>' for i, (a, x) in enumerate(L["points"])) + "</div>")
    body += sec(h("Your driving test", f"Test centres for {esc(name)} learners", "Pass rates for all cars, automatic cars and first attempts.") + '<div style="margin-top:20px">' + centre_table(keys) + "</div>", "soft")
    body += sec(h("Where we teach", f"{esc(label)} across {esc(name)}", esc(b["blurb"])) + chips([(f"{label} in {t['name']}", lturl(slug, t)) if slug in TOWN_LESSONS else (t["name"], turl(t)) for t in towns] + [(pc, purl(pc)) for pc in pcs if pc in POSTCODE_PAGES]))
    body += sec(h("Prices", f"What it costs in {esc(name)}") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "soft", "prices")
    body += HOW + PORTAL
    body += sec(h("More", f"Other lessons in {esc(name)}") + chips([(f"{dict(LESSONS)[x]} in {name}", lburl(x, k)) for x in BOROUGH_LESSONS if x != slug] + [(f"All driving lessons in {name}", burl(k))]) +
                h("Other boroughs", f"{esc(label)} elsewhere") + chips([(x["name"], lburl(slug, kk)) for kk, x in G.BOROUGHS.items() if kk != k]), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.7)


def build_neighbourhood(n):
    slug, name, parent, pc, lat, lon = n; t = G.TOWNS[parent]; b = G.BOROUGHS[t["borough"]]; path = nurl(n)
    near = nearest(lat, lon); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]; o = OUT.get(pc) or {}; wards = o.get("admin_ward") or []
    crumbs = [("PullAway", "/"), (b["name"], burl(t["borough"])), (t["name"], turl(t)), (name, None)]
    title = f"Driving Lessons in {name} ({pc}) | {money(P['hour'])} an Hour | PullAway"
    desc = f"Driving lessons in {name}, {b['name']} ({pc}). {money(P['hour'])} an hour, manual or automatic, picked up from your door. Nearest test centre {c['name']}, about {mi} mile{'s' if mi != 1 else ''} away, {s['p']}% pass rate."
    qa = common_faq(name, near) + [(f"Where do lessons in {name} start?", f"From your door. {name} is in the {pc} postcode district, and lessons here are run by the instructors who cover {t['name']}. Early lessons use quieter streets close to where you live."),
                                   (f"Which roads will I drive on around {name}?", "As you improve you move on to " + ", ".join(r[0] for r in t["roads"][:3]) + f", the main roads for the {t['name']} area. Your instructor chooses the route to match what you are ready for.")]
    sib = [x for x in M.N if x[2] == parent and x[0] != slug]
    roads = "".join(f"<li class=rv><b>{esc(r)}</b><span>{esc(w)}</span></li>" for r, w in t["roads"])
    body = head(title, desc, path, [service_ld(f"Driving lessons in {name}", f"{name}, {b['name']}", path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons in <em>{esc(name)}</em>", f"Driving lessons in {esc(name)}, {esc(b['name'])}, with pick-up from your door in {pc}. Enter your postcode to check your street, then book in about a minute.",
                 [f"{money(P['hour'])} an hour, manual or automatic", f"Nearest test centre: {c['name']}", "No payment to book"], pc=pc)
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{P['hour']}" data-pre="£">£{P['hour']}</div><div class="stat-l">an hour, manual or automatic</div></div>
<div class="card rv d1"><div class="stat" data-count="{s['p']}" data-suf="%">{s['p']}%</div><div class="stat-l">pass rate at {esc(c['name'])}, the nearest test centre</div></div>
<div class="card rv d2"><div class="stat" data-count="{mi}">{mi}</div><div class="stat-l">mile{'s' if mi != 1 else ''}, roughly, from {esc(name)} to that centre</div></div>
<div class="card rv d3"><div class="stat" data-count="{s['first']}" data-suf="%">{s['first']}%</div><div class="stat-l">of first attempts passed there, April 2025 to March 2026</div></div></div>""", "soft")
    body += sec(h(f"Learning to drive in {name}", f"Where {esc(name)} learners drive", f"{esc(name)} is in the {pc} postcode district of {esc(b['name'])}. Lessons here are run by the DriveSQ instructors who cover {esc(t['name'])}, so these are the main roads you will get to know.") + f"""
<div class="grid g2c" style="margin-top:24px;align-items:start"><ol class="rd">{roads}</ol>
<div><div class="card rv"><h3>Pick-up in {esc(name)}</h3><p>Your instructor collects you from home, work, school or college in {esc(name)}. Early lessons stay on quieter streets nearby, so you spend your time driving and not being driven across town.</p><p style="margin-top:10px"><a href="{turl(t)}">Read the full {esc(t['name'])} guide</a></p></div>
<div class="note warn rv" style="margin-top:16px"><b>What catches learners out around here:</b> {esc(t['watch'])}</div>""" + (f'<p class="fine rv">Council wards in the {pc} district: {esc(", ".join(wards))}.</p>' if wards else "") + "</div></div>")
    body += sec(h("Your driving test", f"Test centres near {esc(name)}", f"The two centres closest to {esc(name)}, with the DVSA's own figures.") + '<div style="margin-top:22px">' + centre_cards(near) + "</div>", "soft")
    body += sec(h("Prices", f"What driving lessons cost in {esc(name)}", "Clear prices, the same for manual and automatic.") + '<div style="margin-top:20px" class="narrow">' + price_table(True) + "</div>", "", "prices")
    body += HOW + PORTAL
    body += sec(h("Nearby", f"Other areas near {esc(name)}") + chips([(t["name"], turl(t))] + [(x[1], nurl(x)) for x in sib] + ([(f"{pc} postcode", purl(pc))] if pc in POSTCODE_PAGES else []) +
                [(f"All of {b['name']}", burl(t["borough"])), (f"{c['name']} test centre", curl(ck))]) +
                h("Lessons", f"Kinds of lesson in {esc(b['name'])}") + chips([(f"{dict(LESSONS)[sl]} in {b['name']}", lburl(sl, t["borough"])) for sl in BOROUGH_LESSONS]), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.7)


def build_uni(u):
    slug, name, short, pc, lat, lon, parent = u; t = G.TOWNS[parent]; b = G.BOROUGHS[t["borough"]]; path = f"/student-driving-lessons/{slug}/"
    near = nearest(lat, lon); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]; L = LESSON_COPY["student-driving-lessons"]
    crumbs = [("PullAway", "/"), ("Driving lessons for students", "/student-driving-lessons/"), (name, None)]
    title = f"Driving Lessons for {name} Students | {money(P['hour'])} an Hour | PullAway"
    desc = f"Driving lessons for students at {name}. Pick-up from campus or halls in {pc}, {money(P['hour'])} an hour, 10-hour student block {money(P['block10_nhs'])}. Nearest test centre {c['name']}."
    qa = [(f"Can you pick me up from {short}?", f"Yes. Pick-up is from campus, halls or your student house, as long as it is in the postcode you book for. The main campus is in {pc}."),
          ("Is there a student price?", f"A 10-hour block is {money(P['block10_nhs'])} for students. Single lessons are {money(P['hour'])} an hour with a {P['min_hours']}-hour minimum. Have your student ID ready when DriveSQ contacts you."),
          (f"Which test centre is nearest to {short}?", f"{c['name']}, about {mi} mile{'s' if mi != 1 else ''} away. Its pass rate from April 2025 to March 2026 was {s['p']}% across {num(s['n'])} tests (DVSA figures).")] + L["qa"] + \
         [x for x in common_faq(name, near) if x[0].startswith(("Is there a minimum", "What if I need to cancel", "Do I pay", "Who gives", "Can I ask for a female"))]
    body = head(title, desc, path, [service_ld(f"Driving lessons for {name} students", f"{name}, {b['name']}", path, L["kind"]), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons for <em>{esc(short)}</em> students", f"Studying at {esc(name)}? Learn to drive around your timetable, with pick-up from campus or halls. {money(P['hour'])} an hour, and a 10-hour student block for {money(P['block10_nhs'])}.",
                 [f"Student block {money(P['block10_nhs'])}", "Pick-up from campus or halls", "No payment to book"], pc=pc)
    body += sec(h("For students", f"Learning to drive while you study at {esc(short)}", esc(L["intro"])) + '<div class="grid g4c" style="margin-top:22px">' + "".join(f'<div class="card rv d{i}"><h3>{esc(a)}</h3><p>{esc(x)}</p></div>' for i, (a, x) in enumerate(L["points"])) +
                f'</div><p class="fine rv">PullAway and DriveSQ are independent of {esc(name)} and are not endorsed by it.</p>')
    body += sec(h("Roads near campus", f"Where you will drive from {esc(short)}", f"Lessons from the {pc} area are run by the instructors who cover {esc(t['name'])}.") + '<ol class="rd" style="margin-top:20px">' + "".join(f"<li class=rv><b>{esc(r)}</b><span>{esc(w)}</span></li>" for r, w in t["roads"]) + "</ol>", "soft")
    body += sec(h("Your driving test", f"Test centres near {esc(short)}") + '<div style="margin-top:22px">' + centre_cards(near) + "</div>")
    body += sec(h("Prices", "What it costs") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "soft", "prices")
    body += HOW + PORTAL
    body += sec(h("More", "Other universities and areas") + chips([(x[1], f"/student-driving-lessons/{x[0]}/") for x in M.UNIS if x[0] != slug] + [(t["name"], turl(t)), ("All student lessons", "/student-driving-lessons/")]), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.6)


def article_ld(g, path):
    return {"@type": "Article", "headline": g["title"], "url": SITE + path, "dateModified": TODAY, "author": {"@type": "Organization", "name": "DriveSQ", "url": G.DRIVESQ},
            "publisher": {"@type": "Organization", "name": "PullAway", "url": SITE + "/"}}


GUIDE_DIA = {"roundabouts-for-learners": "r", "dual-carriageways-for-learners": "m", "can-learners-drive-on-the-motorway": "m", "smart-motorways": "m", "box-junctions": "x", "trams-and-bus-lanes-manchester": "b", "mirror-signal-manoeuvre": "x", "middle-lane-hogging": "m"}
def build_guide(g):
    path = gurl(g); crumbs = [("PullAway", "/"), ("Guides", "/guides/"), (g["title"], None)]
    lead = fill(g["lead"]); qa = [(a, fill(x)) for a, x in g["qa"]]
    body = head(g["title"] + " | PullAway", lead[:155], path, [article_ld(g, path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, g["h1"], esc(lead), [f"{money(P['hour'])} an hour, manual or automatic", "Nine boroughs covered", "No payment to book"])
    if g["slug"] in GUIDE_DIA: body += sec('<div class="narrow">' + h("See it", DIA_T[GUIDE_DIA[g["slug"]]]) + '<div class="rv" style="margin-top:18px">' + DIA[GUIDE_DIA[g["slug"]]] + f'</div><p class="fine rv">{DIA_C[GUIDE_DIA[g["slug"]]]} <a href="/hard-junctions/">See the hard junctions near each test centre</a>.</p></div>', "soft")
    inner = "".join(f'<h2 class="rv" style="margin-top:30px">{esc(a)}</h2><div class="prose rv">{fill(x)}</div>' for a, x in g["sections"])
    if g.get("auto_table") or g.get("centre_table"): inner += '<div style="margin-top:20px">' + centre_table(list(G.CENTRES)) + "</div>"
    body += sec('<div class="narrow">' + inner + f'<p class="fine rv" style="margin-top:26px">General guidance, checked on {TODAY}. Rules and fees are set by the DVSA and DVLA and can change, so confirm anything important on GOV.UK.</p></div>')
    others = [x for x in M.GUIDES if x["slug"] != g["slug"]]
    body += sec(h("Keep reading", "More learner guides") + chips([(x["title"], gurl(x)) for x in others if (M.GUIDES.index(x) - M.GUIDES.index(g)) % len(M.GUIDES) <= 12]) + h("Lessons", "Kinds of lesson") + chips([(n, f"/{s}/") for s, n in LESSONS]) +
                h("Areas", "Where we teach") + chips([(b["name"], burl(k)) for k, b in G.BOROUGHS.items()]), "soft")
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.6)


def build_guides_index():
    path = "/guides/"; crumbs = [("PullAway", "/"), ("Guides", None)]
    title = "Learner Driver Guides for Greater Manchester | PullAway"; desc = "Plain-English guides for learner drivers: how many lessons you need, what it costs, manual or automatic, the theory test, test day and local pass rates."
    qa = [("Are these guides free?", "Yes. Read as many as you like."), ("Who writes them?", "PullAway, which is owned by DriveSQ, a Greater Manchester driving school. Figures come from the DVSA and are labelled where they are used.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Learner driver <em>guides</em>", "Straight answers to the questions learners ask most, with local figures where they exist.", ["Free to read", "Local DVSA figures", "No payment to book"])
    cards = lambda gs: '<div class="grid g3c" style="margin-top:22px">' + "".join(f'<a class="card rv d{i % 3}" href="{gurl(g)}"><h3>{esc(g["title"])}</h3><p>{esc(fill(g["lead"]))}</p></a>' for i, g in enumerate(gs)) + "</div>"
    body += sec(h("Guides", "Start with what you need") + cards(M.GUIDES[:12]))
    body += sec(h("Rules and questions", "Quick answers learners look up") + cards(M.GUIDES[12:]), "soft")
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.7)


def build_place(pl):
    slug, name, kind, lat, lon, parent = pl; t = G.TOWNS[parent]; b = G.BOROUGHS[t["borough"]]; path = plurl(pl); C = M.PLACE_COPY[kind]
    near = nearest(lat, lon); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]; Name = name[0].upper() + name[1:]
    crumbs = [("PullAway", "/"), (b["name"], burl(t["borough"])), (t["name"], turl(t)), (Name, None)]
    offer = money(P["block10_nhs"]) if kind != "work" else money(P["hour"])
    title = f"Driving Lessons near {Name} | {'10 Hours ' + offer if kind != 'work' else offer + ' an Hour'} | PullAway"
    lead = fill(C["lead"]).replace("{name}", name)
    desc = (f"Driving lessons for {C['who']} at {name}, {b['name']}. " if kind != "work" else f"Driving lessons near {name}, {b['name']}. ") + f"{money(P['hour'])} an hour, manual or automatic, pick-up from {('the hospital' if kind == 'hospital' else 'college' if kind == 'college' else 'work')} or home. Nearest test centre {c['name']}."
    qa = [(f"Can you pick me up from {name}?", f"Yes, from {name} or from home, as long as it is in the postcode you book for. Say where you want to start and finish in the notes."),
          (f"Which test centre is nearest to {name}?", f"{c['name']}, about {mi} mile{'s' if mi != 1 else ''} away. Its pass rate from April 2025 to March 2026 was {s['p']}% across {num(s['n'])} tests, and {s['first']}% for first attempts (DVSA figures)."),
          ("Is there a discount?", f"A 10-hour block is {money(P['block10_nhs'])} for NHS staff and students, against {money(P['block10'])} normally. Single lessons are {money(P['hour'])} an hour with a {P['min_hours']}-hour minimum. Ask DriveSQ what applies to you when they contact you.")] + \
         [x for x in common_faq(Name, near) if x[0].startswith(("Is there a minimum", "What if I need to cancel", "Do I pay", "Who gives", "Can I learn in an automatic", "Can I ask for a female"))]
    body = head(title, desc, path, [service_ld(f"Driving lessons near {Name}", f"{Name}, {b['name']}", path), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Driving lessons near <em>{esc(Name)}</em>", esc(lead), [f"{money(P['hour'])} an hour, manual or automatic", f"Nearest test centre: {c['name']}", "No payment to book"])
    body += sec(h(f"For {C['who']}", f"Learning to drive around {esc(name)}", f"Lessons near {esc(name)} are run by the DriveSQ instructors who cover {esc(t['name'])}.") + '<div class="grid g4c" style="margin-top:22px">' +
                "".join(f'<div class="card rv d{i}"><h3>{esc(a)}</h3><p>{esc(fill(x))}</p></div>' for i, (a, x) in enumerate(C["points"])) + f'</div><p class="fine rv">PullAway and DriveSQ are independent of {esc(name)} and are not endorsed by it.</p>')
    body += sec(h("Roads nearby", f"Where you will drive from {esc(name)}", esc(b["learn"])) + '<ol class="rd" style="margin-top:20px">' + "".join(f"<li class=rv><b>{esc(r)}</b><span>{esc(w)}</span></li>" for r, w in t["roads"]) +
                f'</ol><div class="note warn rv" style="margin-top:16px"><b>What catches learners out around here:</b> {esc(t["watch"])}</div>', "soft")
    body += sec(h("Your driving test", f"Test centres near {esc(name)}") + '<div style="margin-top:22px">' + centre_cards(near) + "</div>")
    body += sec(h("Prices", "What it costs") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "soft", "prices")
    body += HOW + PORTAL
    others = [x for x in M.PLACES if x[0] != slug and (x[5] == parent or (x[2] == kind and G.TOWNS[x[5]]["borough"] == t["borough"]))][:10]
    body += sec(h("Nearby", f"Other places near {esc(name)}") + chips([(t["name"], turl(t))] + [(x[1][0].upper() + x[1][1:], plurl(x)) for x in others] + [(n[1], nurl(n)) for n in M.N if n[2] == parent][:6] + [(f"All of {b['name']}", burl(t["borough"]))]), "soft")
    body += faq_block(qa) + cta(Name) + footer()
    write(path, body, 0.6)


def build_which_centre(t):
    b = G.BOROUGHS[t["borough"]]; name = t["name"]; path = wcurl(t); near = nearest(t["lat"], t["lon"], 3); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]
    crumbs = [("PullAway", "/"), ("Test centres", "/driving-test-centres/"), (f"For {name}", None)]
    title = f"Which Driving Test Centre for {name}? Nearest Centres and Pass Rates | PullAway"
    desc = f"The nearest driving test centres to {name}: {', '.join(G.CENTRES[k]['name'] + ' (' + str(m) + ' mi, ' + str(CS[k]['p']) + '%)' for m, k in near)}. DVSA pass rates for April 2025 to March 2026."
    rows = "".join(f'<tr><td><a href="{curl(k)}">{esc(G.CENTRES[k]["name"])}</a></td><td class=n>{m}</td><td class=n>{CS[k]["p"]}%</td><td class=n>{CS[k]["first"]}%</td><td class=n>{CS[k]["auto"]}%</td><td class=n>{num(CS[k]["n"])}</td></tr>' for m, k in near)
    best = max(near, key=lambda x: CS[x[1]]["p"]); bk = best[1]
    qa = [(f"Which test centre is closest to {name}?", f"{c['name']}, about {mi} mile{'s' if mi != 1 else ''} away in a straight line. Its pass rate was {s['p']}% across {num(s['n'])} tests from April 2025 to March 2026 (DVSA)."),
          (f"Which centre near {name} has the highest pass rate?", f"Of the three nearest, {G.CENTRES[bk]['name']} had the highest at {CS[bk]['p']}%" + (", and it is also the closest." if bk == ck else f", about {best[0]} miles away. That does not make it the better choice: a centre you have practised around is usually worth more than a few points.")),
          ("Can I choose any test centre?", "Yes. You can book at any centre in the country. Most learners choose the one nearest to where they have their lessons, because they know the roads."),
          ("Do the distances allow for traffic?", "No. They are straight-line distances, rounded to the nearest mile. Driving distance is a little further.")] + \
         [x for x in common_faq(name, near) if x[0].startswith(("How much", "Is there a minimum", "Do I pay", "Who gives"))]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"Which test centre for <em>{esc(name)}</em>?", f"The three driving test centres nearest to {esc(name)}, with distance and the DVSA's own pass rates. Then check your postcode to book lessons on the roads around your centre.",
                 [f"Nearest: {c['name']}, about {mi} mile{'s' if mi != 1 else ''}", "Official DVSA figures", "No payment to book"])
    body += sec(h("The answer", f"Test centres nearest to {esc(name)}", f"Most learners in {esc(name)} use {esc(c['name'])}.") + f'<div style="margin-top:20px"><div class="tbl rv"><table><thead><tr><th>Test centre</th><th class="n">Miles</th><th class="n">All cars</th><th class="n">First attempts</th><th class="n">Automatic</th><th class="n">Tests</th></tr></thead><tbody>{rows}</tbody></table></div><p class="fine rv">Distances are straight-line and rounded. Pass rates: DVSA car driving test data, April 2025 to March 2026, Open Government Licence v3.0. National pass rate {NAT}%.</p></div>')
    body += sec(h("In detail", "The two closest centres") + '<div style="margin-top:22px">' + centre_cards(near[:2]) + "</div>", "soft")
    body += sec(h("How to choose", "Nearest is usually best") + f"""<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>Learn where you will be tested</h3><p>Lessons in {esc(name)} use {esc(t['roads'][0][0])} and {esc(t['roads'][1][0])}, the kind of roads examiners at {esc(c['name'])} use too.</p></div>
<div class="card rv d1"><h3>Pass rates describe other people</h3><p>A rate tells you about everyone who took a test there last year. It does not predict yours.</p></div>
<div class="card rv d2"><h3>Ask your instructor</h3><p>They know which centre suits where you live and how you drive, and will tell you honestly.</p></div></div>""")
    body += HOW
    sib = [x for x in G.T if x["borough"] == t["borough"] and x["slug"] != t["slug"]]
    body += sec(h("More", f"Lessons and test centres around {esc(name)}") + chips([(f"Driving lessons in {name}", turl(t)), (f"When to take your test at {c['name']}", bturl(ck))] + [(f"Which test centre for {x['name']}?", wcurl(x)) for x in sib] + [("All test centres", "/driving-test-centres/")]), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.6)


def build_best_time(k):
    c = G.CENTRES[k]; s = CS[k]; name = c["name"]; path = bturl(k); raw = dvsa["centres"][k]
    ages = [a for a in raw.get("age", []) if a.get("p") is not None and (a.get("n") or 0) >= 50]; months = [m for m in raw.get("months", []) if m.get("p") is not None and (m.get("n") or 0) >= 100]
    crumbs = [("PullAway", "/"), ("Test centres", "/driving-test-centres/"), (name, curl(k)), ("By age and month", None)]
    bm = max(months, key=lambda m: m["p"]); wm = min(months, key=lambda m: m["p"]); ba = max(ages, key=lambda a: a["p"]); wa = min(ages, key=lambda a: a["p"])
    title = f"{name} Driving Test Pass Rates by Age and Month | PullAway"
    desc = f"{name} test centre pass rates by age and by month, April 2025 to March 2026 (DVSA). Highest month {bm['mo']} at {bm['p']}%, lowest {wm['mo']} at {wm['p']}%. {ba['age']}-year-olds passed {ba['p']}%."
    mrows = "".join(f"<tr><td>{esc(m['mo'])}</td><td class=n>{m['p']}%</td><td class=n>{num(m['n'])}</td></tr>" for m in months)
    arows = "".join(f"<tr><td>{esc(str(a['age']))}</td><td class=n>{a['p']}%</td><td class=n>{num(a['n'])}</td></tr>" for a in ages)
    qa = [(f"What is the best month to take a test at {name}?", f"In the year from April 2025 to March 2026 the highest pass rate was in {bm['mo']} ({bm['p']}% of {num(bm['n'])} tests) and the lowest in {wm['mo']} ({wm['p']}% of {num(wm['n'])}). Monthly figures move around from year to year, so do not plan your test around them."),
          (f"Which age group passes most at {name}?", f"{ba['age']}-year-olds had the highest pass rate at {ba['p']}% ({num(ba['n'])} tests). The lowest was the {wa['age']} group at {wa['p']}% ({num(wa['n'])} tests)."),
          ("Why do younger learners pass more often?", "Nobody can say for certain from these figures. Younger learners often have regular lessons close together, which is a likely part of it. Plenty of older learners pass first time."),
          ("Should I wait for a 'good' month?", "No. Take your test when your instructor agrees you are ready. Being ready matters far more than the month.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"<em>{esc(name)}</em> pass rates by age and month", f"When do people pass at {esc(name)}? The DVSA's figures for April 2025 to March 2026, broken down by month and by age.", ["Official DVSA figures", f"Overall pass rate {s['p']}%", "No payment to book"])
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{bm['p']}" data-suf="%">{bm['p']}%</div><div class="stat-l">highest month: {esc(bm['mo'])}</div><div class="bar"><i data-w="{bm['p']}"></i></div></div>
<div class="card rv d1"><div class="stat" data-count="{wm['p']}" data-suf="%">{wm['p']}%</div><div class="stat-l">lowest month: {esc(wm['mo'])}</div><div class="bar"><i data-w="{wm['p']}"></i></div></div>
<div class="card rv d2"><div class="stat" data-count="{ba['p']}" data-suf="%">{ba['p']}%</div><div class="stat-l">highest age group: {esc(str(ba['age']))}</div><div class="bar"><i data-w="{ba['p']}"></i></div></div>
<div class="card rv d3"><div class="stat" data-count="{s['p']}" data-suf="%">{s['p']}%</div><div class="stat-l">all tests at {esc(name)}</div><div class="bar"><i data-w="{s['p']}"></i></div></div></div>""", "soft")
    body += sec(f'<div class="grid g2c" style="align-items:start"><div>' + h("By month", f"{esc(name)}, month by month") + f'<div class="tbl rv" style="margin-top:16px"><table><thead><tr><th>Month</th><th class="n">Pass rate</th><th class="n">Tests</th></tr></thead><tbody>{mrows}</tbody></table></div></div><div>' +
                h("By age", f"{esc(name)}, by age") + f'<div class="tbl rv" style="margin-top:16px"><table><thead><tr><th>Age</th><th class="n">Pass rate</th><th class="n">Tests</th></tr></thead><tbody>{arows}</tbody></table></div></div></div>' +
                '<p class="fine rv">DVSA car driving test data by test centre, April 2025 to March 2026, published on GOV.UK under the Open Government Licence v3.0. Small groups are left out because their rates are unreliable.</p>')
    body += sec('<div class="narrow">' + h("Reading these figures", "What they do and do not tell you") + '<div class="prose rv"><p>These rates describe everyone who took a test at this centre in one year. A month with a higher rate is not an easier month: the mix of candidates changes, and a few dozen tests either way moves the figure. Use them out of interest, not to choose a date.</p><p>What does change your chances is practice on the roads around the centre, a mock test under real conditions, and taking the test when you are ready.</p></div></div>', "soft")
    body += HOW
    body += sec(h("More", f"More about {esc(name)}") + chips([(f"{name} test centre", curl(k))] + [(f"{G.CENTRES[x]['name']} by age and month", bturl(x)) for x in G.CENTRES if x != k] + [("Pass rates compared", "/guides/greater-manchester-driving-test-pass-rates/")]))
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.6)


def build_lesson_town(slug, t):
    L = LESSON_COPY[slug]; label = dict(LESSONS)[slug]; short = "Automatic driving lessons" if slug.startswith("automatic") else "Intensive driving courses"
    b = G.BOROUGHS[t["borough"]]; name = t["name"]; path = lturl(slug, t); near = nearest(t["lat"], t["lon"]); mi, ck = near[0]; s = CS[ck]; c = G.CENTRES[ck]
    crumbs = [("PullAway", "/"), (label, f"/{slug}/"), (b["name"], lburl(slug, t["borough"])), (name, None)]
    auto = slug.startswith("automatic"); price = money(P["hour"]) if auto else money(P["int10"])
    title = f"{short} in {name} | From {price} | PullAway"
    desc = (f"Automatic driving lessons in {name} ({', '.join(t['pcs'])}). {price} an hour, the same as manual. At {c['name']} the automatic pass rate was {s['auto']}% (DVSA). Check your postcode." if auto else
            f"Intensive and crash driving courses in {name} ({', '.join(t['pcs'])}). From {price} for 10 hours to {money(P['int40'])} for 40. Nearest test centre {c['name']}, {s['p']}% pass rate. Check your postcode.")
    local = (f"In an automatic there is no clutch to manage on {t['roads'][0][0]} or in the queues that build around {name}, so you can keep your attention on lanes, signs and other road users. At {c['name']}, about {mi} mile{'s' if mi != 1 else ''} away, {s['auto']}% of automatic tests were passed across {num(s['auton'])} tests, against {s['p']}% for all cars (DVSA, April 2025 to March 2026)." if auto else
             f"An intensive course in {name} covers the same ground as weekly lessons in far less time: quiet streets first, then {t['roads'][0][0]} and {t['roads'][1][0]}, then the roads around {c['name']}, about {mi} mile{'s' if mi != 1 else ''} away. It only works if a test date is available there or at another nearby centre, and DriveSQ will tell you what is realistic before you commit.")
    qa = [(f"How much {'are automatic lessons' if auto else 'is an intensive course'} in {name}?", (f"{money(P['hour'])} an hour, the same as manual, with a {P['min_hours']}-hour minimum. A 10-hour block is {money(P['block10'])}." if auto else f"{money(P['int10'])} for 10 hours, {money(P['int20'])} for 20, {money(P['int30'])} for 30 and {money(P['int40'])} for 40. Intensive hours are {money(P['int_hour'])} each.")),
          (f"Where do {'automatic lessons' if auto else 'intensive courses'} in {name} start?", f"From your door, anywhere in {pcs_text(t['pcs'])}. Early hours are on quieter streets such as {t['spots'][0][0].lower() + t['spots'][0][1:]}.")] + L["qa"] + \
         [x for x in common_faq(name, near) if x[0].startswith(("Which test centre", "Is there a minimum", "What if I need to cancel", "Do I pay", "Who gives"))]
    body = head(title, desc, path, [service_ld(f"{short} in {name}", name, path, L["kind"]), crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, f"{esc(short)} in <em>{esc(name)}</em>", L["lead"], [f"From {price}", "Picked up from your door", "No payment to book"])
    body += sec(h(f"{short} in {name}", f"What to expect in {esc(name)}", esc(L["intro"])) + f'<div class="note rv" style="margin-top:18px"><b>In {esc(name)}:</b> {esc(local)}</div><div class="grid g4c" style="margin-top:22px">' +
                "".join(f'<div class="card rv d{i}"><h3>{esc(a)}</h3><p>{esc(x)}</p></div>' for i, (a, x) in enumerate(L["points"])) + "</div>")
    body += sec(h("The roads", f"Where you will drive in {esc(name)}", esc(b["learn"])) + '<ol class="rd" style="margin-top:20px">' + "".join(f"<li class=rv><b>{esc(r)}</b><span>{esc(w)}</span></li>" for r, w in t["roads"]) +
                f'</ol><div class="note warn rv" style="margin-top:16px"><b>What catches learners out here:</b> {esc(t["watch"])}</div>', "soft")
    body += sec(h("Your driving test", f"Test centres near {esc(name)}", "Pass rates for all cars, automatic cars and first attempts.") + '<div style="margin-top:20px">' + centre_table([k for _, k in nearest(t["lat"], t["lon"], 3)]) + "</div>")
    body += sec(h("Prices", f"What it costs in {esc(name)}") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "soft", "prices")
    body += HOW + PORTAL
    sib = [x for x in G.T if x["borough"] == t["borough"] and x["slug"] != t["slug"]]
    body += sec(h("More", f"Other lessons in {esc(name)}") + chips([(f"All driving lessons in {name}", turl(t))] + [(f"{dict(LESSONS)[x]} in {name}", lturl(x, t)) for x in TOWN_LESSONS if x != slug] + [(f"{label} in {b['name']}", lburl(slug, t["borough"])), (f"Which test centre for {name}?", wcurl(t))]) +
                h("Nearby", f"{esc(short)} near {esc(name)}") + chips([(x["name"], lturl(slug, x)) for x in sib]), "soft")
    body += faq_block(qa) + cta(name) + footer()
    write(path, body, 0.6)


def build_instructor_jobs():
    path = "/become-a-driving-instructor/"; crumbs = [("PullAway", "/"), ("Become a driving instructor", None)]
    title = "Become a Driving Instructor in Greater Manchester | DriveSQ | PullAway"; desc = "How to become a driving instructor: the three DVSA exams, the trainee licence, and how to join DriveSQ's team in Greater Manchester."
    qa = [("How do I qualify as a driving instructor?", "You apply to the DVSA to start the process, pass a criminal record check, then pass three exams: Part 1 (theory and hazard perception), Part 2 (driving ability) and Part 3 (instructional ability)."),
          ("Can I teach before I am fully qualified?", "After passing Part 2 you can apply for a trainee licence, the pink badge, which lets you be paid to teach while you prepare for Part 3. It has conditions and a time limit, so check GOV.UK."),
          ("What are the basic requirements?", "You must be at least 21, have held a full car licence for at least three years, and meet the DVSA's rules on driving record and character. GOV.UK has the full list."),
          ("How do I join DriveSQ?", f"Apply through DriveSQ's website. DriveSQ works with qualified ADIs and trainee instructors across Greater Manchester, and sends learners by postcode."),
          ("Does PullAway employ instructors?", "No. PullAway is DriveSQ's booking site for learners. Instructors work with DriveSQ.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Become a <em>driving instructor</em>", "Thinking about teaching people to drive? Here is how qualifying works, and how to join DriveSQ's team in Greater Manchester.", ["Three DVSA exams", "Teach on a trainee licence after Part 2", "Join through DriveSQ"])
    body += sec(h("Qualifying", "The three exams") + """<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>Part 1: theory</h3><p>Multiple-choice questions and a hazard perception test, to a higher standard than the learner test.</p></div>
<div class="card rv d1"><h3>Part 2: driving ability</h3><p>An extended driving test of your own driving, with an eyesight check and vehicle safety questions.</p></div>
<div class="card rv d2"><h3>Part 3: instructional ability</h3><p>An examiner watches you give a real lesson and marks how well you teach.</p></div></div>""" +
                f'<div class="note rv" style="margin-top:18px"><b>Ready to apply, or already qualified?</b> <a href="{G.DRIVESQ}">Join DriveSQ at drivesq.co.uk</a>, or WhatsApp {G.PHONE_SHOW}. Fees, time limits and the exact rules are set by the DVSA, so confirm them on GOV.UK.</div>')
    body += sec(h("Are you a learner?", "Looking for lessons instead") + chips([(n, f"/{s}/") for s, n in LESSONS[:6]] + [(b["name"], burl(k)) for k, b in G.BOROUGHS.items()]), "soft")
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.5)


def build_portal():
    path = "/drivesq-portal/"; crumbs = [("PullAway", "/"), ("DriveSQ Student Portal", None)]
    title = "The DriveSQ Student Portal: What PullAway Learners Get | PullAway"; desc = "PullAway uses the DriveSQ Student Portal. Learners get their lessons, progress, theory practice, mock tests, hazard perception help and videos in one place, at no extra cost."
    qa = [("Does PullAway have its own app?", "PullAway is building its own app and portal for driving schools, instructors and learners. It is not released yet, so today learners use the DriveSQ Student Portal and the DriveSQ app."),
          ("Does the portal cost extra?", "No. It is included with your lessons."),
          ("How do I get in?", "After you book, DriveSQ matches you with an instructor. You then sign in to the Student Portal on DriveSQ's website or in the DriveSQ app with the phone number you booked with."),
          ("Can I use the learning resources before I book?", "Yes. DriveSQ's Learning Centre is free to use on its website."),
          ("Who runs the portal?", "DriveSQ. PullAway is owned by DriveSQ, and your lessons, instructor and portal are all DriveSQ's.")]
    feats = [("Your lessons", "See what is booked and ask to move a lesson."), ("Your progress", "Each skill is marked by your instructor as you improve, from moving off to independent driving."), ("Theory practice", "Practice questions and a four-week theory plan."),
             ("Mock tests", "Timed mock theory tests, so the real one is not your first."), ("Hazard perception", "Help with how the clips are scored and what to click for."), ("Road signs and the Highway Code", "A reference with the official pictures."),
             ("Show me, tell me", "The vehicle safety questions the examiner asks, with answers."), ("Videos", "Short videos to watch between lessons."), ("Test day planning", "What to bring and what happens, step by step.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "PullAway uses the <em>DriveSQ Student Portal</em>", "Book your lessons here, then learn with DriveSQ's own portal and app: your lessons, your progress and a full set of learning resources, at no extra cost.", ["Included with every booking", "Theory, mock tests and videos", "No payment to book"])
    body += sec(h("What is inside", "Everything in the DriveSQ Student Portal", "PullAway's own app is still being built. Until it launches these are DriveSQ's tools, and every PullAway learner gets them.") + '<div class="grid g3c" style="margin-top:22px">' +
                "".join(f'<div class="card rv d{i % 3}"><h3>{esc(a)}</h3><p>{esc(x)}</p></div>' for i, (a, x) in enumerate(feats)) +
                f'</div><div class="contact rv"><a class="btn btn-lime" href="{G.DRIVESQ_RESOURCES}">Open the DriveSQ Learning Centre</a><a class="btn btn-ghost" href="{G.DRIVESQ}student.html">Student Portal sign-in</a><a class="btn btn-ghost" href="{G.APP_STORE}" rel="noopener">DriveSQ on the App Store</a></div>')
    body += sec(h("Why it matters", "Most driving schools give you a lesson and nothing else") + """<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>You know where you stand</h3><p>You can see which skills are at test standard and which are not, instead of guessing.</p></div>
<div class="card rv d1"><h3>Theory and practical together</h3><p>Use the theory tools between lessons, so you are not waiting on a theory pass when you are ready to drive.</p></div>
<div class="card rv d2"><h3>Fewer wasted hours</h3><p>Reading up on a topic before the lesson means more of your paid time is spent driving.</p></div></div>""", "soft")
    body += HOW + sec(h("Start", "Lessons and tools") + chips([(n, f"/{s}/") for s, n in LESSONS[:5]] + [("Cost calculator", "/driving-lesson-cost-calculator/"), ("Am I test ready?", "/am-i-ready-for-my-driving-test/"), ("Learner guides", "/guides/")]))
    body += faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


def build_calculator():
    path = "/driving-lesson-cost-calculator/"; crumbs = [("PullAway", "/"), ("Prices", "/prices/"), ("Cost calculator", None)]
    title = "Driving Lesson Cost Calculator: What Will Learning to Drive Cost? | PullAway"; desc = f"Work out what learning to drive will cost in Greater Manchester at DriveSQ's prices: {money(P['hour'])} an hour, 10-hour blocks and intensive courses. Move the slider to match your hours."
    qa = [("How many hours of lessons will I need?", "It varies a lot. The DVSA has said that learners who pass have had, on average, about 45 hours of professional lessons plus about 22 hours of private practice. Some need far fewer and some need more. Your instructor will give you an honest estimate after your first lesson."),
          ("Is the calculator a quote?", "No. It multiplies DriveSQ's published prices by the hours you choose. Your real cost depends on how many hours you need."),
          ("What else will I have to pay for?", "A provisional licence, the theory test and the practical test, all paid to the DVLA or DVSA on GOV.UK. Their fees change, so check GOV.UK for the current amounts."),
          ("Does private practice reduce the cost?", "Usually, yes. Practice between lessons with a family member who meets the supervising rules means you need fewer paid hours."),
          ("Is there a minimum booking?", f"Yes. Every lesson is at least {P['min_hours']} hours, so the smallest booking is {money(P['hour'] * P['min_hours'])}.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Driving lesson <em>cost calculator</em>", "Move the slider to the number of hours you expect to need and see the cost three ways: paying by the hour, in 10-hour blocks, or as an intensive course.", [f"{money(P['hour'])} an hour", "Real DriveSQ prices", "No payment to book"])
    body += sec(f"""<div class="grid g2c" style="align-items:start"><div class="card rv"><div class="calc">
<div><label for="cHours">Hours of lessons: <b id="cHoursV">40</b></label><input type="range" id="cHours" min="2" max="60" step="2" value="40"></div>
<div><label for="cWho">Who is learning</label><select id="cWho"><option value="std">Standard price</option><option value="new">New learner (first block {money(P['block10_new'])})</option><option value="nhs">NHS staff or student (blocks {money(P['block10_nhs'])})</option></select></div>
<p class="fine">Not sure? The DVSA's often-quoted average for people who pass is about 45 hours of lessons plus 22 hours of private practice. Many learners need fewer, especially with practice at home.</p></div></div>
<div class="grid" style="gap:14px"><div class="card rv"><div class="stat-l">Paying by the hour</div><div class="calc-out" id="cHourly"></div><div class="stat-l" id="cHourlyN"></div></div>
<div class="card rv d1"><div class="stat-l">In 10-hour blocks</div><div class="calc-out" id="cBlock"></div><div class="stat-l" id="cBlockN"></div></div>
<div class="card rv d2"><div class="stat-l">Intensive course</div><div class="calc-out" id="cInt"></div><div class="stat-l" id="cIntN"></div></div></div></div>
<p class="fine rv">This is arithmetic on DriveSQ's published prices, not a quote. It does not include DVLA and DVSA fees for your licence and tests.</p>
<script>(function(){{var P={{h:{P['hour']},b:{P['block10']},bn:{P['block10_new']},bs:{P['block10_nhs']},i:{{10:{P['int10']},20:{P['int20']},30:{P['int30']},40:{P['int40']}}},ih:{P['int_hour']}}};
function g(i){{return document.getElementById(i)}}function m(n){{return '\u00a3'+n.toLocaleString('en-GB')}}
function run(){{var H=+g('cHours').value,w=g('cWho').value;g('cHoursV').textContent=H;
g('cHourly').textContent=m(H*P.h);g('cHourlyN').textContent=H+' hours at '+m(P.h)+', in '+(H/2)+' two-hour lessons';
var nb=Math.floor(H/10),rest=H-nb*10,c=rest*P.h;for(var k=0;k<nb;k++)c+=(w=='nhs'?P.bs:(w=='new'&&k==0?P.bn:P.b));
g('cBlock').textContent=m(c);g('cBlockN').textContent=nb?nb+' block'+(nb>1?'s':'')+(rest?' plus '+rest+' single hours':'')+(H*P.h-c>0?', saving '+m(H*P.h-c):', the same as paying by the hour'):'Blocks start at 10 hours';
var t=Math.min(40,Math.floor(H/10)*10),ic=t?P.i[t]+(H-t)*P.ih:0;g('cInt').textContent=t?m(ic):'From '+m(P.i[10]);g('cIntN').textContent=t?t+'-hour course'+(H>t?' plus '+(H-t)+' hours at '+m(P.ih):'')+', over days or weeks':'Intensive courses start at 10 hours';}}
g('cHours').addEventListener('input',run);g('cWho').addEventListener('change',run);run();}})();</script>""")
    body += COMPARE
    body += sec(h("Prices", "The full price list") + '<div style="margin-top:20px" class="narrow">' + price_table() + "</div>", "soft", "prices")
    body += HOW + PORTAL + faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


READY = [("Controls", ["I move off and stop smoothly without thinking about it", "I rarely stall, and recover calmly when I do", "I choose the right gear, or drive an automatic smoothly, without being told"]),
         ("Observation", ["I check mirrors before every change of speed or direction", "I check blind spots before moving off and changing lanes", "I spot hazards early and slow down before I reach them"]),
         ("Junctions and roundabouts", ["I pick the correct lane at roundabouts without help", "I judge gaps at junctions safely, neither rushing nor waiting too long", "I deal with traffic lights, box junctions and crossings correctly"]),
         ("Faster roads", ["I join and leave a dual carriageway confidently", "I keep to the speed limit and make progress when it is safe"]),
         ("Manoeuvres", ["I can parallel park and bay park, with good observation", "I can pull up on the right and reverse", "I can do an emergency stop under control"]),
         ("Independence", ["I can follow a sat nav or road signs for 20 minutes without prompts", "My instructor has not had to use the dual controls or step in for several lessons", "I have passed a mock test, or come close, on roads near my test centre", "I know the show me, tell me questions"])]

def build_ready():
    path = "/am-i-ready-for-my-driving-test/"; crumbs = [("PullAway", "/"), ("Am I ready for my driving test?", None)]
    title = "Am I Ready for My Driving Test? An Honest 18-Point Check | PullAway"; desc = "Tick what is true for you and see how close you are to test standard. Eighteen honest checks across controls, observation, junctions, manoeuvres and independent driving."
    n = sum(len(x) for _, x in READY)
    qa = [("How do I know I am ready for my driving test?", "You are ready when you can drive for about 40 minutes on unfamiliar roads, safely and without help. The clearest signs are that your instructor has stopped prompting you and that you have passed a mock test."),
          ("Is this check official?", "No. It is a guide based on what the test assesses. Your instructor's view is the one to trust."),
          ("Are my answers saved or sent anywhere?", "No. The ticks stay on your screen and are gone when you leave the page."),
          ("What if I am not ready and my test is soon?", "Move the test on GOV.UK in good time rather than lose the fee, and use the extra weeks on the items you could not tick."),
          ("Can I book a mock test?", "Yes. Ask for a mock test lesson in the notes when you book.")]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Am I <em>ready</em> for my driving test?", f"Tick every statement that is true most of the time, not just on a good day. {n} checks, nothing saved, and an honest answer at the end.", ["Takes two minutes", "Nothing is saved or sent", "No payment to book"])
    items = "".join(f'<h3 class="rv" style="margin-top:26px">{esc(g)}</h3><ul class="chk rv">' + "".join(f'<li><label><input type="checkbox" class="rdy"><span>{esc(x)}</span></label></li>' for x in xs) + "</ul>" for g, xs in READY)
    body += sec('<div class="narrow">' + h("The check", "Be honest with yourself") + items + f"""<div class="note rv" style="margin-top:26px" aria-live="polite"><b id="rScore">0 of {n} ticked.</b> <span id="rMsg">Tick the statements that are true for you.</span></div></div>
<script>(function(){{var b=[].slice.call(document.querySelectorAll('.rdy')),n=b.length;function run(){{var c=b.filter(function(x){{return x.checked}}).length;document.getElementById('rScore').textContent=c+' of '+n+' ticked.';
document.getElementById('rMsg').textContent=c==n?'On your own account you are at test standard. Confirm it with a mock test and your instructor.':c>=n-3?'Close. Work on the few you left blank, then take a mock test.':c>=n/2?'Getting there, but not test ready yet. The blanks are your lesson plan.':c?'Early days. That is normal: keep having regular lessons and come back to this.':'Tick the statements that are true for you.';}}
b.forEach(function(x){{x.addEventListener('change',run)}});}})();</script>""")
    body += sec(h("Next", "Close the gaps") + chips([("Mock driving test", "/mock-driving-test/"), ("Refresher lessons", "/refresher-driving-lessons/"), ("Cost calculator", "/driving-lesson-cost-calculator/"), ("Test centres and pass rates", "/driving-test-centres/"), ("Learner guides", "/guides/"), ("DriveSQ Student Portal", "/drivesq-portal/")]), "soft")
    body += HOW + PORTAL + faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)


TOOLS = [("pass-rate-explorer", "Pass rate explorer", "Pick a test centre, your age and your car, and see the DVSA pass rates for people like you."),
         ("test-centre-finder", "Test centre finder", "Type your postcode district and see all eight Greater Manchester test centres, nearest first, with pass rates."),
         ("when-could-i-pass", "When could I pass?", "Put in your hours a week and see the date your lessons would finish, and when to book each test."),
         ("stopping-distance-calculator", "Stopping distance calculator", "Any speed, dry, wet or icy: thinking, braking and total distance in metres and car lengths."),
         ("show-me-tell-me", "Show me, tell me practice", "All 21 vehicle safety questions as flashcards, with the answers examiners expect."),
         ("manual-or-automatic-quiz", "Manual or automatic?", "Six quick questions and an honest recommendation."),
         ("highway-code-quiz", "Highway Code quick quiz", "Twelve questions on the rules learners most often get wrong.")]
TOOL_EXTRA = [("Cost calculator", "/driving-lesson-cost-calculator/", "Price any number of hours three ways."), ("Am I test ready?", "/am-i-ready-for-my-driving-test/", "An honest 18-point check.")]
def tlurl(slug): return f"/learner-tools/{slug}/"

SMTM = [("Tell me how you would check that the brakes are working before starting a journey.", "Brakes should not feel spongy or slack. Test them as you set off. The car should not pull to one side."),
    ("Tell me where you would find the recommended tyre pressures for this car and how tyre pressures should be checked.", "In the manufacturer's guide. Use a reliable pressure gauge, check and adjust when the tyres are cold, do not forget the spare, and refit the valve caps."),
    ("Tell me how you make sure your head restraint is correctly adjusted so it gives the best protection in a crash.", "The rigid part of the head restraint should be at least as high as your eyes or the top of your ears, and as close to the back of your head as is comfortable."),
    ("Tell me how you would check the tyres to make sure they have enough tread depth and that their general condition is safe to use on the road.", "No cuts or bulges, and at least 1.6 mm of tread across the central three quarters of the breadth of the tyre, around the whole outer circumference."),
    ("Tell me how you would check that the headlights and tail lights are working.", "Operate the switch (turning on the ignition if needed), then walk round the car."),
    ("Tell me how you would know if there was a problem with your anti-lock braking system.", "A warning light should come on if there is a fault with the anti-lock braking system."),
    ("Tell me how you would check the direction indicators are working.", "Turn on the hazard warning lights and walk round the car to check all the indicators."),
    ("Tell me how you would check the brake lights are working on this car.", "Press the brake pedal and use reflections in windows or doors, or ask someone to help."),
    ("Tell me how you would check the power-assisted steering is working before starting a journey.", "If the steering becomes heavy, the system may not be working. Before starting, apply gentle pressure to the wheel while starting the engine: you should feel a slight but noticeable movement. Or turn the wheel just after moving off."),
    ("Tell me how you would switch on the rear fog light(s) and explain when you would use them.", "Operate the switch (with ignition and dipped headlights on if needed) and check the warning light is on. Use them when visibility is seriously reduced, generally below 100 metres."),
    ("Tell me how you switch your headlight from dipped to main beam and explain how you would know the main beam is on.", "Operate the switch (with ignition or engine on if needed) and check the blue main beam warning light."),
    ("Open the bonnet and tell me how you would check that the engine has sufficient oil.", "Identify the dipstick or oil level indicator, and describe checking the oil level against the minimum and maximum markers."),
    ("Open the bonnet and tell me how you would check that the engine has sufficient engine coolant.", "Identify the high and low level markings on the header tank, or the radiator filler cap, and describe how to top up to the correct level."),
    ("Open the bonnet and tell me how you would check that you have a safe level of hydraulic brake fluid.", "Identify the reservoir and check the level against the high and low markings."),
    ("When it is safe to do so, can you show me how you wash and clean the rear windscreen?", "Show me: done while driving. Know where the rear wash and wipe control is before test day."),
    ("When it is safe to do so, can you show me how you wash and clean the front windscreen?", "Show me: done while driving. Use the front washer and wipers."),
    ("When it is safe to do so, can you show me how you would switch on your dipped headlights?", "Show me: done while driving. Know the light switch without looking down for long."),
    ("When it is safe to do so, can you show me how you would set the rear demister?", "Show me: done while driving. Press the heated rear window button."),
    ("When it is safe to do so, can you show me how you would operate the horn?", "Show me: done while driving. Press the horn only when the examiner asks and it is safe."),
    ("When it is safe to do so, can you show me how you would demist the front windscreen?", "Show me: done while driving. Set the fan, temperature and air direction to the windscreen, and use the heated screen if fitted."),
    ("When it is safe to do so, can you show me how you would open and close the side window?", "Show me: done while driving. Use the window switch or winder and keep control of the car.")]

HCQ = [("What is the national speed limit for a car on a single carriageway road?", ["50 mph", "60 mph", "70 mph"], 1, "60 mph on single carriageways, 70 mph on dual carriageways and motorways, unless signs say otherwise."),
    ("When may you enter a box junction when your exit is not clear?", ["Never", "When turning right and only stopped by oncoming traffic", "When the lights are green"], 1, "You may wait in the box to turn right if only oncoming traffic, or others turning right, stops you."),
    ("What is the minimum legal tyre tread depth for a car?", ["1 mm", "1.6 mm", "2.5 mm"], 1, "1.6 mm across the central three quarters of the tyre, around the whole circumference."),
    ("In wet weather, the gap to the vehicle in front should be at least:", ["Two seconds", "Four seconds", "Ten seconds"], 1, "Double the two-second gap in the wet. It is far more on ice."),
    ("A red X is showing above your lane on a motorway. What must you do?", ["Slow to 50 mph", "Leave that lane: it is closed", "Carry on with hazard lights"], 1, "A red X means the lane is closed and you must not drive in it."),
    ("Who has priority at an unmarked crossroads?", ["Traffic from the right", "The larger vehicle", "Nobody"], 2, "Nobody has priority at an unmarked junction. Approach slowly and be ready to give way."),
    ("You want to turn left into a side road and a pedestrian is waiting to cross it. What should you do?", ["Sound the horn", "Give way to them", "Turn quickly before they step out"], 1, "The Highway Code says you should give way to pedestrians crossing or waiting to cross a road you are turning into."),
    ("What does a flashing amber light at a pelican crossing mean?", ["Stop", "Give way to people on the crossing, then go if clear", "Speed up"], 1, "Give way to anyone still crossing. If it is clear you may go."),
    ("From what distance must you be able to read a number plate?", ["10 metres", "20 metres", "30 metres"], 1, "20 metres, with glasses or lenses if you need them."),
    ("When should you use rear fog lights?", ["In any rain", "When visibility is below about 100 metres", "At night on unlit roads"], 1, "Only when visibility is seriously reduced, and switch them off when it improves."),
    ("How much room should you leave when overtaking a cyclist at up to 30 mph?", ["At least 0.5 metres", "At least 1.5 metres", "A car door's width"], 1, "At least 1.5 metres, and more at higher speeds."),
    ("What is the typical overall stopping distance at 30 mph on a dry road?", ["12 metres", "23 metres", "36 metres"], 1, "23 metres: 9 metres thinking and 14 metres braking.")]

def tool_page(slug, title, desc, h1, lead, ticks, inner, qa, script="", extra=""):
    path = tlurl(slug); crumbs = [("PullAway", "/"), ("Free tools", "/learner-tools/"), (dict((a, b) for a, b, _ in TOOLS)[slug], None)]
    body = head(title, desc, path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, h1, lead, ticks)
    body += sec('<div class="narrow tool">' + inner + "</div>" + (f"<script>{script}</script>" if script else ""))
    body += extra
    body += sec(h("More free tools", "Other tools for learners") + chips([(n, tlurl(sl)) for sl, n, _ in TOOLS if sl != slug] + [(n, u) for n, u, _ in TOOL_EXTRA] + [("DriveSQ Student Portal", "/drivesq-portal/")]), "soft")
    body += HOW + faq_block(qa) + cta("Greater Manchester") + footer()
    write(path, body, 0.8)

def build_tools():
    C = {}
    for k, c in G.CENTRES.items():
        r = dvsa["centres"][k]; y = r["years"][YR]; zr = r["first"][YR]
        C[k] = dict(name=c["name"], lat=round(c["lat"], 4), lon=round(c["lon"], 4), p=y["p"], n=y["n"], m=y.get("m"), f=y.get("f"), first=zr["p"], firstn=zr["n"], zero=zr.get("zero"), auto=r["auto"][YR]["p"], auton=r["auto"][YR]["n"],
                    ages=[[str(a["age"]), a["p"], a["n"]] for a in r.get("age", []) if a.get("p") is not None and (a.get("n") or 0) >= 50], yrs=[[x, r["years"][x]["p"]] for x in sorted(r["years"])[-5:]], url=curl(k))
    outcodes = json.load(open(os.path.join(ROOT, "tools/data/outcodes.json")))
    OUT = {d: [round(outcodes[d]["latitude"], 4), round(outcodes[d]["longitude"], 4)] for d in COVER if d in outcodes and outcodes[d].get("latitude")}
    CJ = json.dumps(C, separators=(",", ":")); OJ = json.dumps(OUT, separators=(",", ":"))
    src = '<p class="fine rv">DVSA car driving test data by test centre, April 2025 to March 2026, published on GOV.UK under the Open Government Licence v3.0. National pass rate ' + str(NAT) + '%.</p>'
    copts = "".join(f'<option value="{k}">{esc(c["name"])}</option>' for k, c in G.CENTRES.items())

    # hub
    path = "/learner-tools/"; crumbs = [("PullAway", "/"), ("Free tools", None)]
    qa = [("Are the tools free?", "Yes. They are free to use and you do not need to book or sign in."), ("Do the tools save my answers?", "No. Everything runs on your own phone or computer and nothing is saved or sent."),
          ("Where do the pass rates come from?", "The DVSA's published car driving test data for each test centre, April 2025 to March 2026, under the Open Government Licence."), ("Are there more learning tools?", "Yes. Learners who book get the DriveSQ Student Portal, with theory practice, mock tests and videos.")]
    body = head("Free Tools for Learner Drivers in Greater Manchester | PullAway", "Nine free tools for learner drivers: pass rate explorer, test centre finder, lesson planner, cost calculator, stopping distances, show me tell me practice and more. Nothing saved, no sign-in.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Free <em>tools</em> for learner drivers", "Nine tools built on official DVSA figures and the Highway Code. No sign-in, nothing saved, and free whether or not you book with us.", ["Official DVSA data", "Nothing saved or sent", "No payment to book"])
    body += sec(h("The tools", "Pick one") + '<div class="grid g3c" style="margin-top:22px">' + "".join(f'<a class="card rv d{i % 3}" href="{u}" style="text-decoration:none;color:inherit"><h3>{esc(n)}</h3><p>{esc(d)}</p></a>' for i, (n, u, d) in enumerate([(n, tlurl(sl), d) for sl, n, d in TOOLS] + TOOL_EXTRA)) + "</div>")
    body += PORTAL + HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.9)

    # 1 pass rate explorer
    inner = h("Explore", "Pass rates for people like you") + f"""<div class="card rv" style="margin-top:20px"><div class="calc"><div class="row">
<div><label for="xC">Test centre</label><select id="xC">{copts}</select></div><div><label for="xA">Your age</label><select id="xA"></select></div>
<div><label for="xG">Car</label><select id="xG"><option value="all">Manual or not sure</option><option value="auto">Automatic</option></select></div>
<div><label for="xF">Attempt</label><select id="xF"><option value="first">First attempt</option><option value="all">Second or later</option></select></div></div></div></div>
<div id="xOut" class="grid" style="gap:12px;margin-top:16px" aria-live="polite"></div>{src}
<p class="fine">The DVSA publishes each of these figures separately. It does not publish a single rate for, say, 19-year-olds on a first attempt in an automatic, so we show each one rather than invent a combined number.</p>"""
    js = r"""(function(){var C=__C__,NAT=__NAT__;function g(i){return document.getElementById(i)}function bar(l,p,n,note){return '<div class="card"><div class="stat-l">'+l+'</div><div class="calc-out">'+p+'%</div><div class="meter"><i style="width:'+p+'%"></i></div><div class="stat-l">'+(n?n.toLocaleString('en-GB')+' tests. ':'')+(note||'')+'</div></div>'}
function ages(){var c=C[g('xC').value],v=g('xA').value;g('xA').innerHTML=c.ages.map(function(a){return '<option>'+a[0]+'</option>'}).join('');if(v)g('xA').value=v;if(g('xA').selectedIndex<0)g('xA').selectedIndex=0}
function run(){var c=C[g('xC').value],a=c.ages.filter(function(x){return x[0]==g('xA').value})[0],o='';var d=(c.p-NAT).toFixed(1);
o+=bar('Everyone at '+c.name,c.p,c.n,(d>=0?d+' points above':Math.abs(d)+' points below')+' the national '+NAT+'%.');
if(a)o+=bar('Age '+a[0]+' at '+c.name,a[1],a[2],'');
if(g('xG').value=='auto')o+=bar('Automatic cars at '+c.name,c.auto,c.auton,'');
if(g('xF').value=='first')o+=bar('First attempts at '+c.name,c.first,c.firstn,c.zero?c.zero+' of them passed with no faults at all.':'');
if(c.m&&c.f)o+='<div class="card"><div class="stat-l">Men '+c.m+'% and women '+c.f+'% at '+c.name+'. Last five years: '+c.yrs.map(function(y){return y[0].replace('-','/')+' '+y[1]+'%'}).join(', ')+'. <a href="'+c.url+'">Full '+c.name+' figures</a></div></div>';
g('xOut').innerHTML=o}
g('xC').addEventListener('change',function(){ages();run()});['xA','xG','xF'].forEach(function(i){g(i).addEventListener('change',run)});ages();run()})();""".replace("__C__", CJ).replace("__NAT__", str(NAT))
    tool_page("pass-rate-explorer", "Driving Test Pass Rate Explorer: Greater Manchester by Age and Centre | PullAway", "Choose a Greater Manchester test centre, your age, manual or automatic and first attempt or not, and see the DVSA pass rates that apply to you.",
              "Pass rate <em>explorer</em>", "Pick your test centre, age and car. See the official DVSA pass rates for people like you at all eight Greater Manchester centres.", ["Official DVSA figures", "Eight test centres", "Nothing saved"], inner,
              [("Which Greater Manchester test centre has the highest pass rate?", f"From April 2025 to March 2026 it was {max(C.values(), key=lambda x: x['p'])['name']} at {max(C.values(), key=lambda x: x['p'])['p']}%. The lowest was {min(C.values(), key=lambda x: x['p'])['name']} at {min(C.values(), key=lambda x: x['p'])['p']}%."),
               ("Does my age change my chance of passing?", "On average, yes: younger candidates pass more often in the DVSA figures. That is an average across thousands of people and says little about you."),
               ("Is the automatic pass rate lower?", "At most centres the automatic pass rate is a little lower than the overall rate. The likely reasons are about who chooses automatic, not the car."),
               ("Should I pick a centre by its pass rate?", "Usually not. Learn and take your test where you have practised.")], js)

    # 2 finder
    inner = h("Find", "Your nearest test centres") + f"""<div class="card rv" style="margin-top:20px"><div class="calc"><div><label for="fP">Your postcode, or just the first part</label><input type="text" id="fP" placeholder="For example M19 or BL3 4AB" autocomplete="postal-code" maxlength="9"></div><p class="fine" id="fMsg">Type a Greater Manchester postcode we cover.</p></div></div>
<div class="tbl rv" style="margin-top:16px"><table><thead><tr><th>Test centre</th><th class="n">Miles</th><th class="n">All cars</th><th class="n">First attempts</th><th class="n">Automatic</th></tr></thead><tbody id="fOut"></tbody></table></div>{src}<p class="fine">Distances are straight-line from the middle of your postcode district, rounded to the nearest mile.</p>"""
    js = r"""(function(){var C=__C__,O=__O__;function g(i){return document.getElementById(i)}function mi(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return Math.sqrt(x*x+y*y)*3958.8}
function run(){var v=g('fP').value.toUpperCase().replace(/[^A-Z0-9]/g,''),d=null;if(v.length>=5&&O[v.slice(0,v.length-3)])d=v.slice(0,v.length-3);else for(var n=4;n>=2;n--)if(O[v.slice(0,n)]){d=v.slice(0,n);break}
var ks=Object.keys(C),rows;if(d){var p=O[d];rows=ks.map(function(k){return[Math.max(1,Math.round(mi(p[0],p[1],C[k].lat,C[k].lon))),k]}).sort(function(a,b){return a[0]-b[0]});g('fMsg').textContent='Nearest to '+d+': '+C[rows[0][1]].name+', about '+rows[0][0]+' mile'+(rows[0][0]>1?'s':'')+'.'}
else{rows=ks.map(function(k){return['',k]});g('fMsg').textContent=v.length>1?'We do not have that postcode. We cover Greater Manchester, except Wigan.':'Type a Greater Manchester postcode we cover.'}
g('fOut').innerHTML=rows.map(function(r){var c=C[r[1]];return '<tr><td><a href="'+c.url+'">'+c.name+'</a></td><td class="n">'+r[0]+'</td><td class="n">'+c.p+'%</td><td class="n">'+c.first+'%</td><td class="n">'+c.auto+'%</td></tr>'}).join('')}
g('fP').addEventListener('input',run);run()})();""".replace("__C__", CJ).replace("__O__", OJ)
    tool_page("test-centre-finder", "Driving Test Centre Finder for Greater Manchester Postcodes | PullAway", "Type your postcode and see all eight Greater Manchester driving test centres ranked by distance, with DVSA pass rates for all cars, first attempts and automatics.",
              "Test centre <em>finder</em>", "Type your postcode. See every Greater Manchester test centre, nearest first, with its DVSA pass rates.", ["All eight centres", "Official DVSA figures", "Nothing saved"], inner,
              [("Which is my nearest driving test centre?", "Type the first part of your postcode above and the nearest centre is listed first."), ("Can I take my test at any centre?", "Yes. You can book any centre. Most learners pick the one near where they have lessons."),
               ("Is my postcode stored?", "No. The search happens on your own device."), ("Which areas does this cover?", "The Greater Manchester postcode districts DriveSQ teaches in. Wigan is not covered.")], js)

    # 3 planner
    inner = h("Plan", "From first lesson to test") + """<div class="card rv" style="margin-top:20px"><div class="calc"><div class="row">
<div><label for="wS">First lesson</label><input type="date" id="wS"></div><div><label for="wH">Hours you expect to need</label><input type="number" id="wH" min="2" max="120" step="2" value="40"></div>
<div><label for="wW">Lesson hours a week</label><select id="wW"><option>2</option><option>4</option><option>6</option><option>10</option><option>20</option></select></div>
<div><label for="wP">Private practice at home</label><select id="wP"><option value="0">None</option><option value="0.1">Some, most weeks</option><option value="0.2">Lots, every week</option></select></div></div></div></div>
<div id="wOut" class="grid" style="gap:12px;margin-top:16px" aria-live="polite"></div>
<p class="fine rv">This is arithmetic, not a promise. It does not know how long the wait for a practical test will be. Check live dates on GOV.UK, and remember you need a theory pass before you can book the practical test.</p>"""
    js = r"""(function(){function g(i){return document.getElementById(i)}var t=new Date();t.setDate(t.getDate()+7);g('wS').value=t.toISOString().slice(0,10);
function f(d){return d.toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})}function add(d,w){var x=new Date(d);x.setDate(x.getDate()+Math.round(w*7));return x}
function card(a,b,c){return '<div class="card"><div class="stat-l">'+a+'</div><div class="calc-out" style="font-size:1.5rem">'+b+'</div><div class="stat-l">'+c+'</div></div>'}
function run(){var s=new Date(g('wS').value),H=Math.max(2,+g('wH').value||40),W=+g('wW').value,P=+g('wP').value;if(isNaN(s)){g('wOut').innerHTML='';return}
var need=Math.ceil(H*(1-P)/2)*2,wk=Math.ceil(need/W),end=add(s,wk);
g('wOut').innerHTML=card('Lessons finish around',f(end),need+' hours of lessons at '+W+' a week is about '+wk+' week'+(wk>1?'s':'')+(P?'. Practice at home is assumed to save about '+(H-need)+' hours.':'.'))+
card('Book your theory test by',f(add(s,Math.min(2,wk/4))),'Start revising from your first lesson. You cannot book a practical test without a theory pass.')+
card('Look for a practical test date from',f(add(s,Math.max(1,wk/3))),'Waiting times are often long, so look early and agree the date with your instructor.')+
card('Mock test around',f(add(s,Math.max(1,wk-2))),'A full mock test near your test centre, about two weeks before the end.')}
['wS','wH','wW','wP'].forEach(function(i){g(i).addEventListener('input',run);g(i).addEventListener('change',run)});run()})();"""
    tool_page("when-could-i-pass", "When Could I Pass My Driving Test? Lesson Planner | PullAway", "Enter your start date, the hours you expect to need and how many lessons a week, and see when your lessons would finish and when to book your theory and practical tests.",
              "When could I <em>pass</em>?", "Put in your start date and how many hours a week you can do. See when your lessons would finish and when to book each test.", ["Takes one minute", "Nothing saved", "No payment to book"], inner,
              [("How long does it take to learn to drive?", "At one two-hour lesson a week, 40 hours takes about 20 weeks. An intensive course covers the same hours in days or a few weeks."),
               ("How many hours will I need?", "It varies. The DVSA's often-quoted average for people who pass is about 45 hours of lessons plus 22 hours of private practice."),
               ("When should I book my practical test?", "As soon as you have passed your theory test and your instructor agrees a realistic date. Waits can be long."), ("Does the planner include the wait for a test?", "No. Test availability changes daily, so check GOV.UK.")], js)

    # 4 stopping distance
    inner = h("Calculate", "Stopping distance at any speed") + """<div class="card rv" style="margin-top:20px"><div class="calc"><div><label for="sV">Speed: <b id="sVv">30</b> mph</label><input type="range" id="sV" min="10" max="70" step="5" value="30"></div>
<div><label for="sR">Road</label><select id="sR"><option value="1">Dry</option><option value="2">Wet (braking distance at least doubled)</option><option value="10">Ice or snow (up to ten times)</option></select></div></div></div>
<div class="grid g3c" style="margin-top:16px" aria-live="polite"><div class="card"><div class="stat-l">Thinking</div><div class="calc-out" id="sT"></div><div class="meter"><i id="sTb"></i></div></div>
<div class="card"><div class="stat-l">Braking</div><div class="calc-out" id="sB"></div><div class="meter"><i class="br" id="sBb"></i></div></div><div class="card"><div class="stat-l">Total</div><div class="calc-out" id="sA"></div><div class="stat-l" id="sC"></div></div></div>
<p class="fine rv">Based on the Highway Code's typical stopping distances for a car with good brakes and tyres and an alert driver. Real distances vary. Wet and icy figures apply the Highway Code's guidance that braking distance at least doubles in the wet and can be ten times greater on ice.</p>"""
    js = r"""(function(){function g(i){return document.getElementById(i)}function run(){var v=+g('sV').value,k=+g('sR').value,t=v*0.3048,b=v*v/20*0.3048*k,a=t+b;g('sVv').textContent=v;g('sT').textContent=Math.round(t)+' m';g('sB').textContent=Math.round(b)+' m';g('sA').textContent=Math.round(a)+' m';
g('sC').textContent='About '+Math.round(a/4)+' car lengths';g('sTb').style.width=Math.min(100,t/a*100)+'%';g('sBb').style.width=Math.min(100,b/a*100)+'%'}g('sV').addEventListener('input',run);g('sR').addEventListener('change',run);run()})();"""
    tool_page("stopping-distance-calculator", "Stopping Distance Calculator: Dry, Wet and Ice | PullAway", "Work out thinking, braking and total stopping distance at any speed from 10 to 70 mph, on dry, wet or icy roads, using the Highway Code's figures.",
              "Stopping distance <em>calculator</em>", "Slide to any speed, choose the road surface, and see thinking, braking and total stopping distance in metres and car lengths.", ["Highway Code figures", "Dry, wet and ice", "Nothing saved"], inner,
              [("What is the stopping distance at 30 mph?", "23 metres on a dry road: 9 metres thinking distance and 14 metres braking distance."), ("What is the stopping distance at 70 mph?", "96 metres on a dry road: 21 metres thinking and 75 metres braking."),
               ("How much longer is it in the rain?", "The Highway Code says braking distance is at least doubled on a wet road."), ("Do I need these for the theory test?", "Yes. Stopping distance questions are common.")], js,
              sec(h("Read more", "Stopping distances explained") + chips([("Stopping distances guide", "/guides/stopping-distances/"), ("Driving in rain", "/guides/driving-in-rain/") if os.path.isdir(os.path.join(ROOT, "guides/driving-in-rain")) else ("Learner guides", "/guides/")])))

    # 5 show me tell me
    inner = h("Practise", "Show me, tell me flashcards") + """<div class="card rv" style="margin-top:20px"><div class="flash"><div class="stat-l" id="mN"></div><div class="q" id="mQ"></div><div class="a" id="mA" hidden></div></div>
<div class="tbtn"><button type="button" class="pri" id="mShow">Show answer</button><button type="button" id="mNext">Next question</button><button type="button" id="mShuf">Shuffle</button></div></div>
<p class="fine rv">The questions are the DVSA's published 'show me, tell me' questions for car tests (GOV.UK, Open Government Licence v3.0). You are asked one 'tell me' question before driving and one 'show me' question while driving. A wrong answer is one driving fault.</p>"""
    js = r"""(function(){var Q=__Q__,i=0;function g(x){return document.getElementById(x)}function show(){g('mN').textContent='Question '+(i+1)+' of '+Q.length;g('mQ').textContent=Q[i][0];g('mA').textContent=Q[i][1];g('mA').hidden=true;g('mShow').textContent='Show answer'}
g('mShow').addEventListener('click',function(){g('mA').hidden=!g('mA').hidden;g('mShow').textContent=g('mA').hidden?'Show answer':'Hide answer'});g('mNext').addEventListener('click',function(){i=(i+1)%Q.length;show()});
g('mShuf').addEventListener('click',function(){for(var j=Q.length-1;j>0;j--){var k=Math.floor(Math.random()*(j+1)),t=Q[j];Q[j]=Q[k];Q[k]=t}i=0;show()});show()})();""".replace("__Q__", json.dumps(SMTM, separators=(",", ":")))
    allq = sec('<div class="narrow">' + h("All 21", "Every question and answer") + '<div class="prose rv"><ol>' + "".join(f"<li><b>{esc(q)}</b><br>{esc(a)}</li>" for q, a in SMTM) + "</ol></div></div>", "soft")
    tool_page("show-me-tell-me", "Show Me, Tell Me Questions 2026: Practice Flashcards | PullAway", "Practise all 21 show me, tell me questions for the car driving test as flashcards, with the answers examiners expect. 14 tell me and 7 show me questions.",
              "<em>Show me, tell me</em> practice", "All 14 'tell me' and 7 'show me' questions as flashcards. Say your answer out loud, then check it.", ["All 21 questions", "Answers examiners expect", "Nothing saved"], inner,
              [("How many show me, tell me questions are asked?", "Two: one 'tell me' question at the start, before you drive, and one 'show me' question while you are driving."), ("Can I fail for getting them wrong?", "Getting one or both wrong counts as one driving fault. You would only fail if you lost control of the car while answering."),
               ("Do I need to open the bonnet myself?", "You may be asked to open it and point things out. You do not have to touch a hot engine or pull out the dipstick."), ("Are the questions the same in every car?", "The questions are the same, but where the controls are differs. Practise in the car you will take your test in.")], js, allq)

    # 6 manual or auto quiz
    MQ = [("Do you think you will ever need to drive a manual car or van, for work or family?", 2), ("Would a cheaper first car, which is more often a manual, matter to you?", 1), ("Are you fairly confident with co-ordination, such as riding a bike or playing sport?", 1),
          ("Do nerves or anxiety make learning new physical skills hard for you?", -2), ("Will most of your driving be in stop-start city traffic?", -1), ("Do you want to pass in as few hours as possible?", -1)]
    inner = h("Decide", "Manual or automatic?") + '<div class="card rv" style="margin-top:20px">' + "".join(f'<div style="padding:10px 0;border-bottom:1px solid var(--line)"><b>{esc(q)}</b><div class="tbtn" style="margin-top:8px"><label><input type="radio" name="q{i}" value="{w}" class="mq"> Yes</label><label><input type="radio" name="q{i}" value="0" class="mq"> No</label></div></div>' for i, (q, w) in enumerate(MQ)) + \
            '<div class="note" style="margin-top:16px" aria-live="polite"><b id="qR">Answer the six questions.</b> <span id="qM"></span></div></div>' + f'<p class="fine rv">Both cost {money(P["hour"])} an hour with DriveSQ. A manual licence lets you drive both. An automatic licence covers automatics only.</p>'
    js = r"""(function(){var r=[].slice.call(document.querySelectorAll('.mq'));function run(){var c=r.filter(function(x){return x.checked}),s=0;c.forEach(function(x){s+=+x.value});if(c.length<6){document.getElementById('qR').textContent='Answered '+c.length+' of 6.';document.getElementById('qM').textContent='';return}
document.getElementById('qR').textContent=s>=2?'Manual looks right for you.':s<=-2?'Automatic looks right for you.':'It is close.';document.getElementById('qM').textContent=s>=2?'You are likely to need or want the wider licence, and the clutch should not hold you back for long.':s<=-2?'You will probably learn faster and with less stress, and most new electric cars are automatic anyway.':'Either would work. Try a first lesson and ask your instructor what they think after an hour.'}
r.forEach(function(x){x.addEventListener('change',run)})})();"""
    tool_page("manual-or-automatic-quiz", "Manual or Automatic? A Quick Quiz for Learner Drivers | PullAway", "Six honest questions to help you choose between manual and automatic driving lessons. Same price either way with DriveSQ.",
              "<em>Manual or automatic</em>?", "Six questions, an honest answer, and no sales pitch: both cost the same with us.", ["Six questions", "Same price either way", "Nothing saved"], inner,
              [("Is automatic easier to learn?", "For most people, yes, because there is no clutch or gear changing. How many hours you save varies."), ("Can I drive a manual with an automatic licence?", "No. An automatic licence covers automatic cars only. A manual licence covers both."),
               ("Is automatic more expensive?", f"Not with DriveSQ. Both are {money(P['hour'])} an hour."), ("Can I switch later?", "Yes. You can change during your lessons, or take a manual test later to upgrade your licence.")], js,
              COMPARE)

    # 7 highway code quiz
    inner = h("Quiz", "Twelve Highway Code questions") + """<div class="card rv" style="margin-top:20px"><div class="stat-l" id="hN"></div><div class="flash" style="min-height:0"><div class="q" id="hQ"></div></div><div class="opts" id="hO"></div><p class="a" id="hE" style="margin-top:12px" aria-live="polite"></p>
<div class="tbtn"><button type="button" class="pri" id="hNext" hidden>Next question</button></div></div>
<p class="fine rv">Written by PullAway from the Highway Code. These are not the official DVSA theory test questions. The Student Portal has fuller theory practice and mock tests.</p>"""
    js = r"""(function(){var Q=__Q__,i=0,s=0;function g(x){return document.getElementById(x)}function show(){if(i>=Q.length){g('hN').textContent='Finished';g('hQ').textContent='You scored '+s+' out of '+Q.length+'.';g('hO').innerHTML='';g('hE').textContent=s==Q.length?'Full marks.':'Have another go, or read the guides on the ones you missed.';g('hNext').textContent='Start again';g('hNext').hidden=false;return}
var q=Q[i];g('hN').textContent='Question '+(i+1)+' of '+Q.length;g('hQ').textContent=q[0];g('hE').textContent='';g('hNext').hidden=true;g('hNext').textContent='Next question';g('hO').innerHTML='';
q[1].forEach(function(o,k){var b=document.createElement('button');b.type='button';b.textContent=o;b.addEventListener('click',function(){if(!g('hNext').hidden)return;var all=g('hO').children;all[q[2]].className='ok';if(k==q[2])s++;else b.className='no';g('hE').textContent=(k==q[2]?'Correct. ':'Not quite. ')+q[3];g('hNext').hidden=false});g('hO').appendChild(b)})}
g('hNext').addEventListener('click',function(){if(i>=Q.length){i=0;s=0}else i++;show()});show()})();""".replace("__Q__", json.dumps(HCQ, separators=(",", ":")))
    tool_page("highway-code-quiz", "Highway Code Quiz: 12 Questions Learners Get Wrong | PullAway", "A quick 12-question Highway Code quiz on speed limits, box junctions, crossings, stopping distances and motorway signs, with the answer explained each time.",
              "Highway Code <em>quick quiz</em>", "Twelve questions on the rules learners most often get wrong, with the reason given after each answer.", ["12 questions", "Answers explained", "Nothing saved"], inner,
              [("Is this the real theory test?", "No. The real test has 50 multiple-choice questions and a hazard perception part. This is a short warm-up written by PullAway."), ("What is the theory test pass mark?", "43 out of 50 on the multiple-choice part, and 44 out of 75 on hazard perception."),
               ("Where can I do full mock tests?", "In the DriveSQ Student Portal and Learning Centre."), ("How do I book the theory test?", "On GOV.UK. Do not use unofficial booking sites, which charge extra.")], js,
              sec(h("Read more", "Guides on these rules") + chips([(x["title"].split(":")[0], gurl(x)) for x in M.GUIDES if x["slug"] in ("box-junctions", "pedestrian-crossings-explained", "stopping-distances", "smart-motorways", "eyesight-rules-for-driving")]), "soft"))


def jxurl(k): return f"/hard-junctions/{k}/"
def _svg(inner): return '<svg class="dia" viewBox="0 0 320 240" role="img" aria-label="Animated road diagram">' + inner + "</svg>"
def _car(path, dur, cls="car", begin="0s"): return f'<circle r="7" class="{cls}"><animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" path="{path}"/></circle>'
DIA = {
 "r": _svg('<path class="rd" stroke-width="34" d="M160 240V170M160 70V0M0 120H90M230 120H320"/><circle class="rd" stroke-width="34" cx="160" cy="120" r="52"/><circle cx="160" cy="120" r="30" fill="#b8e986"/><circle class="ln" cx="160" cy="120" r="52"/>'
            + _car("M168 240 V176 C 215 172 215 68 168 64 V0", "6s") + _car("M320 112 H228 C 210 60 110 60 100 112 H0", "7s", "oth", "2.5s") + '<text x="176" y="232">You: give way to the right</text>'),
 "m": _svg('<path class="rd" stroke-width="46" d="M0 90H320"/><path class="ln" d="M0 90H320"/><path class="rd" stroke-width="22" d="M0 215C120 215 150 118 250 104"/>'
            + _car("M0 215 C120 215 150 118 250 102 H320", "5s") + _car("M0 78 H320", "3.4s", "oth") + _car("M0 102 H320", "4.6s", "oth", "1.2s") + '<text x="12" y="40">Slip road: match the speed, then merge</text>'),
 "x": _svg('<path class="rd" stroke-width="40" d="M160 0V240M0 120H320"/><path class="ln" d="M160 0V96M160 144V240M0 120H136M184 120H320"/><rect x="140" y="100" width="40" height="40" fill="none" stroke="#f5c518" stroke-width="2"/><path d="M140 100L180 140M180 100L140 140" stroke="#f5c518" stroke-width="2"/>'
            + _car("M170 240 V132 C170 118 185 110 320 110", "6s") + _car("M150 0 V240", "4s", "oth", "0.5s") + '<text x="188" y="232">Wait, then turn when clear</text>'),
 "b": _svg('<path class="rd" stroke-width="70" d="M0 120H320"/><path class="ln" d="M0 120H320"/><path d="M0 142H320" stroke="#fff" stroke-width="3"/><rect x="0" y="143" width="320" height="12" fill="#b54a3a" opacity=".55"/><rect x="60" y="158" width="46" height="18" rx="4" fill="#64748b"/><rect x="200" y="158" width="46" height="18" rx="4" fill="#64748b"/>'
            + _car("M0 132 H40 C70 132 80 126 110 126 H180 C215 126 215 132 250 132 H320", "6s") + _car("M320 106 H0", "4.5s", "oth", "1s") + '<text x="10" y="205">Bus lane and parked cars: read the sign, hold back</text>'),
}
DIA_T = {"r": "How a roundabout flows", "m": "Joining a faster road", "x": "Turning right at a junction", "b": "Bus lanes and parked cars"}
DIA_C = {"r": "The green car gives way to traffic from the right, then follows its lane round to its exit.", "m": "The green car uses the slip road to match the speed of the traffic, then merges into a gap.",
         "x": "The green car waits for oncoming traffic to clear, then completes its right turn.", "b": "The green car keeps out of the bus lane and moves out and back around parked vehicles."}

VIDS = [(1, "Straight after the test"), (2, "Handshake moment"), (3, "Pass certificate in hand"), (4, "A learner's review"), (5, "In the car after passing"), (6, "Talking about lessons"), (7, "Fresh from the test"), (8, "Passed and showing the certificate"), (9, "Just passed with DriveSQ")]
VIDJS = """<script>document.querySelectorAll('.vid').forEach(function(b){b.addEventListener('click',function(){if(b.classList.contains('on'))return;document.querySelectorAll('.vid video').forEach(function(v){v.pause()});var v=document.createElement('video');v.src=b.getAttribute('data-v');v.controls=true;v.playsInline=true;v.autoplay=true;b.querySelector('img').replaceWith(v);b.classList.add('on')})});</script>"""
def vid_wall(items): return '<div class="vids rv">' + "".join(f'<button type="button" class="vid" data-v="/assets/media/review-{n}.mp4" aria-label="Play video: {esc(t)}"><img src="/assets/media/review-{n}.webp" alt="Learner who passed with DriveSQ: {esc(t.lower())}" loading="lazy" width="270" height="480"><span>{esc(t)}</span></button>' for n, t in items) + "</div>"
PASSES = sec(h("Pass stories", "Learners who passed with DriveSQ", "Short videos recorded by DriveSQ after real driving tests. Tap one to play.") + vid_wall(VIDS[:6]) + '<div class="contact rv"><a class="btn btn-ghost" href="/pass-stories/" style="color:var(--ink);border-color:var(--line)">See all pass stories</a></div>' + VIDJS)

def osm(lat, lon, d=0.022):
    return f'<iframe class="map rv" loading="lazy" title="Road map" src="https://www.openstreetmap.org/export/embed.html?bbox={lon - d * 1.6:.4f}%2C{lat - d:.4f}%2C{lon + d * 1.6:.4f}%2C{lat + d:.4f}&amp;layer=mapnik"></iframe><p class="fine rv">Map data © OpenStreetMap contributors. It shows the area around the town, not a test route.</p>'
def maplink(q): return "https://www.openstreetmap.org/search?query=" + re.sub(r"[^A-Za-z0-9]+", "+", q).strip("+")

def build_unique():
    JN = "These notes are general local knowledge written to help you practise. They are not official test routes: the DVSA does not publish routes, and an examiner can take you anywhere. Ask your instructor which junctions matter most for you."
    # ---------- hard junctions ----------
    path = "/hard-junctions/"; crumbs = [("PullAway", "/"), ("Hard junctions", None)]
    qa = [("Are these the driving test routes?", "No. The DVSA does not publish test routes, and examiners vary them. These are junctions near each centre that learners commonly find difficult, so they are worth practising."),
          ("Which junction type fails most learners?", "Nationally, the most common serious faults are poor observation at junctions and not using mirrors when changing direction. Roundabouts and right turns are where they show up most."),
          ("Can I practise these in my lessons?", "Yes. Tell DriveSQ which test centre you are using and ask for lessons on the roads around it."), ("Who wrote the notes?", "PullAway, from general local knowledge. Your DriveSQ instructor knows the current road layouts and will correct anything that has changed.")]
    body = head("Hard Junctions Near Greater Manchester Driving Test Centres | PullAway", "The junctions and roads learners find hardest near all eight Greater Manchester test centres, with real road names, animated diagrams and how to handle each one.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "The <em>hard junctions</em> near your test centre", "Real roads and junctions near all eight Greater Manchester test centres that learners find difficult, with animated diagrams and what to do at each.", [f"{sum(len(v) for v in RD.J.values())} junctions and roads", "Animated diagrams", "No payment to book"])
    body += sec(h("By test centre", "Choose your centre") + '<div class="grid g3c" style="margin-top:22px">' + "".join(f'<a class="card rv d{i % 3}" href="{jxurl(k)}" style="text-decoration:none;color:inherit"><h3>{esc(G.CENTRES[k]["name"])}</h3><p>{esc(", ".join(x[0] for x in RD.J[k][:3]))} and more.</p></a>' for i, k in enumerate(RD.J)) + f'</div><p class="fine rv">{JN}</p>')
    body += sec(h("The four situations", "What makes a junction hard") + '<div class="grid g2c" style="margin-top:22px">' + "".join(f'<div class="card rv"><h3>{DIA_T[k]}</h3>{DIA[k]}<p style="margin-top:12px">{DIA_C[k]}</p></div>' for k in "rmxb") + "</div>", "soft")
    body += HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.9)
    for k, js in RD.J.items():
        c = G.CENTRES[k]; name = c["name"]; s_ = CS[k]; path = jxurl(k); crumbs = [("PullAway", "/"), ("Hard junctions", "/hard-junctions/"), (name, None)]
        served = [t for t in G.T if nearest(t["lat"], t["lon"], 1)[0][1] == k]
        qa = [(f"What are the hardest junctions near {name} test centre?", f"Learners often mention {', '.join(x[0] for x in js[:-1])} and {js[-1][0]}. None of these is guaranteed to be on your test."),
              (f"Are these on the {name} driving test route?", "Nobody outside the DVSA can say. Routes are not published and examiners vary them. Practise the type of junction, not a memorised route."),
              (f"What is the pass rate at {name}?", f"{s_['p']}% across {num(s_['n'])} tests from April 2025 to March 2026, and {s_['first']}% for first attempts (DVSA)."),
              ("How do I get lessons on these roads?", f"Check your postcode above. Lessons are {money(P['hour'])} an hour with a {P['min_hours']}-hour minimum, and you can ask for practice around {name} test centre.")]
        body = head(f"Hard Junctions Near {name} Driving Test Centre: {len(js)} to Practise | PullAway", f"{len(js)} roads and junctions near {name} test centre that learners find hard: {', '.join(x[0] for x in js[:3])} and more, with diagrams and how to handle each.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
        body += hero(crumbs, f"Hard junctions near <em>{esc(name)}</em> test centre", f"{len(js)} real roads and junctions around {esc(name)} that catch learners out, what makes each one hard, and how to drive it.", [f"{len(js)} junctions and roads", f"{name} pass rate {s_['p']}%", "No payment to book"])
        body += sec('<div class="narrow">' + h("The list", f"What to practise around {esc(name)}") + "".join(
            f'<div class="jx rv"><div>{DIA[kind]}</div><div><h3>{i + 1}. {esc(n)}</h3><p><b>Why it is hard:</b> {esc(why)}</p><p><b>How to handle it:</b> {esc(how)}</p><p class="fine"><a href="{maplink(n.split(",")[0].split("(")[0] + " " + name)}" rel="noopener nofollow">Find it on the map</a></p></div></div>' for i, (n, kind, why, how) in enumerate(js)) + f'<p class="fine rv" style="margin-top:18px">{JN}</p></div>')
        body += sec(h("The map", f"Roads around {esc(name)}") + '<div style="margin-top:20px">' + osm(c["lat"], c["lon"]) + "</div>", "soft")
        body += sec(h("Your test", f"{esc(name)} test centre") + '<div style="margin-top:22px">' + centre_cards([(0, k)]) + "</div>")
        body += HOW + sec(h("More", f"More for {esc(name)}") + chips([(f"{name} test centre guide", curl(k)), (f"{name} by age and month", bturl(k))] + [(f"Driving lessons in {t['name']}", turl(t)) for t in served[:8]] + [(f"Hard junctions near {G.CENTRES[x]['name']}", jxurl(x)) for x in RD.J if x != k]), "soft")
        body += faq_block(qa) + cta(name) + footer(); write(path, body, 0.8)

    # ---------- pass stories ----------
    path = "/pass-stories/"; crumbs = [("PullAway", "/"), ("Pass stories", None)]
    qa = [("Are these real learners?", "Yes. They are videos DriveSQ recorded with its own learners after their driving tests, and they also appear on DriveSQ's website."), ("Did they learn with PullAway?", "They learned with DriveSQ. PullAway is DriveSQ's booking site, so anyone who books here is taught by the same DriveSQ instructors."),
          ("Why are there no names or scores?", "We only publish what each learner agreed to share, which is the video."), ("How do I get started?", f"Check your postcode at the top of the page. Lessons are {money(P['hour'])} an hour with a {P['min_hours']}-hour minimum, and no payment is taken here.")]
    body = head("Pass Stories: Learners Who Passed With DriveSQ | PullAway", "Nine short videos of learners who passed their driving test with DriveSQ, recorded straight after the test. PullAway learners are taught by the same instructors.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "<em>Pass stories</em>", "Short videos of learners who passed with DriveSQ, recorded straight after their test. Book here and you learn with the same instructors.", ["Real DriveSQ learners", "Recorded after the test", "No payment to book"])
    body += sec(h("Watch", "Nine learners, nine passes", "Tap a video to play it.") + vid_wall(VIDS) + VIDJS + f'<p class="fine rv">Videos © DriveSQ, shown with DriveSQ\'s permission. More on <a href="{G.DRIVESQ}">drivesq.co.uk</a>.</p>')
    body += PORTAL + HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.8)

    # ---------- learning hub ----------
    path = "/learning-hub/"; crumbs = [("PullAway", "/"), ("Learning hub", None)]
    qa = [("Who runs the learning hub?", "DriveSQ. The theory tools, mock tests, videos and Student Portal are DriveSQ's, at drivesq.co.uk. PullAway adds its own guides, junction notes and tools on this site."), ("Is it free?", "The Learning Centre on DriveSQ's website and everything on this page are free. The Student Portal is included when you book lessons."),
          ("Do I need to be a DriveSQ learner?", "Not for the free resources. The portal's lesson and progress tracking is for learners who have booked."), ("Where do I start?", "Start with the theory tools while you wait for your first lesson, then use the junction guides for your test centre.")]
    cards = [("DriveSQ Learning Centre", "Theory practice, mock tests, hazard perception help, road signs and a four-week theory plan.", G.DRIVESQ_RESOURCES, "Open on drivesq.co.uk"), ("DriveSQ Student Portal", "Your lessons, your progress and learning resources once you have booked.", "/drivesq-portal/", "What is in the portal"),
             ("Hard junctions", "Real junctions near your test centre, with animated diagrams.", "/hard-junctions/", "Choose your centre"), ("Learner guides", f"{len(M.GUIDES)} plain-English guides to the rules and the test.", "/guides/", "Read the guides"),
             ("Free tools", "Pass rate explorer, test centre finder, planner, quizzes and calculators.", "/learner-tools/", "Open the tools"), ("Pass stories", "Videos of learners who passed with DriveSQ.", "/pass-stories/", "Watch")]
    body = head("Learning Hub, Powered by DriveSQ | PullAway", "The PullAway learning hub, powered by DriveSQ (drivesq.co.uk): theory practice, mock tests, videos, junction guides, learner guides and free tools in one place.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Learning hub, <em>powered by DriveSQ</em>", f"Everything you need between lessons, in one place. The theory tools, videos and Student Portal come from DriveSQ at www.drivesq.co.uk.", ["Powered by DriveSQ", "Free to use", "No payment to book"])
    body += sec(h("Start here", "What is in the hub", f'Powered by <a href="{G.DRIVESQ}">DriveSQ · www.drivesq.co.uk</a>') + '<div class="grid g3c" style="margin-top:22px">' + "".join(f'<div class="card rv d{i % 3}"><h3>{esc(a)}</h3><p>{esc(b)}</p><p><a href="{u}">{esc(l)}</a></p></div>' for i, (a, b, u, l) in enumerate(cards)) + "</div>")
    body += sec('<div class="narrow">' + h("See it", "The DriveSQ Student Portal in one minute") + '<video class="wide-vid rv" controls playsinline preload="none" poster="/assets/media/learner-portal-poster.jpg"><source src="/assets/media/learner-portal.mp4" type="video/mp4"></video>' + f'<p class="fine rv">Video © DriveSQ. <a href="{G.DRIVESQ}">www.drivesq.co.uk</a></p></div>', "soft")
    body += sec(h("See the road", "Four situations every learner must master") + '<div class="grid g2c" style="margin-top:22px">' + "".join(f'<div class="card rv"><h3>{DIA_T[k]}</h3>{DIA[k]}<p style="margin-top:12px">{DIA_C[k]}</p></div>' for k in "rmxb") + "</div>")
    body += PASSES + HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.9)

    # ---------- test report ----------
    R = []
    for k, c in G.CENTRES.items():
        r = dvsa["centres"][k]; y = r["years"]; cur = y[YR]; ys = sorted(y); old = y[ys[0]]
        R.append(dict(k=k, name=c["name"], p=cur["p"], n=cur["n"], m=cur.get("m"), f=cur.get("f"), first=r["first"][YR]["p"], zero=r["first"][YR].get("zero") or 0, firstn=r["first"][YR]["n"], auto=r["auto"][YR]["p"], auton=r["auto"][YR]["n"],
                      cancel=(r.get("cancel") or {}).get("total"), weather=(r.get("cancel") or {}).get("weather"), prev=y["2024-25"]["p"], old=old["p"], oldy=ys[0], autoshare=round(100 * r["auto"][YR]["n"] / cur["n"]), autoold=r["auto"][ys[0]]["n"] if ys[0] in r["auto"] else None, oldn=old["n"]))
    R.sort(key=lambda x: -x["p"]); tot = sum(x["n"] for x in R); avg = round(sum(x["p"] * x["n"] for x in R) / tot, 1); top, bot = R[0], R[-1]
    autot = sum(x["auton"] for x in R); zt = sum(x["zero"] for x in R); gap = max(R, key=lambda x: (x["m"] or 0) - (x["f"] or 0)); up = max(R, key=lambda x: x["p"] - x["prev"]); dn = min(R, key=lambda x: x["p"] - x["prev"]); ash = max(R, key=lambda x: x["autoshare"])
    path = "/greater-manchester-driving-test-report/"; crumbs = [("PullAway", "/"), ("Test centres", "/driving-test-centres/"), ("Test report 2026", None)]
    finds = [f"<b>{num(tot)} car tests</b> were taken at the eight centres from April 2025 to March 2026. {avg}% were passed, against {NAT}% nationally.",
             f"<b>{top['name']} had the highest pass rate</b> at {top['p']}%. {bot['name']} had the lowest at {bot['p']}%, a gap of {round(top['p'] - bot['p'], 1)} points.",
             f"<b>{round(100 * autot / tot)}% of tests were in automatic cars</b> ({num(autot)} tests). The share was highest at {ash['name']}, at {ash['autoshare']}%.",
             f"<b>Automatic pass rates were lower than the overall rate at {sum(1 for x in R if x['auto'] < x['p'])} of the {len(R)} centres.</b> The widest gap was at {max(R, key=lambda x: x['p'] - x['auto'])['name']}, {max(R, key=lambda x: x['p'] - x['auto'])['p']}% overall against {max(R, key=lambda x: x['p'] - x['auto'])['auto']}% in automatics.",
             f"<b>{num(zt)} first-time candidates passed with no faults at all</b> across the eight centres.",
             f"<b>Men passed more often than women at {sum(1 for x in R if (x['m'] or 0) > (x['f'] or 0))} of the 8 centres.</b> The widest gap was at {gap['name']}: {gap['m']}% against {gap['f']}%.",
             f"<b>Biggest rise on the year before:</b> {up['name']}, {'up' if up['p'] >= up['prev'] else 'down'} {abs(round(up['p'] - up['prev'], 1))} points. <b>Biggest fall:</b> {dn['name']}, down {abs(round(dn['p'] - dn['prev'], 1))} points."]
    rows = "".join(f'<tr><td>{i + 1}. <a href="{curl(x["k"])}">{esc(x["name"])}</a></td><td class=n>{x["p"]}%</td><td class=n>{x["first"]}%</td><td class=n>{x["auto"]}%</td><td class=n>{x["m"]}%</td><td class=n>{x["f"]}%</td><td class=n>{num(x["zero"])}</td><td class=n>{num(x["n"])}</td></tr>' for i, x in enumerate(R))
    rows2 = "".join(f'<tr><td>{esc(x["name"])}</td><td class=n>{x["old"]}%</td><td class=n>{x["prev"]}%</td><td class=n>{x["p"]}%</td><td class=n>{num(x["oldn"])}</td><td class=n>{num(x["n"])}</td><td class=n>{x["autoshare"]}%</td><td class=n>{num(x["cancel"]) if x["cancel"] else ""}</td></tr>' for x in sorted(R, key=lambda x: x["name"]))
    qa = [("Which driving test centre in Greater Manchester has the highest pass rate?", f"{top['name']}, at {top['p']}% from April 2025 to March 2026. {R[1]['name']} was second at {R[1]['p']}%."), ("Which has the lowest pass rate?", f"{bot['name']}, at {bot['p']}%."),
          ("What is the average pass rate in Greater Manchester?", f"{avg}% across the eight centres in this report, weighted by the number of tests. The national rate for the same year was {NAT}%."), ("Where do the figures come from?", "The DVSA's car driving test data by test centre, published on GOV.UK under the Open Government Licence v3.0. PullAway has added the eight centres together and ranked them."),
          ("Can I quote this report?", "Yes. Please credit PullAway and link to this page. The underlying figures are the DVSA's."), ("Does a higher pass rate mean an easier test?", "No. The test is the same standard everywhere. Rates reflect who takes tests at each centre and the roads around it.")]
    body = head("Greater Manchester Driving Test Report 2026: All 8 Centres Ranked | PullAway", f"All eight Greater Manchester driving test centres ranked for 2025/26: {top['name']} highest at {top['p']}%, {bot['name']} lowest at {bot['p']}%. First-time, automatic, men and women, and zero-fault passes. DVSA data.", path,
                [{"@type": "Article", "headline": "Greater Manchester Driving Test Report 2026", "url": SITE + path, "dateModified": TODAY, "author": {"@type": "Organization", "name": "PullAway", "url": SITE + "/"}, "publisher": {"@type": "Organization", "name": "PullAway", "url": SITE + "/"}}, crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Greater Manchester <em>Driving Test Report</em> 2026", f"All eight test centres ranked on the DVSA's figures for April 2025 to March 2026: {num(tot)} tests, {avg}% passed.", ["Official DVSA figures", "All eight centres", "Free to quote with a link"])
    body += sec(f"""<div class="grid g4c">
<div class="card rv"><div class="stat" data-count="{avg}" data-suf="%">{avg}%</div><div class="stat-l">passed across Greater Manchester ({num(tot)} tests)</div><div class="bar"><i data-w="{avg}"></i></div></div>
<div class="card rv d1"><div class="stat" data-count="{top['p']}" data-suf="%">{top['p']}%</div><div class="stat-l">highest: {esc(top['name'])}</div><div class="bar"><i data-w="{top['p']}"></i></div></div>
<div class="card rv d2"><div class="stat" data-count="{bot['p']}" data-suf="%">{bot['p']}%</div><div class="stat-l">lowest: {esc(bot['name'])}</div><div class="bar"><i data-w="{bot['p']}"></i></div></div>
<div class="card rv d3"><div class="stat" data-count="{NAT}" data-suf="%">{NAT}%</div><div class="stat-l">national pass rate, same year</div><div class="bar"><i data-w="{NAT}"></i></div></div></div>""", "soft")
    body += sec('<div class="narrow">' + h("Key findings", "Seven things the figures show") + '<ol class="prose rv" style="margin-top:16px">' + "".join(f"<li style='margin-bottom:10px'>{x}</li>" for x in finds) + "</ol></div>")
    body += sec(h("The ranking", "All eight centres, highest pass rate first") + f'<div class="tbl rv" style="margin-top:20px"><table><thead><tr><th>Test centre</th><th class="n">All cars</th><th class="n">First attempts</th><th class="n">Automatic</th><th class="n">Men</th><th class="n">Women</th><th class="n">Zero-fault first passes</th><th class="n">Tests</th></tr></thead><tbody>{rows}</tbody></table></div>', "soft")
    body += sec(h("Then and now", f"How each centre has changed since {R[0]['oldy'].replace('-', '/')}") + f'<div class="tbl rv" style="margin-top:20px"><table><thead><tr><th>Test centre</th><th class="n">{R[0]["oldy"].replace("-", "/")}</th><th class="n">2024/25</th><th class="n">2025/26</th><th class="n">Tests then</th><th class="n">Tests now</th><th class="n">Automatic share now</th><th class="n">Tests cancelled by DVSA</th></tr></thead><tbody>{rows2}</tbody></table></div>'
                + '<p class="fine rv">Source: DVSA car driving test data by test centre, published on GOV.UK under the Open Government Licence v3.0. Years run April to March. "Tests cancelled by DVSA" covers cancellations for examiner leave, weather and medical reasons in 2025/26. Analysis and ranking by PullAway. The eight centres are those used by learners in the Greater Manchester areas DriveSQ teaches in.</p>')
    body += sec(h("Dig deeper", "Each centre in detail") + chips([(f"{x['name']} test centre", curl(x["k"])) for x in R] + [("Pass rate explorer", "/learner-tools/pass-rate-explorer/"), ("Test centre finder", "/learner-tools/test-centre-finder/"), ("Hard junctions", "/hard-junctions/")]), "soft")
    body += HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.9)

    # ---------- centre v centre ----------
    ks = list(G.CENTRES); pairs = [(a, b) for i, a in enumerate(ks) for b in ks[i + 1:] if miles(G.CENTRES[a]["lat"], G.CENTRES[a]["lon"], G.CENTRES[b]["lat"], G.CENTRES[b]["lon"]) <= 9]
    for a, b in pairs:
        A, B = G.CENTRES[a], G.CENTRES[b]; sa, sb = CS[a], CS[b]; d = max(1, round(miles(A["lat"], A["lon"], B["lat"], B["lon"]))); path = f"/driving-test-centres/compare/{a}-or-{b}/"; hi, lo = (A, B) if sa["p"] >= sb["p"] else (B, A); shi, slo = (sa, sb) if sa["p"] >= sb["p"] else (sb, sa)
        crumbs = [("PullAway", "/"), ("Test centres", "/driving-test-centres/"), (f"{A['name']} or {B['name']}", None)]
        row = lambda l, x, y: f"<tr><td>{l}</td><td class=n>{x}</td><td class=n>{y}</td></tr>"
        tb = row("Pass rate, all cars", f"{sa['p']}%", f"{sb['p']}%") + row("First attempts", f"{sa['first']}%", f"{sb['first']}%") + row("Automatic cars", f"{sa['auto']}%", f"{sb['auto']}%") + row("Men", f"{sa['m']}%", f"{sb['m']}%") + row("Women", f"{sa['f']}%", f"{sb['f']}%") + row("Tests taken", num(sa["n"]), num(sb["n"])) + row("Year before", f"{sa['pp']}%", f"{sb['pp']}%")
        ta = [t["name"] for t in G.T if nearest(t["lat"], t["lon"], 1)[0][1] == a][:5]; tbn = [t["name"] for t in G.T if nearest(t["lat"], t["lon"], 1)[0][1] == b][:5]
        qa = [(f"Is {A['name']} or {B['name']} easier to pass at?", f"{hi['name']} had the higher pass rate, {shi['p']}% against {slo['p']}% at {lo['name']}, from April 2025 to March 2026. The test standard is the same at both, so the difference comes from the candidates and the roads, not the examiners."),
              (f"How far apart are {A['name']} and {B['name']} test centres?", f"About {d} mile{'s' if d != 1 else ''} in a straight line."), ("Which should I choose?", "The one nearest to where you have your lessons, because you will know the roads. Ask your instructor if you live between the two."),
              ("Can I book either?", "Yes. You can book any test centre on GOV.UK.")]
        body = head(f"{A['name']} or {B['name']} Driving Test Centre? Pass Rates Compared | PullAway", f"{A['name']} against {B['name']} test centre: {sa['p']}% and {sb['p']}% pass rates for 2025/26, first attempts, automatics, and the hard junctions near each. DVSA data.", path, [crumbs_ld(crumbs, path), faq_ld(qa)])
        body += hero(crumbs, f"<em>{esc(A['name'])}</em> or <em>{esc(B['name'])}</em>?", f"The two test centres are about {d} mile{'s' if d != 1 else ''} apart. Here is how their DVSA pass rates, roads and nearby areas compare.", [f"{A['name']} {sa['p']}%", f"{B['name']} {sb['p']}%", "No payment to book"])
        body += sec('<div class="narrow">' + h("Side by side", f"{esc(A['name'])} against {esc(B['name'])}", f"{esc(hi['name'])} was {round(shi['p'] - slo['p'], 1)} points higher overall.") + f'<div class="tbl rv" style="margin-top:20px"><table><thead><tr><th>April 2025 to March 2026</th><th class="n">{esc(A["name"])}</th><th class="n">{esc(B["name"])}</th></tr></thead><tbody>{tb}</tbody></table></div><p class="fine rv">DVSA car driving test data, Open Government Licence v3.0.</p></div>')
        body += sec(h("The roads", "What you will meet near each") + f'<div class="grid g2c" style="margin-top:22px"><div class="card rv"><h3>Near {esc(A["name"])}</h3><ul>' + "".join(f"<li>{esc(x[0])}</li>" for x in RD.J[a]) + f'</ul><p><a href="{jxurl(a)}">Hard junctions near {esc(A["name"])}</a></p>' + (f"<p class='fine'>Nearest for {esc(', '.join(ta))}.</p>" if ta else "") + f'</div><div class="card rv d1"><h3>Near {esc(B["name"])}</h3><ul>' + "".join(f"<li>{esc(x[0])}</li>" for x in RD.J[b]) + f'</ul><p><a href="{jxurl(b)}">Hard junctions near {esc(B["name"])}</a></p>' + (f"<p class='fine'>Nearest for {esc(', '.join(tbn))}.</p>" if tbn else "") + "</div></div>", "soft")
        body += HOW + sec(h("More", "Keep comparing") + chips([(f"{A['name']} test centre", curl(a)), (f"{B['name']} test centre", curl(b)), ("Test report 2026", "/greater-manchester-driving-test-report/")] + [(f"{G.CENTRES[x]['name']} or {G.CENTRES[y]['name']}", f"/driving-test-centres/compare/{x}-or-{y}/") for x, y in pairs if (x, y) != (a, b) and (a in (x, y) or b in (x, y))]), "soft")
        body += faq_block(qa) + cta(f"{A['name']} and {B['name']}") + footer(); write(path, body, 0.6)
    global PAIRS; PAIRS = pairs


def build_about():
    path = "/about/"; crumbs = [("PullAway", "/"), ("About", None)]
    SQD = "https://sqdrivingschool.com/"; SQW = "https://www.sqwebsites.co.uk/"
    qa = [("Who owns PullAway?", "DriveSQ, a driving school based in Greater Manchester. Its website is www.drivesq.co.uk."), ("Who teaches the lessons?", "DriveSQ's instructors: approved driving instructors and trainee instructors licensed by the DVSA. DriveSQ tells you which you are booking."),
          ("Who built this website?", "SQ Websites, a Manchester web design studio, at www.sqwebsites.co.uk."), ("How are PullAway, DriveSQ and SQ Driving School connected?", "They are the same group. DriveSQ owns PullAway and powers SQ Driving School. All three give learners the DriveSQ Student Portal."),
          ("Is PullAway building its own app?", "Yes. PullAway is developing its own app and portal for driving schools, instructors and learners. It is not released yet. Until it is, learners use the DriveSQ Student Portal."),
          ("Does PullAway take payments?", "No. You send a booking request here and DriveSQ arranges your lessons and payment with you directly.")]
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": "PullAway", "url": SITE + "/", "parentOrganization": {"@type": "DrivingSchool", "name": "DriveSQ", "url": G.DRIVESQ}, "sameAs": [G.DRIVESQ, SQD]}
    body = head("About PullAway: Who Owns It, Who Teaches and Who Built It | PullAway", "PullAway is owned by DriveSQ. Lessons are taught by DriveSQ instructors, local knowledge comes from DriveSQ and SQ Driving School, and the site was built by SQ Websites.", path, [org, crumbs_ld(crumbs, path), faq_ld(qa)])
    body += hero(crumbs, "Who is behind <em>PullAway</em>", "PullAway is DriveSQ's booking site for driving lessons across Greater Manchester. Here is exactly who owns it, who teaches you and who built it.", ["Owned by DriveSQ", "DriveSQ instructors", "No payment to book"])
    body += sec(h("The group", "Four names, one team") + f"""<div class="grid g2c" style="margin-top:22px">
<div class="card rv"><h3>DriveSQ</h3><p>The driving school that owns PullAway and teaches every lesson booked here. Its instructors' day-to-day knowledge of Greater Manchester's roads and test centres is behind the area pages and guides on this site.</p><p><a href="{G.DRIVESQ}">www.drivesq.co.uk</a></p></div>
<div class="card rv d1"><h3>SQ Driving School</h3><p>DriveSQ's sister brand for Manchester lessons. It shares the same instructors, prices and local knowledge, and helped shape how PullAway explains lessons to new learners.</p><p><a href="{SQD}">sqdrivingschool.com</a></p></div>
<div class="card rv"><h3>PullAway</h3><p>This site: postcode-first booking, free learner tools and guides. PullAway is also building its own app and portal for driving schools, instructors and learners, separate from DriveSQ's. It is in development and not released yet. <a href="/for-schools/">PullAway for driving schools</a>.</p></div>
<div class="card rv d1"><h3>SQ Websites</h3><p>The Manchester web design studio that designed and built this website, as well as DriveSQ's and SQ Driving School's.</p><p><a href="{SQW}">www.sqwebsites.co.uk</a></p></div></div>""")
    body += sec(h("Why we exist", "Better lessons, and easier to keep track of") + """<div class="grid g3c" style="margin-top:22px">
<div class="card rv"><h3>For learners</h3><p>See your lessons and your progress skill by skill, and use a learning hub between lessons, so you always know how close you are to test standard.</p></div>
<div class="card rv d1"><h3>For instructors</h3><p>One organised place for the diary, each learner's lesson record and their progress, instead of paper notes and text messages.</p></div>
<div class="card rv d2"><h3>For good teaching</h3><p>The DVSA's standards for instructors are built around planning each lesson to the learner's progress, and trainee instructors must keep records of their training. Good records make that possible.</p></div></div>""")
    body += sec('<div class="narrow">' + h("What they share", "One portal for every learner") + f'<div class="prose rv"><p>Whether you book through PullAway, DriveSQ or SQ Driving School, you get the same thing afterwards: the DriveSQ Student Portal. It holds your lessons, your progress and a full set of learning resources. <a href="/drivesq-portal/">See what is in the portal</a>.</p><p>We tell you all this plainly because you should know who you are booking with. Your lessons, your instructor and your portal are DriveSQ\'s.</p></div></div>', "soft")
    body += PORTAL + HOW + faq_block(qa) + cta("Greater Manchester") + footer(); write(path, body, 0.7)


def main():
    build_js(); build_home()
    for k in G.BOROUGHS: build_borough(k)
    for t in G.T: build_town(t)
    for d in POSTCODE_PAGES: build_postcode(d)
    build_centres_index()
    for k in G.CENTRES: build_centre(k)
    for s, n in LESSONS: build_lesson(s, n)
    for s in BOROUGH_LESSONS:
        for k in G.BOROUGHS: build_lesson_borough(s, k)
    for n in M.N: build_neighbourhood(n)
    for u in M.UNIS: build_uni(u)
    build_guides_index()
    for g in M.GUIDES: build_guide(g)
    for pl in M.PLACES: build_place(pl)
    build_portal(); build_calculator(); build_ready(); build_tools(); build_unique(); build_about()
    for t in G.T: build_which_centre(t)
    for k in G.CENTRES: build_best_time(k)
    for sl in TOWN_LESSONS:
        for t in G.T: build_lesson_town(sl, t)
    build_instructor_jobs()
    build_prices(); build_terms()
    PAGES.append(("/for-schools/", 0.7))
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n" for u, p in PAGES) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    print(f"built {len(PAGES)} pages; covered districts: {len(COVER)}")


if __name__ == "__main__":
    main()
