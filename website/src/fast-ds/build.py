# Builds the FAST-DS 2026 page for WordPress.
#   fast-ds/fast-ds-2026-wordpress.html  -> paste into ONE "Custom HTML" block (styles, page, script and schema in one)
#   fast-ds/index.html                   -> full preview page of the same code
# Run from website/: python3 src/fast-ds/build.py
# Facts come from Chapter IV of the Finance Act, 2026, the FAST-DS Rules, 2026 (Notification No. 114/2026)
# and the official FAQs (Q1-Q50) and Supplementary FAQs (Q51-Q93), kept in fast-ds/docs/.
import base64, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.bharatefiling.com"
URL = SITE + "/fast-ds-2026/"  # REPLACE if the WordPress page uses another slug
# After uploading the three PDFs in fast-ds/docs/ to WordPress Media, set this to their folder URL.
DOC_BASE = SITE + "/wp-content/uploads/2026/12/"

FAQ = [
 ("What is FAST-DS 2026?", "A one-time scheme in the Finance Act, 2026 to declare foreign assets or income missing from your ITR, for a fixed amount and immunity.", "FAQ Q1"),
 ("What is the last date for FAST-DS 2026?", "31 December 2026. The scheme opened on 16 August 2026.", "FAQ Q2, Q3"),
 ("Who is eligible for FAST-DS?", "Anyone resident in India when the income was earned or the asset was acquired, including today's NRIs and RNORs.", "FAQ Q6, Q7, Q90"),
 ("How much is Category A?", "60% of the value (30% tax + 30% additional), for a total up to ₹1 crore.", "FAQ Q17, Q18"),
 ("How much is Category B?", "A flat ₹1 lakh for all assets and years together, for a total up to ₹5 crore.", "FAQ Q19, Q82"),
 ("My RSUs were taxed in Form 16 but not shown in Schedule FA. Which category?", "Usually Category B, at ₹1 lakh. Untaxed dividends or gains go in Category A, in the same Form 1.", "FAQ Q52, Q71"),
 ("How are RSU shares valued?", "Higher of cost and the average of the day's high and low on 31 March 2026, at ₹94.6543 per USD.", "FAQ Q24, Q55"),
 ("How is a foreign bank account valued?", "Total deposits since opening, up to 31 March 2026, leaving out re-deposits.", "FAQ Q29"),
 ("Do I need to declare a foreign bank account under ₹20 lakh?", "Not if the money came from disclosed sources.", "FAQ Q67"),
 ("When do I pay?", "Within 2 months from the end of the month you get Form 2, or 2 more months at 1% a month.", "FAQ Q40–Q44"),
 ("What immunity do I get?", "No further tax, penalty or prosecution under the Black Money Act for what you declare.", "FAQ Q48"),
 ("What if my assets are above ₹5 crore?", "FAST-DS is not available. Category A is capped at ₹1 crore.", "FAQ Q15, Q16"),
 ("Can I file more than one Form 1?", "No. One combined Form 1, which you can refile until Form 2 is issued.", "FAQ Q84, Q86"),
 ("Can I claim foreign tax credit?", "No, not under the scheme.", "FAQ Q87"),
 ("Is my declaration confidential?", "Yes, like an income tax return.", "FAQ Q75"),
 ("What does Bharat e-Filing charge?", "₹25,000 up to ₹20 lakh, ₹35,000 up to ₹1 crore, ₹50,000 up to ₹3 crore and ₹60,000 up to ₹5 crore, plus GST.", ""),
]

