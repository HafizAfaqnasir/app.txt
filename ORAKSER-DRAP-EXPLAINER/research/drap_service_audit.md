# DRAP Regulatory Framework — Service Audit

Prepared: 11 Dec 2026 · Status: **PARTIAL. Needs client and regulatory review before the script locks.**

## 0. Source access (read this first)

| Source | Result |
|---|---|
| https://www.dra.gov.pk/ | **Not reachable** from the production environment (network policy blocks the host). |
| https://edrap.dra.gov.pk/ | **Not reachable** (same reason). |
| Web search index (titles and snippets of dra.gov.pk PDFs, psw.gov.pk, trade.gov) | Reachable. The facts below come from these snippets, not from reading the full official texts. |

Every fact is tagged:
- **[V-snippet]**: matches text quoted from an official DRAP document in search results. Confirm against the full current text.
- **[3P]**: third-party source. Must be confirmed.
- **[UNVERIFIED]**: general knowledge. Do not put it on screen until confirmed.

## 1. The authority

- The Drug Regulatory Authority of Pakistan (DRAP) regulates therapeutic goods in Pakistan under the DRAP Act 2012. [UNVERIFIED: Act text not read]
- Product families the film names: medicines (drugs), biological products, medical devices, and alternative medicines and health products. [V-snippet for alternative medicines and devices; UNVERIFIED for the exact definition of "therapeutic goods"]
- DRAP applications are digital. PSW says: "no DRAP office visits or manual submission of applications". DRAP runs an e-services portal for applying and tracking. [V-snippet, psw.gov.pk/drap] The film does **not** show any portal UI.

## 2. Three regimes the film must keep apart

### 2.1 Drug product REGISTRATION (allopathic medicines, biologicals)
- Legal basis: Drugs (Licensing, Registering and Advertising) Rules 1976. These cover "grant of Drug Manufacturing Licenses, registration of drugs, promotion to the professionals". [V-snippet]
- A 2025 amendment to Rule 30 exists (S.R.O. 1047(I)/2025). [V-snippet, content not read]
- Advertising rules for therapeutic goods were in draft in 2022. Final status unknown. [V-snippet]

### 2.2 ENLISTMENT (alternative medicines and health products)
- Legal basis: Alternative Medicines and Health Products (Enlistment) Rules 2014. [V-snippet]
- Scope: non-prescription herbal, homeopathic, vitamin and mineral products. "Health products" include food supplements, nutritional products and dietetic foods for infants. [V-snippet]
- Handled by DRAP's Division of Health & OTC, which enlists **manufacturers, importers and their products**. [V-snippet]
- Courts have had disputes over whether a product is a "drug" or an "alternative medicine". **The film must not say which regime applies to a given product.** [V-snippet]

### 2.3 ESTABLISHMENT LICENSING (who may manufacture or import)
- Drug manufacturing licences come under the 1976 Rules. [V-snippet] Licensing board names are not confirmed. [UNVERIFIED]
- Medical devices: enlistment or registration can only be applied for by (a) an establishment licensed to manufacture devices, or (b) an importer acting as authorized representative with a valid establishment licence. [V-snippet, Medical Devices Rules 2017]

## 3. Medical devices: Medical Devices Rules 2017 (as amended)

| Item | Finding | Tag |
|---|---|---|
| Risk classes | A, B, C, D | V-snippet |
| Class A | **Enlistment** | V-snippet |
| Class B, C, D | **Registration** | V-snippet |
| Forms | Form 6 (local A), Form 6A (imported A), Form 7 (local B/C/D), Form 7A (imported B/C/D) | V-snippet |
| Prerequisite | Establishment licence (manufacture, or import as authorized representative) | V-snippet |
| Fees | PKR 5,000 to 50,000 depending on class and origin | **3P, likely outdated. Never on screen.** |
| Temporary exemptions | S.R.O. 224 of 2023 deferred enlistment/registration for some classes until 2023–2024 | V-snippet. Current status unknown. Never on screen. |
| Foreign manufacturers | Must appoint a registered agent / authorized representative in Pakistan | 3P (trade.gov) |

**Film decision:** Scene 05 may show *Class A leads to Enlistment; Classes B, C, D lead to Registration*, each sitting on a separate **Establishment Licence** platform, with separate *Local* and *Import* paths. No fees, form numbers or deadlines on screen.

## 4. Renewals and variations
- Not verified from any source in this session. [UNVERIFIED] The film names "Renewals & Variations" only as a service heading, with no timelines or conditions.

## 5. Safe on-screen claims vs. forbidden claims

**Safe (with the verification above):**
- "DRAP regulates medicines, biological products, medical devices and alternative medicines and health products."
- "Product registration, product enlistment and establishment licensing are separate processes."
- "Medical device requirements depend on risk class (A–D) and on whether the device is made locally or imported."

**Never in the film:**
- The DRAP logo, government emblem, or any stamp or certificate (real or made up).
- "Approved", "guaranteed approval", "fast-track", or any time promise.
- Real portal screens, logins, application numbers.
- Any line suggesting Orakser is DRAP, partners with it, or is endorsed by it.

## 6. Open items: confirm before the script locks
1. A regulatory professional at Orakser should confirm sections 2–4 against current DRAP texts. Snippet-level research is not legal advice.
2. Should biologicals be described separately, or under "medicines"? (Their registration route sits under the drug rules; the brief shows cold-chain visuals.)
3. Has the medical-device exemption window (S.R.O. 224/2023) ended?
4. To verify ourselves, the network allowlist needs `www.dra.gov.pk` and `edrap.dra.gov.pk` added.

## Sources
- [Medical Devices Rules 2017, updated to April 2022 (DRAP PDF)](https://www.dra.gov.pk/wp-content/uploads/2022/10/Medical-Devices-Rules-2017-updated-upto-april-2022-2.pdf)
- [Medical Devices Rules 2017 as notified 16.01.2018 (DRAP PDF)](https://www.dra.gov.pk/wp-content/uploads/2022/02/FFMedicalDevicesRules2017Notifiedon16-01-2018-1.pdf)
- [Amendment of Form 6A / 7A, 18.03.2022 (DRAP PDF)](https://www.dra.gov.pk/wp-content/uploads/2022/03/Notification-of-Amendments-in-Form-6A-and-Form-7A-of-the-Medical-Devices-Rrules-2017-18.03.2022.pdf)
- [S.R.O. 224 of 2023 (DRAP PDF)](https://www.dra.gov.pk/wp-content/uploads/2023/02/S.R.O.-224-of-2023-Notification-of-Amendment-in-the-Medical-Devices-Rules-2017-27.02.2023.pdf)
- [Alternative Medicines and Health Products (Enlistment) Rules 2014 (DRAP)](https://dra.gov.pk/2014)
- [Alternative Medicines regulatory updates (DRAP)](https://www.dra.gov.pk/category/news_updates/regulatory_updates/alternative_medicines)
- [DRAP Product Categories](https://www.dra.gov.pk/?p=1090) · [DRAP Application Process](https://www.dra.gov.pk/?p=1092)
- [Pakistan Single Window: DRAP](https://psw.gov.pk/drap)
- [trade.gov: Pakistan online portal for medical device registration](https://www.trade.gov/market-intelligence/pakistan-lauches-online-portal-medical-device-registration-part-its-digital)
- [Pakistan medical device process (third-party slides)](https://www.slideshare.net/slideshow/pakistan-medical-device-regulatory-process/123080480)
