# GTM engineering: building the system behind the leads

Contents: when to use · design questions · architecture · spec-driven build · stack · enrichment layers · yes/no qualification · signals · account tiers · public-source research · verification waterfall · agents · attribution · niche plays · roadmap

Tool names, prices and limits come from the user's training material unless noted. New tools change quickly: read the current docs before installing, buying or quoting one.

## When this file applies
| Situation | Do this |
|---|---|
| One batch, under about 200 leads | Normal run in `SKILL.md`. Do not build infrastructure |
| Same campaign every week, or 200–2,000 leads | Add a database, 30-day cache, verification waterfall |
| 2,000+ accounts, or several clients | Full stack below, with specs, agents and attribution |

**Golden rule**: automating a broken process only speeds up failure. Get replies by hand on 20–50 leads first, then automate the version that worked.

## Five design questions
Answer all five before writing code:
1. **Who**: ICP and exclusions
2. **Where from**: data source for each field
3. **Where to**: CRM or database, and which system is the source of truth
4. **Replies**: who handles them, how fast, where they are routed
5. **Attribution**: how a won deal is traced to its campaign and copy version

Then work backwards from the outcome (reverse system design): revenue → calls → positive replies → contacts → accounts → source.

**Six-step master framework**: buyer psychology → reverse system design → tool orchestration → multichannel outbound → inbound routing → CRM attribution.

## Architecture
| Layer | Job | Options |
|---|---|---|
| 1. Foundation / system of record | Companies, contacts, history | Supabase, Turso, HubSpot, Attio, Twenty (open source) |
| 2. Data and intelligence | Find, enrich, qualify | Apollo, Clay, Deepline, web research, Claude |
| 3. Orchestration | Schedules, retries, hand-offs | Trigger.dev, n8n, Make |
| 4. Activation | Email, LinkedIn, calls, inbound | Instantly, Smartlead, Email Bison, dialer |
| 5. Measurement | Replies, meetings, revenue by campaign | Three-table model below |

Draw it as a one-page map (Miro, Figma) before building. For an agency, a 3-minute video of the working system is also a sales asset.

## Spec-driven build
Do not steer a build with a string of chat prompts. Write a spec, then let one agent build and another review it.

A spec states: goal and user · inputs with exact API field names · steps · output fields · write-back rules · **protected fields that must never be overwritten** (owner, status, opt-out, hand-typed notes) · rate limits and cost ceiling · failure behaviour · acceptance tests.

Flow: spec → tickets (Linear, Jira, GitHub issues) → builder → reviewer checks against the acceptance tests → test on 10 rows → human approves → full run. Never test on the live list.

Project setup: `CLAUDE.md` with business context (offer, ICP, proof, tone, exclusions), reusable skill files per task, API keys in environment variables, connectors for data. Voice dictation (Wispr Flow) speeds up briefs. Raw call notes (Obsidian or any notes app) are excellent input: pull the pains and exact words customers use.

## Stack by stage
| Stage | Lower-cost / code | Easier / paid |
|---|---|---|
| Find accounts (TAM) | Overture Maps, Deepline, SERP APIs | Apollo, ZoomInfo, Apify, Consulty |
| Read websites | Crawl4AI, Scrapegraph-ai, Browser Use | Firecrawl, Clay agent |
| Research | Claude with web search, Exa, Parallel | Perplexity, Clay agent |
| Detect change | changedetection.io, Wappalyzer | VisualPing, BuiltWith, PredictLeads |
| Qualify yes/no | Jev (TypeSafe AI), small LLM | Clay agent |
| Lookalikes | Database query on best clients | Ocean.io, Company Enrich |
| Find email | AI Ark, LeadMagic, Prospeo | Apollo, Clay waterfall |
| Verify | MillionVerifier, NeverBounce | Built into sender |
| Store | Supabase, Turso | HubSpot, Attio |
| Schedule / host | Trigger.dev, n8n, Railway (about $5/month) | Make, Clay |
| Send | Instantly, Smartlead, Email Bison APIs | Apollo sequences |

Checks before using any of these:
- Pick **one** tool per stage. Add the next only when a limit is actually reached.
- Open-source repositories: read the code, licence and recent activity before running. Keep keys out of code and chat.
- Scraping: respect robots.txt and site terms, go slowly, stop when a site blocks you. Do not bypass bot protection.
- Starred or trending tools are not automatically safe or maintained.

**Cost claim**: the material puts 1 million companies at about $720 (of which $100 is classification) against $2,000–2,500 a month for a Clay-based stack. It excludes setup time, hosting, email finding and verification, and it is not verified here. Quote the user a cost from current pricing for their own volume.

## Four enrichment layers
Fill in order and stop as soon as a record fails; later layers cost more.

| Layer | Fields | Feeds score |
|---|---|---|
| A. Firmographic | Industry, size, revenue, location, B2B/B2C, product-led or sales-led | Fit |
| B. Technographic | CMS, CRM, analytics, booking, ad pixels, payment | Pain, Budget |
| C. Persona | Decision maker, users, blocker, budget owner | Fit, Reach |
| D. Signals and research | Trigger, gap, quote or project to mention | Pain, Intent |

Order of work: companies first, then people at companies that passed. Pulling people first pays for contacts you will discard. If the start point is social (post engagers, commenters), the order flips: person → company → fit check.

