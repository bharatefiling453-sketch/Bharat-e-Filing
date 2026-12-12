# FAST-DS 2026 page — WordPress setup

## Files

| File | What it is |
|---|---|
| `fast-ds-2026-wordpress.html` | **The code to paste.** Styles, page, script and Google FAQ schema in one file |
| `index.html` | Preview of the same page; open it in a browser to see how it looks |
| `docs/FAST-DS-Rules-2026-Notification-114-2026.pdf` | Official Rules (Notification No. 114/2026) |
| `docs/FAST-DS-2026-FAQs.pdf` | Official FAQs, Q1 to Q50 |
| `docs/FAST-DS-2026-Supplementary-FAQs.pdf` | Official Supplementary FAQs, Q51 to Q93 |

## Steps

1. **Upload the 3 PDFs** in WordPress: Media → Add New. Keep the file names exactly as above.
   - If WordPress puts them somewhere other than `https://www.bharatefiling.com/wp-content/uploads/2026/12/`, copy the folder URL from one uploaded file.
   - Then search the code for `wp-content/uploads/2026/12/` and replace it in the 3 download links.
2. **Create the page**: Pages → Add New, title `FAST-DS 2026`, permalink `/fast-ds-2026/`.
3. **Page template**: choose a full-width template with no theme header or footer, such as "Elementor Canvas", "Blank" or "Full width, no header".
   - The code has its own header, footer and full-width layout.
   - If your theme keeps its own header, the page still works; you'll just see both headers.
4. **Add one "Custom HTML" block** and paste the whole of `fast-ds-2026-wordpress.html` into it.
   - Do not use the Paragraph or Code block.
   - Admin users can save scripts. If a security plugin strips `<script>`, allow it for this page.
5. **SEO** (Yoast or Rank Math):
   - SEO title: `FAST-DS 2026: Declare Foreign RSUs, ESOPs & Assets | Bharat e-Filing`
   - Meta description: `FAST-DS 2026 eligibility, Category A 60% and Category B ₹1 lakh, RSU and ESOP rules, deadlines and documents. File before 31 December 2026 with a CA.`
   - Focus keyword: `FAST-DS 2026`. Secondary keywords: foreign assets disclosure scheme, RSU disclosure, Schedule FA, Black Money Act, ESOP foreign assets.
   - If your SEO plugin adds its own FAQ schema, turn that off for this page; the code already includes it.
6. **Preview on a phone and a laptop**, then publish.

## Built-in features

- **Consultation form:** WhatsApp only. It builds a message from what the client fills in and shows it for confirmation. "Confirm & open WhatsApp" then opens a chat with **+91 93514 66977**. Nothing is emailed or stored.
- **WhatsApp everywhere:**
  - scan-to-chat QR code in the corner on desktop
  - floating button and bottom bar on phones
  - QR code inside the consultation box
- **Email button:** opens the visitor's own email app with **info@bharatefiling.com** filled in and a drafted message for the free eligibility check.
- **Countdown** to 31 December 2026, 11:59:59 pm IST.
- **Cost calculator:** Category A at 60%, Category B at ₹1 lakh, compared with the Black Money Act, plus your fee tier.
- **Documents:** a broker-by-broker list for Schwab, E*TRADE, Morgan Stanley at Work, Fidelity, Computershare, Interactive Brokers, Vested / INDmoney, and bank accounts.
- **Pricing:** ₹25,000 (up to ₹20 lakh), ₹35,000 (₹20 lakh–₹1 crore), ₹50,000 (₹1–3 crore), ₹60,000 (₹3–5 crore), all + GST.
- **Tracking:** clicks, form steps and the WhatsApp lead are pushed to `dataLayer`, ready for Google Tag Manager.

## Before going live

- Ask the reviewing CA to read the page once. Every legal statement comes from the Rules and the official FAQs, which are cited on the page.
- After 31 December 2026, change the top strip and the countdown, or unpublish the page. The scheme closes then, but the payment stages run into 2027.

## Editing

The source is in `website/src/fast-ds/`: `body.html` for the page, `style.css`, `script.js`, and `build.py`, which holds the FAQs and schema. After editing, run `python3 src/fast-ds/build.py` from `website/` to rebuild both files.
