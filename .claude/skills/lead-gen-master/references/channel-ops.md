# Running the channels

Contents: legal limits · email setup · sending with tools · LinkedIn · calling · inbound · retargeting and ABM · webinars · team · tools · metrics

## Legal limits (check current rules; this is not legal advice)
| Country | Email | Calls / SMS |
|---|---|---|
| US | CAN-SPAM: truthful header and subject, postal address, working opt-out honoured within 10 business days | TCPA and state laws: marketing texts and automated or AI-voice calls generally need prior consent; check Do Not Call |
| UK | Companies can be emailed with identification and opt-out; sole traders and some partnerships count as individuals and need consent. UK GDPR applies to named people | Screen against TPS/CTPS |
| Canada | CASL: express or implied consent, identification, unsubscribe. A published business address may count as implied consent if relevant to their role | National Do Not Call List |
| UAE | Data protection law, and telemarketing is tightly regulated with licensing and restricted hours | Get local advice before calling campaigns; prefer LinkedIn, email and referrals |

Always identify the real sender, include an easy opt-out ("Reply 'no' and I won't write again" plus an unsubscribe method where required), and keep a suppression list. Do not bulk-SMS scraped numbers.

## Cold email setup
Never cold email at volume from the main domain or a personal Gmail.

1. Buy secondary domains like the brand (getbrand.com, trybrand.co), redirecting to the main site
2. Create Google Workspace or Microsoft 365 inboxes
3. Set SPF, DKIM, DMARC on every domain and test
4. Warm up 3 weeks (14 days is the bare minimum) and keep warmup running afterwards
5. Ramp up: 5–10 a day per inbox, then more. Ceiling 30 per inbox per day, including follow-ups
6. Send in business hours, prospect's time zone, spaced 2–3 minutes. First touch Monday morning; at volume, Monday–Friday 7–9 AM

| Stage | Setup | New emails/day |
|---|---|---|
| Start | 1 domain, 1–2 inboxes | 10–25 |
| Growth | 2–3 domains, 5–10 inboxes | 100–250 |
| Scale | 5 domains × 5 inboxes | 750 at the ceiling |

Launch gate: authentication passes, warmup done, list verified, opt-out works, test email lands in the inbox. Pause if bounce reaches 2% or spam complaints reach 0.1%.

## Sending with connected tools
Apollo sequences, Instantly, Smartlead, or a Gmail connector (including Composio) in batches of 20–25 a day. MailerLite, Mailchimp and GetResponse are for opted-in lists; their terms prohibit cold lists.

Flow: load approved leads → create inactive → show sample, sender, schedule → user approves → activate → log status in the sheet → check replies daily.

## LinkedIn
- Spend up to 90 days warming a new profile: banner, headline, 3–5 posts a week, comments on prospects' posts
- Material suggests 20–25 requests a day per profile. LinkedIn also applies a weekly limit (commonly reported near 100), so plan **15–20 on weekdays** and withdraw old pending requests
- Founder profile for authority and high-value pitches; each salesperson uses their own real profile
- Automation tools (LinkedHelper, HeyReach, GetSales, PhantomBuster) breach LinkedIn's terms and can cost the account. Say so before recommending one
- Do not use rented, "avatar" or false-location profiles. They deceive prospects and get banned. For local presence, hire a local representative or say plainly which market you serve

## Cold calling
| Metric | Benchmark |
|---|---|
| Dials per full-time caller | 250–300/day |
| Connected | 3–5% (about 10–15) |
| Interested | 10% of connected |
| Booked | 20% of interested |

Do the maths for the user: 300 dials ≈ 15 conversations ≈ 1–2 interested ≈ 0.3 bookings, or one booking every 3–4 days at these rates. Warm calls to people who replied convert far better. Business numbers from Google profiles connect better than private mobiles.

**Parallel dialers** call several numbers at once. They can leave silent calls and trigger US abandoned-call and autodialer rules. Use a one-line dialer unless a lawyer has cleared it.

**Speed to lead**: respond in under 5 minutes to any positive reply. Set an alert to phone.

## Inbound
Slow start, compounding from about month 3.
1. Bio: "I help [X] get [Y]"
2. Highlights with real proof
3. Lead magnet and comment keyword
4. ManyChat or n8n delivers it and starts nurture
5. DM setter qualifies, sends a private video, books

Weekly content: 2 problem posts, 1 proof or process, 1 opinion, 1 offer of a resource. Vary by role.

## Retargeting and ABM
- Pixels on the site to show case studies to visitors, with cookie consent where required
- Custom Audiences from lists: Meta requires the right to use the data. Use opted-in contacts and customers, not scraped emails
- LinkedIn company targeting is a cleaner match for ABM
- **Dream 100**: top 100 accounts, 2–3 stakeholders each, email + LinkedIn + personal video + small gift, over 60–90 days

## Webinars
Title: "How [ICP] can [outcome]", without unsupported numbers. 30 minutes: problem 5 → framework 12 → example 6 → next step 2 → questions 5. Landing page: promise, 3 takeaways, speaker, form (company size, goal). Follow up attendees and no-shows separately within 24 hours.

## Team
- 2 salespeople/SDRs to 1 marketer who supplies pages, case studies, whitepapers and creative
- Growing LinkedIn/email teams add a data specialist for ICP lists and signals
- Hire a caller only after the user has booked meetings with the script personally

## Tools
| Job | Options |
|---|---|
| Data | Apollo, Sales Navigator, Clay, Apify, Outscraper, Overture |
| Email finding | Hunter, RocketReach, Dropcontact, Snov, Lead Magic |
| Verification | MillionVerifier, NeverBounce, Mail Tester Ninja, ClearoutPhone (phone) |
| Sending | Instantly, Smartlead, QuickMail, Apollo |
| CRM / local | GoHighLevel |
| Automation | n8n, Make, Trigger.dev, ManyChat, Composio |
| Database / system build | Supabase, Turso: see `gtm-engineering.md` |
| Video / reporting | Loom / Looker Studio, Google Sheets |

Beginner stack: Apollo + Google Sheets + one Workspace inbox + Loom. Add tools only when a limit is reached.

## Metrics
Track sent, bounce, reply, positive reply, booked, held, won. Open rate is unreliable.

Work backwards: clients wanted ÷ close rate ÷ show rate = calls to book; ÷ (positive reply rate × booking rate) = people to contact. Use the user's own rates; if they have none, label yours as assumptions.

Diagnosis: high bounce → list; no replies → deliverability, then first line; replies but negative → fit or offer; positive but no calls → speed or CTA; calls but no sales → discovery or offer.
