-- Newsletter sign-ups from the Loupe site.
create table public.subscribers (
  id bigint generated always as identity primary key,
  email text not null unique
    check (email = lower(email) and length(email) <= 254 and email ~ '^[^\s@]+@[^\s@]+\.[^\s@]{2,}$'),
  created_at timestamptz not null default now()
);

alter table public.subscribers enable row level security;

-- Visitors may add an address, but cannot read, change or delete any.
create policy "Anyone can subscribe"
  on public.subscribers for insert
  to anon, authenticated
  with check (true);

revoke all on public.subscribers from anon, authenticated;
grant insert (email) on public.subscribers to anon, authenticated;
