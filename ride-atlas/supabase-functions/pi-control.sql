-- Device credentials and commands are accessible only to the Edge Function service role.
create table public.atlas_devices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null unique references auth.users(id) on delete cascade,
  token_hash text not null unique,
  last_seen timestamptz,
  created_at timestamptz not null default now()
);
create table public.atlas_recordings (
  id uuid primary key default gen_random_uuid(),
  device_id uuid not null references public.atlas_devices(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  status text not null check(status in ('starting','preparing','running','stopping','finalizing','completed','failed')),
  error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index atlas_one_active_per_device on public.atlas_recordings(device_id)
  where status in ('starting','preparing','running','stopping','finalizing');
create index atlas_recordings_owner_created on public.atlas_recordings(user_id, created_at desc);
alter table public.atlas_devices enable row level security;
alter table public.atlas_recordings enable row level security;
revoke all on public.atlas_devices, public.atlas_recordings from public, anon, authenticated;
grant select, insert, update, delete on public.atlas_devices, public.atlas_recordings to service_role;