def read(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()

root = os.path.dirname(os.path.dirname(HERE))  # website/
logo = "data:image/webp;base64," + base64.b64encode(open(os.path.join(root, "assets/img/bef-logo.webp"), "rb").read()).decode()
qr = read("wa-qr.svg").replace("<svg ", '<svg role="img" aria-label="QR code: chat with Bharat e-Filing on WhatsApp" ', 1)
mark_src = open(os.path.join(root, "assets/img/bef-mark.svg"), encoding="utf-8").read()

counter = {"n": 0}
def mark():
    # unique gradient ids for every inline copy of the logo mark
    counter["n"] += 1
    n = counter["n"]
    s = mark_src.replace('id="o"', f'id="fdm-o{n}"').replace('id="g"', f'id="fdm-g{n}"')
    s = s.replace("url(#o)", f"url(#fdm-o{n})").replace("url(#g)", f"url(#fdm-g{n})")
    s = s.replace(' role="img" aria-label="Bharat eFiling"', ' aria-hidden="true"')
    return s.strip()

body = read("body.html")

# Email links are written into the HTML so they work even if scripts are blocked
from urllib.parse import quote
MAIL_TO = "info@bharatefiling.com"
MAIL_SUBJECT = "FAST-DS 2026 – free eligibility check"
MAIL_BODY = "\n".join([
    "Hello Bharat e-Filing team,", "",
    "I would like a free eligibility check under FAST-DS 2026.", "",
    "Name:", "Mobile / WhatsApp:", "Company:", "Broker:",
    "Holdings (RSUs / ESOPs / ESPP / foreign bank account / other):",
    "ITR filed as (resident / RNOR / non-resident / not filed):",
    "Approximate value on 31 March 2026:", "",
    "Attached: broker statements, Form 16 for vesting years, ITRs.", "",
    "Thank you,"])
q = lambda t: quote(t, safe="")
mailto = f"mailto:{MAIL_TO}?subject={q(MAIL_SUBJECT)}&body={q(MAIL_BODY)}"
gmail = f"https://mail.google.com/mail/?view=cm&fs=1&to={MAIL_TO}&su={q(MAIL_SUBJECT)}&body={q(MAIL_BODY)}"
outlook = f"https://outlook.live.com/mail/0/deeplink/compose?to={MAIL_TO}&subject={q(MAIL_SUBJECT)}&body={q(MAIL_BODY)}"
body = body.replace("{{MAILTO}}", html.escape(mailto)).replace("{{GMAIL}}", html.escape(gmail)).replace("{{OUTLOOK}}", html.escape(outlook))
body = body.replace("{{LOGO}}", logo).replace("{{QR}}", qr).replace("{{DOC_BASE}}", DOC_BASE)
while "{{MARK}}" in body:
    body = body.replace("{{MARK}}", mark(), 1)

faq_html = "\n".join(
    f'''          <details>
            <summary>{html.escape(q, quote=False)}</summary>
            <div class="fd-a"><p>{html.escape(a, quote=False)}{(" <small>(" + html.escape(ref, quote=False) + ")</small>") if ref else ""}</p></div>
          </details>''' for q, a, ref in FAQ)
body = body.replace("<!--FAQ-ITEMS-->", faq_html)

# Company strip: "We handle RSUs and ESPPs from" (marks from Simple Icons, CC0; names alone where no mark exists)
logos = json.load(open(os.path.join(HERE, "logos.json"), encoding="utf-8"))
def slug(n):
    return re.sub(r"[^a-z0-9]", "", n.lower())
sym = "".join(f'<symbol id="fd-co-{slug(l["name"])}" viewBox="0 0 24 24"><path d="{l["path"]}"/></symbol>' for l in logos if l["path"])
def items(hidden):
    li = []
    for l in logos:
        mark = f'<svg width="22" height="22" aria-hidden="true"><use href="#fd-co-{slug(l["name"])}"/></svg>' if l["path"] else ""
        li.append(f"<li>{mark}<span>{html.escape(l['name'], quote=False)}</span></li>")
    aria = ' aria-hidden="true"' if hidden else ""
    return f"<ul{aria}>" + "".join(li) + "</ul>"
strip = (f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{sym}</svg>'
         f'<section class="fd-logos" aria-label="Companies whose RSUs and ESPPs we handle"><p>We handle RSUs and ESPPs from</p>'
         f'<div class="fd-logos__track">{items(False)}{items(True)}</div></section>')
body = body.replace("<!--LOGOS-->", strip)
assert "{{" not in body, re.findall(r"\{\{\w+\}\}", body)

schema = {"@context": "https://schema.org", "@graph": [
  {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
    {"@type": "ListItem", "position": 2, "name": "Income Tax", "item": SITE + "/income-tax/"},
    {"@type": "ListItem", "position": 3, "name": "FAST-DS 2026", "item": URL}]},
  {"@type": "Service", "name": "FAST-DS 2026 Filing (Foreign Assets of Small Taxpayers – Disclosure Scheme)",
   "serviceType": "Declaration of foreign assets and income under FAST-DS 2026, including RSUs, ESOPs and ESPP",
   "provider": {"@type": "Organization", "name": "Bharat e-Filing", "url": SITE + "/", "email": "info@bharatefiling.com", "telephone": "+91-9351466977"},
   "areaServed": {"@type": "Country", "name": "India"}, "url": URL,
   "offers": [
     {"@type": "Offer", "name": "Assets up to ₹20 lakh", "price": "25000", "priceCurrency": "INR"},
     {"@type": "Offer", "name": "Assets ₹20 lakh to ₹1 crore", "price": "35000", "priceCurrency": "INR"},
     {"@type": "Offer", "name": "Assets ₹1 crore to ₹3 crore", "price": "50000", "priceCurrency": "INR"},
     {"@type": "Offer", "name": "Assets ₹3 crore to ₹5 crore", "price": "60000", "priceCurrency": "INR"}]},
  {"@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in FAQ]}]}
ld = json.dumps(schema, ensure_ascii=False, indent=2)

snippet = (
    "<!-- Bharat e-Filing · FAST-DS 2026 page. Paste this whole file into ONE WordPress \"Custom HTML\" block. -->\n"
    "<style>\n" + read("style.css") + "\n</style>\n\n" + body + "\n\n<script>\n" + read("script.js") + "\n</script>\n"
    '<script type="application/ld+json">\n' + ld + "\n</script>\n"
)

out_dir = os.path.join(root, "fast-ds")
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "fast-ds-2026-wordpress.html"), "w", encoding="utf-8").write(snippet)

TITLE = "FAST-DS 2026: Declare Foreign RSUs, ESOPs & Assets | Bharat e-Filing"
DESC = "FAST-DS 2026 eligibility, Category A 60% and Category B ₹1 lakh, RSU and ESOP rules, deadlines and documents. File before 31 December 2026 with a CA."
snippet_body = snippet[snippet.index("</style>") + len("</style>"):]
preview = f'''<!DOCTYPE html>
<html lang="en-IN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{html.escape(TITLE, quote=False)}</title>
    <meta name="description" content="{html.escape(DESC)}" />
    <link rel="canonical" href="{URL}" />
    <style>body{{margin:0}}</style>
    <style>
{read("style.css")}
    </style>
  </head>
  <body>
{snippet_body}
  </body>
</html>
'''
open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(preview)
print("built fast-ds/fast-ds-2026-wordpress.html", len(snippet), "bytes;", len(FAQ), "FAQs")
print("title", len(TITLE), "desc", len(DESC))
