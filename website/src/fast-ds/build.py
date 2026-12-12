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
 ("What is FAST-DS 2026?", "The Foreign Assets of Small Taxpayers – Disclosure Scheme, 2026 is a one-time voluntary scheme in Chapter IV (sections 130 to 144) of the Finance Act, 2026. It lets eligible taxpayers declare undisclosed foreign assets or income, or foreign assets missing from Schedule FA, on payment of a fixed tax or fee.", "Official FAQ Q1"),
 ("What is the last date to file under FAST-DS?", "31 December 2026. No declaration can be filed after this date. The scheme opened on 16 August 2026.", "Official FAQ Q2, Q3"),
 ("Who is eligible for FAST-DS 2026?", "Anyone who was resident in India in the year the foreign income was earned or the asset was acquired, including people who are now NRIs or RNORs. Individuals, HUFs, firms, LLPs, companies, AOPs and trusts can all declare.", "Official FAQ Q6, Q7, Q90"),
 ("How much do I pay in Category A?", "Tax of 30% plus an equal additional amount, a total of 60% of the undisclosed foreign asset or income, for a combined value up to ₹1 crore. For example, a ₹60 lakh account and ₹20 lakh of income cost ₹48 lakh.", "Official FAQ Q17, Q18"),
 ("How much do I pay in Category B?", "A single flat fee of ₹1 lakh for all assets and all years together, as long as their total value is up to ₹5 crore. It is not charged per asset or per year.", "Official FAQ Q19, Q82, Q83"),
 ("My RSU perquisite was taxed in Form 16 but I never filled Schedule FA. Which category applies?", "Usually Category B, because the shares were acquired from income already offered to tax, so one ₹1 lakh fee covers them. Any dividends or sale gains never shown in your ITR fall in Category A. Both can go in one Form 1.", "Supplementary FAQ Q52, Q71"),
 ("Can an NRI or a returning NRI use FAST-DS?", "Yes, if you were resident in India in the year the income was earned or the asset was acquired. Assets bought while non-resident or RNOR and not reported after becoming resident can be declared under Category B.", "Official FAQ Q7; Supplementary FAQ Q62, Q63"),
 ("What if my foreign assets are worth more than ₹5 crore?", "You cannot use FAST-DS. Category B is limited to ₹5 crore of assets in total, and Category A to ₹1 crore of assets and income together.", "Official FAQ Q15, Q16, Q20"),
 ("Which valuation date and exchange rate apply?", "Value as on 31 March 2026, converted at the RBI reference rate on that date. For US dollars this is ₹94.6543, the rate published on 30 March 2026, as no rate was published on 31 March.", "Official FAQ Q4; Supplementary FAQ Q55"),
 ("How are RSU and other listed shares valued?", "At the higher of the cost and the average of the lowest and highest price on 31 March 2026. Fractional shares are valued at their exact quantity.", "Official FAQ Q24; Supplementary FAQ Q73"),
 ("How is a foreign bank account valued?", "At the sum of all deposits since the account was opened up to 31 March 2026, leaving out re-deposits of money withdrawn from the same account. If the account was declared earlier under Chapter VI of the Black Money Act, only deposits since then count.", "Official FAQ Q29"),
 ("When do I have to pay?", "You get the order in Form 2 within one month from the end of the month you file. Pay within two months from the end of the month you receive it, or within two further months with 1% interest per month. Payment can be made in parts.", "Official FAQ Q40 to Q44"),
 ("What immunity does FAST-DS give?", "Immunity from further tax, penalty and prosecution under the Black Money Act, 2015 for the income or assets declared. The declared amount is also not added to your total income.", "Official FAQ Q48"),
 ("Is my FAST-DS declaration confidential?", "Yes. It is kept confidential in the same way as an income tax return.", "Supplementary FAQ Q75"),
 ("Do I need to declare a small foreign bank account below ₹20 lakh?", "Not if the deposits came from disclosed sources. A declaration is needed if the account holds undisclosed income or unexplained deposits.", "Supplementary FAQ Q67"),
 ("Can I file more than one Form 1?", "No. Only one consolidated Form 1 is allowed, listing every asset and income. You can refile it to fix mistakes until Form 2 is issued, but not after.", "Supplementary FAQ Q84, Q86"),
 ("Can I claim foreign tax credit under FAST-DS?", "No. DTAA or foreign tax credit is not allowed in the scheme; it can only be claimed in the income tax return of the relevant year.", "Supplementary FAQ Q87"),
 ("When is FAST-DS not available?", "For proceeds of crime under proceedings of the Prevention of Money-laundering Act, 2002, and for income or assets of a year in which a Black Money Act assessment is already completed.", "Official FAQ Q50; Supplementary FAQ Q64"),
 ("How is a joint foreign account declared?", "Each joint holder declares their own share. The value is split by each holder’s definite share, or equally if shares are not ascertainable, and each holder’s limit is tested separately.", "Supplementary FAQ Q56 to Q59"),
 ("How is a gifted or inherited foreign asset treated?", "The donor’s cost of acquisition becomes your cost. If the donor bought it from disclosed money, it can be declared under Category B for ₹1 lakh.", "Supplementary FAQ Q80"),
 ("Can I still declare after an income tax search or survey?", "Yes, unless a Black Money Act assessment for that year is already completed or the asset is proceeds of crime under PMLA proceedings.", "Supplementary FAQ Q88"),
 ("What is the 20% tolerance in valuation?", "If the officer’s value of an asset differs from your declared value by up to 20%, your declaration stays valid. It does not apply to bank accounts.", "Rule 5(2); Supplementary FAQ Q76, Q77"),
 ("How much does Bharat e-Filing charge for FAST-DS?", "₹25,000 for assets up to ₹20 lakh, ₹35,000 for ₹20 lakh to ₹1 crore, ₹50,000 for ₹1 crore to ₹3 crore and ₹60,000 for ₹3 crore to ₹5 crore, plus 18% GST. This is separate from the amount payable under the scheme.", ""),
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
body = body.replace("{{LOGO}}", logo).replace("{{QR}}", qr).replace("{{DOC_BASE}}", DOC_BASE)
while "{{MARK}}" in body:
    body = body.replace("{{MARK}}", mark(), 1)

faq_html = "\n".join(
    f'''          <details>
            <summary>{html.escape(q, quote=False)}</summary>
            <div class="fd-a"><p>{html.escape(a, quote=False)}{(" <small>(" + html.escape(ref, quote=False) + ")</small>") if ref else ""}</p></div>
          </details>''' for q, a, ref in FAQ)
body = body.replace("<!--FAQ-ITEMS-->", faq_html)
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