**Cache**: before enriching, look up the domain in the database. Skip records enriched in the last 30 days; refresh only signals. Without a database, pass the previous sheet to `--exclude`.

## Yes/no qualification at volume
Turn the ICP into 3–6 questions a page can answer:
```
Does this company serve homeowners directly?        yes / no / unclear
Does the site offer an online quote or booking?     yes / no / unclear
Does it operate in more than one city?              yes / no / unclear
```
- One fact per question. No "is this a good lead?"
- Always allow "unclear" and send those to a person or a stronger model
- Accept automatically at 95%+ confidence. **Confidence is not accuracy**: hand-check 50 random answers first, and rewrite any question under 90% correct
- Keep the page text or URL as evidence

Claude can do this directly for a few hundred companies. A bulk classifier such as Jev, which returns typed answers with a probability instead of prose, pays off at thousands.

## Signals
| Signal | Where | Message angle |
|---|---|---|
| New VP or head of department | LinkedIn, news | First 90 days: new leaders change vendors |
| Hiring | Job posts | Cover the work now |
| Funding or acquisition | News, registries | What has to scale next |
| Tool added or removed | Wappalyzer, BuiltWith | Migration, integration |
| Pricing, careers or service page changed | changedetection.io | New direction |
| New location or rebrand | Site, chamber of commerce | Pages, listings, redirects |
| Bad reviews on one theme | Google, G2 | Fix that theme |

Monitor only pages that lead to an action. Each alert needs a date, a source link and an owner.

## Account tiers (separate from the A/B/C lead score)
| | Tier 1: ABM | Tier 2: volume |
|---|---|---|
| Who | Highest deal value, 20–100 accounts | Rest of the ICP |
| Research | By hand, 2–3 stakeholders each | Automated, one contact |
| Channels | Email, LinkedIn, call, video, gift | Email, then call on reply |
| Goal | Conversation | Learn which message works |

**Always-on 90-day cadence**: most accounts are not ready today, so reach the whole market again about every 90 days with a **new** reason. Each round is at most 4 touches. Anyone who opted out never returns.

**Lookalikes**: take the 3–5 best clients, list what they share (size, model, tools, trigger), find 50 more, and lead with that client's real result.

## Public-source research (OSINT), used properly
Purpose: confirm that a business, role and published contact are real.

Good sources: company site, team page, press, business registers, permits, trade associations, podcasts, conference pages, public work profiles.
```
site:company.com ("team" OR "leadership" OR "about")
"company name" ("owner" OR "founder" OR "president") [city]
"company name" (podcast OR interview OR award)
site:company.com filetype:pdf
site:github.com "company.com"          # published work contact, developer tools only
```
HaveIBeenPwned: for the **user's own** domains and inboxes, as account security.

Do not use for prospecting, even though the material lists them:
- **Breach and leak data (IntelX dumps)**: stolen personal data. Using it can be unlawful and ends trust at once
- **Searches for exposed spreadsheets or résumés** to collect emails and phones
- **Username hunting across personal accounts (Sherlock)** and **photo location data (ExifTool)**: this is surveillance of a person, not research on a company
- Personal Gmail addresses the person did not publish for business

Test: would you be comfortable telling the prospect exactly how you found it?

## Verification waterfall
1. Cached record under 30 days old? Use it
2. Primary provider → second → third; stop at the first hit
3. Syntax and MX check, then a verifier
4. Valid: send. Invalid: drop. Catch-all: small batches from a healthy inbox, watch bounces. Unknown: leave out
5. Save result, provider and date

Stop at the first valid hit, so the same person is not paid for twice. Quote the maximum credits before the run.

## Agents
Seven roles: research · enrichment · signal detection · qualification · personalization · CRM hygiene · monitoring. Start with one agent and a clear spec. Split only when batches are large and independent; run parallel agents on **different** records, return short structured results, and let one process write to the database.

A person reviews before anything is sent: read 10% of messages (at least 10), plus every Tier 1 message.

## Attribution: three tables
`companies` → `contacts` → `activities`. `assets/schema.sql` creates them (Postgres/Supabase), including opt-out fields and a report view. Log every touch with campaign, copy version, inbox and reply status. When a meeting is booked or won, the view shows which campaign and copy version reached that contact.

It shows influence, not proof of cause: with several touches, report first and last touch rather than one winner. On Supabase, enable row-level security before adding data.

## Niche plays
- **Generic inboxes**: one case study saw about 1 reply per 100 on info@ against 1 per 266 for named owners. That is a single campaign. For small local firms, split-test it; elsewhere prefer named contacts
- **Succession / search funds**: look for long-established, owner-run firms with no visible successor (founded 25+ years ago, same owner, no second generation on the team page). Do **not** estimate a person's age from graduation year or mention retirement in outreach
- **Cold start (no past data)**: 3 segments × 1 message × 50 leads each → keep the segment with the best positive replies → then test messages
- **By industry**: fintech = compliance and risk; SaaS = pipeline and churn; IT services = utilisation; manufacturing = downtime and reports; international sales = local language, hours and rules

## Learning and hiring roadmap
Spreadsheets and data cleaning → ICP and copy → one enrichment tool → APIs and JSON → database → automation tool → scripting with Claude Code → agents → attribution → full system design. Someone who links the tooling to a client's revenue (the "forward deployed" role) is worth more than a tool operator: selling skill still matters.
