-- Read-only inspection, NOT proof of runtime tenant isolation.
select schemaname,tablename,rowsecurity from pg_tables
where schemaname='public' and tablename in ('healthcar_vehicles','healthcar_reports');
select tablename,policyname,roles,cmd,qual,with_check from pg_policies
where schemaname='public' and tablename in ('healthcar_vehicles','healthcar_reports')
order by tablename,policyname;
select table_name,grantee,privilege_type from information_schema.role_table_grants
where table_schema='public' and table_name in ('healthcar_vehicles','healthcar_reports')
and grantee in ('anon','authenticated','PUBLIC') order by table_name,grantee,privilege_type;
select table_name,column_name,grantee,privilege_type from information_schema.column_privileges
where table_schema='public' and table_name='healthcar_vehicles'
and grantee='authenticated' and privilege_type='UPDATE';
