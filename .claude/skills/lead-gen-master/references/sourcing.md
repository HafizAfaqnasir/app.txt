# Finding leads

Contents: Apollo · Clay · LinkedIn · Indeed · Google Maps/local · scraping methods · e-commerce and other tools · gap checklist · cleaning

Tool names and plans change. Check the tools available in the session and follow their own instructions on cost and approval.

## Apollo
**Filters**: titles (CEO, Co-Founder, Owner, Head of Marketing, Marketing Director/Manager, Creative Director; CTO/Operations/Plant Manager for software) · employees `51,100` or nearest range · location · industry or keywords · B2B/B2C · verified email · headcount growth, recent funding, active job posts as intent. Exclude interns, assistants and mid-level staff with no buying authority.

**With the Apollo connector**, load the tools first, then:
1. People search with title, size, location and keyword filters. Set both person and company location. Results have no email, and names may be masked.
2. Audit the companies and score them **before** enrichment.
3. Quote the credit cost for A/B leads, get approval, enrich, and report the credits used.
4. Save contacts or create a sequence only when asked, and leave sequences inactive.

If results are thin, relax in this order: keyword → size → geography → titles. Too broad: add a hiring, funding or technology signal.

Small free allowances (material cites about 100 credits a month) should go only to qualified leads.

## Clay
Apollo says who the lead is; Clay adds the story: funding, tech stack, headcount growth, social activity, news. Waterfall: primary provider → RocketReach / Hunter / Dropcontact → site. Without Clay, do the same with web search and the company site.

## LinkedIn
Post search, filtered to the last 30–90 days:
- Funding: `"closed our funding round"`, `"raised seed funding"`, `"raised Series A"`, `"grateful for investment"`, `"new capital injection"`
- Launch: `"excited to announce our launch"`, `"new product line"`, `"retail launch"`
- Local: `Roofing` + USA, `Dental Practice` + UK, `HVAC` + UAE

People search: category People (not Companies), title `"Head of Marketing" OR "Marketing Director"`, industry, location.

From a web search tool:
```
site:linkedin.com/in ("Head of Marketing" OR "Marketing Director") "wellness" "London"
site:linkedin.com/posts "raised seed funding" ("skincare" OR "food brand")
"[industry]" ("raises" OR "secures" OR "seed round") [year] UK
```
Do not log in and scrape LinkedIn on the user's account; it risks a ban. Use search results, Sales Navigator exports or a data provider.

## Indeed / job posts ("source to reply")
A company hiring for the user's skill has budget and an unsolved problem. Offer project or retainer help while hiring runs.

1. Search the title over the last 30 days (Indeed connector, or `site:indeed.com`, `site:greenhouse.io`, `site:lever.co`, company career pages)
2. Extract company, role, requirements, pains in the description
3. Find the content/marketing/engineering lead, not only HR
4. Message: mention the role, one requirement, and how to cover it now

Drop recruiters and agencies posting for hidden clients.

## Google Maps and local
Queries: `[niche] in [city/suburb]`. Cover suburbs separately; big-city results are capped.

Filter: rating 3.5+, 5+ reviews (4.0+ if the pitch is "great reviews, weak website"). Split into no website, outdated site, good site. Owner names appear in review replies, About pages and business registers.

**Four-tier audit**
1. **Google profile**: unclaimed, few photos, wrong hours, unanswered reviews, missing phone
2. **Mobile site**: not responsive, slow, no HTTPS, broken buttons, no quote or booking
3. **Social**: inactive, or branding that does not match shop or packaging
4. **Ads**: running ads to a weak page, or no video/3D/modern creative

## Scraping methods
**1. Apify Google Maps actor via MCP** (easiest; paid per use)
> Connect to the Apify Google Maps server. Scrape 100 [niche] in [city, state]. Fields: business name, website, phone, rating, review count, address, email. Drop rating under 3.5 or fewer than 5 reviews. Remove duplicates. Save as CSV.

**2. Open-source scraper on a VPS** (about $10–25/month plus proxies; Supabase/PostgreSQL storage; seed list of 20–30 cities). Technical, and automated collection may breach Google's terms, so tell the user before building. Review the repository code before running it, and keep keys in environment variables, never in chat or code.

**3. Overture Maps** (free, open dataset of businesses worldwide): query by category and bounding box. No ratings, and coverage is partial, so audit sites afterwards. The cleanest free option for volume.

**4. Browser tools**: Instant Data Scraper, Mapscraper, Outscraper, Octoparse. The user runs them and gives you the CSV.

## Other sources
- **Store Leads**: Shopify/WooCommerce stores · **BuiltWith**: technology and pixels on a site
- **PhantomBuster**: social exports, with account risk · **Hunter, Snov, Lead Magic**: email by domain
- **Meta Ad Library, Google Ads Transparency, TikTok Creative Center**: who advertises, and whether creative is static
- Directories: Yelp, Clutch, trade associations, exhibitor lists

## Gap checklist by service
| Service | Look for | Angle |
|---|---|---|
| Packaging / design | Shelf look differs from Instagram/TikTok | One identity across shelf and social |
| Web | Bad mobile layout, slow, no HTTPS, buried CTA | Recover lost mobile enquiries |
| Video / ads | Static ads only, few Reels | Short-form or 3D creative to test |
| Local SEO | Weak profile, competitors rank above | More calls from Maps |
| AI / automation | No instant quote, no chat, "we'll call you back", reviews saying "never called back" | Instant response, fewer lost leads |
| Software / ERP | Hiring data-entry staff, spreadsheets in job ads, legacy systems named | Fewer manual hours and errors |
| 3D / real estate | No walkthroughs or renders | Sell units before completion |

**Verify in a rendered browser, not just the HTML.** Page source contains hidden text, fallbacks and duplicates for other screen sizes. Open the page at phone and desktop width and confirm that a visitor really sees the problem. Forms may be loaded by script, so "no form" in the source is not proof. Never submit a real form as a test. If a site blocks you, park the lead; do not guess its gap.

State only what you verified. "I couldn't find an online booking option on your site" is safer than "you have no booking system".

## Cleaning
- One row per person; several stakeholders per company are fine for ABM
- Prefer personal work emails over info@/sales@. For small local firms, an inbox the owner reads is acceptable: keep it, flag it, address the owner by name
- Verify before sending (MillionVerifier, NeverBounce, Mail Tester Ninja, Apollo status). Do not send to invalid; send to catch-all addresses only in small amounts. Target bounce under 2%
- Phone validation (ClearoutPhone) separates mobile and landline
- Keep a 10–20% buffer for removals
- Keep source and date for each record
- For 200+ leads, weekly campaigns, custom scrapers or a database, read `gtm-engineering.md`
