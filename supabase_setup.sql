-- Dad jokes: Supabase setup. Paste the whole file into Supabase -> SQL Editor -> Run.
-- Safe to re-run.
--
-- Security model: the web page (anon / publishable key) gets NO access to tables.
-- It can only call two functions, which check their input:
--   public.set_my_name(person_id, name)               -- set a name once, only for a person YOU created
--   jokes.rate(person_id, joke_id, joke_text, vote)   -- record or change a vote
-- Nobody on the public page can read, edit, or delete data. You see it in the dashboard.

-- ---------- Shared across all apps ----------
create table if not exists public.people (
  id            text primary key check (id ~ '^[a-z0-9]{4,32}$'),  -- goes in the QR: ?who=<id>
  label         text,                -- YOUR private note, e.g. 'Dad'
  display_name  text check (char_length(display_name) between 1 and 40),  -- what they typed
  created_at    timestamptz not null default now()
);
alter table public.people enable row level security;   -- no policies = no public access
revoke all on public.people from anon, authenticated;

create or replace function public.set_my_name(p_person text, p_name text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  update public.people
     set display_name = left(btrim(p_name), 40)
   where id = p_person and display_name is null and btrim(p_name) <> '';
end $$;
revoke all on function public.set_my_name(text, text) from public;
grant execute on function public.set_my_name(text, text) to anon;

-- ---------- Jokes app ----------
create schema if not exists jokes;
grant usage on schema jokes to anon;

create table if not exists jokes.ratings (
  person_id   text not null references public.people(id) on delete cascade,
  joke_id     int  not null check (joke_id >= 0),
  joke_text   text not null check (char_length(joke_text) <= 500),
  vote        text not null check (vote in ('up', 'down', 'heart')),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  primary key (person_id, joke_id)       -- one vote per person per joke (re-voting changes it)
);
-- If you ran an earlier version of this file, allow 'heart' votes too:
alter table jokes.ratings drop constraint if exists ratings_vote_check;
alter table jokes.ratings add constraint ratings_vote_check check (vote in ('up', 'down', 'heart'));
alter table jokes.ratings enable row level security;
revoke all on jokes.ratings from anon, authenticated;

create or replace function jokes.rate(p_person text, p_joke int, p_text text, p_vote text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.people where id = p_person) then
    return;  -- unknown person (not one of your QR codes): ignore quietly
  end if;
  insert into jokes.ratings (person_id, joke_id, joke_text, vote)
  values (p_person, p_joke, left(p_text, 500), p_vote)
  on conflict (person_id, joke_id)
  do update set vote = excluded.vote, updated_at = now();
end $$;
revoke all on function jokes.rate(text, int, text, text) from public;
grant execute on function jokes.rate(text, int, text, text) to anon;

-- Handy view for you (dashboard only; the page can't read it).
create or replace view jokes.ratings_readable with (security_invoker = true) as
select coalesce(p.display_name, p.label, r.person_id) as person,
       r.vote, r.joke_text, r.updated_at
  from jokes.ratings r join public.people p on p.id = r.person_id
 order by r.updated_at desc;
revoke all on jokes.ratings_readable from anon, authenticated;

-- ---------- Add your people (edit, then run). One row = one QR code. ----------
-- Use random-looking lowercase ids so nobody can guess them.
-- insert into public.people (id, label) values
--   ('dad7k2p9', 'Dad'),
--   ('stacey4m8x', 'Stacey')
-- on conflict do nothing;
