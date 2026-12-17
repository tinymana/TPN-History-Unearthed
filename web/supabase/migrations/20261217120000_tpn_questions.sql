-- Questions from the Puppet Network's websites, waiting for a host. One table for every show. Nobody can read or write it directly: the tpn-ask function does both.
create table if not exists public.tpn_questions (
  id bigint generated always as identity primary key,
  show text not null check (show in ('zara', 'linda', 'desire', 'barry')),
  who text not null,                       -- a one-way fingerprint for the cooldown, never an address
  name text not null check (char_length(name) <= 40),
  body text not null check (char_length(body) between 3 and 220),
  created_at timestamptz not null default now(),
  taken_at timestamptz
);
create index if not exists tpn_questions_waiting on public.tpn_questions (show, created_at) where taken_at is null;
create index if not exists tpn_questions_who on public.tpn_questions (who, created_at);
alter table public.tpn_questions enable row level security;
revoke all on public.tpn_questions from anon, authenticated;
