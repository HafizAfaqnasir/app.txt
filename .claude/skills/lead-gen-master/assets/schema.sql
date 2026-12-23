-- Three-table lead database and campaign attribution. Postgres / Supabase.
create table if not exists companies (
  id            bigint generated always as identity primary key,
  domain        text not null unique,
  name          text not null,
  industry      text,
  employees     integer,
  city          text,
  country       text,
  tech_stack    text,
  account_tier  smallint check (account_tier in (1, 2)),   -- 1 = ABM, 2 = volume
  gap           text,
  gap_evidence  text,
  source_url    text,
  enriched_at   timestamptz                                -- skip if under 30 days old
);

create table if not exists contacts (
  id             bigint generated always as identity primary key,
  company_id     bigint not null references companies(id),
  first_name     text,
  last_name      text,
  title          text,
  buying_role    text,                                     -- decision maker, user, blocker, budget
  email          text unique,
  email_status   text,
  phone          text,
  linkedin_url   text,
  source         text,
  verified_at    timestamptz,
  opted_out_at   timestamptz                               -- never contact again once set
);

create table if not exists activities (
  id             bigint generated always as identity primary key,
  contact_id     bigint not null references contacts(id),
  campaign       text not null,
  channel        text not null check (channel in ('email', 'linkedin', 'call', 'video', 'inbound')),
  step           smallint,
  copy_version   text,
  sending_inbox  text,
  outcome        text not null default 'sent' check (outcome in
                 ('sent', 'bounced', 'reply', 'positive_reply', 'meeting', 'won', 'lost', 'opt_out')),
  revenue        numeric(12, 2),
  happened_at    timestamptz not null default now()
);
create index if not exists activities_contact on activities (contact_id, happened_at);

-- Last-touch report: credits a result to the most recent outbound touch before it.
create or replace view campaign_results with (security_invoker = true) as
select t.campaign, t.copy_version,
       count(*) filter (where r.outcome = 'positive_reply') as positive_replies,
       count(*) filter (where r.outcome = 'meeting')        as meetings,
       count(*) filter (where r.outcome = 'won')            as won,
       coalesce(sum(r.revenue) filter (where r.outcome = 'won'), 0) as revenue
from activities r
join lateral (
  select campaign, copy_version from activities s
  where s.contact_id = r.contact_id and s.outcome = 'sent' and s.happened_at <= r.happened_at
  order by s.happened_at desc, s.id desc limit 1
) t on true
where r.outcome in ('positive_reply', 'meeting', 'won')
group by t.campaign, t.copy_version;

alter table companies  enable row level security;
alter table contacts   enable row level security;
alter table activities enable row level security;
