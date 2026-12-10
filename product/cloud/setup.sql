-- HealthCar v0.3 candidate. Apply ONLY to a dedicated HealthCar project.
-- No service_role grants, no anonymous access, no privileged functions.
begin;
create table public.healthcar_vehicles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  alias text not null check (char_length(btrim(alias)) between 1 and 60),
  model text not null default '' check (char_length(model) <= 60),
  created_at timestamptz not null default now(),
  unique (id,user_id)
);
create table public.healthcar_reports (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  vehicle_id uuid not null,
  source_kind text not null check (source_kind in ('illustrative','user_uploaded')),
  summary jsonb not null check (
    jsonb_typeof(summary) = 'object' and octet_length(summary::text) <= 160000
    and summary ?& array['rows','channels','field_validated','trained_model_inference']
    and summary->'field_validated' = 'false'::jsonb
    and summary->'trained_model_inference' = 'false'::jsonb
    and not (summary ?| array['csv','raw','vin','location'])
  ),
  created_at timestamptz not null default now(),
  foreign key (vehicle_id,user_id) references public.healthcar_vehicles(id,user_id) on delete cascade
);
create index healthcar_vehicles_owner_idx on public.healthcar_vehicles(user_id);
create index healthcar_reports_owner_vehicle_idx on public.healthcar_reports(user_id,vehicle_id,created_at desc);
alter table public.healthcar_vehicles enable row level security;
alter table public.healthcar_reports enable row level security;
revoke all on public.healthcar_vehicles,public.healthcar_reports from public,anon,authenticated;
grant select,insert,delete on public.healthcar_vehicles,public.healthcar_reports to authenticated;
-- Allow only alias/model edits; owner, identifiers and timestamps cannot be reassigned.
grant update(alias,model) on public.healthcar_vehicles to authenticated;
create policy vehicle_read on public.healthcar_vehicles for select to authenticated
  using ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy vehicle_create on public.healthcar_vehicles for insert to authenticated
  with check ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy vehicle_edit on public.healthcar_vehicles for update to authenticated
  using ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false')
  with check ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy vehicle_delete on public.healthcar_vehicles for delete to authenticated
  using ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy report_read on public.healthcar_reports for select to authenticated
  using ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy report_create on public.healthcar_reports for insert to authenticated
  with check ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
create policy report_delete on public.healthcar_reports for delete to authenticated
  using ((select auth.uid()) = user_id and coalesce((select auth.jwt())->>'is_anonymous','false') = 'false');
commit;
