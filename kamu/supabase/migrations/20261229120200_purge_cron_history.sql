-- pg_cron logs every run of the every-minute embed-search-chunks job in
-- cron.job_run_details and never deletes them: on the live project that
-- table had reached 363 MB of the free plan's 500 MB by 2026-12-29. Keep a
-- week of history, trimmed daily at 03:00 UTC.
select cron.schedule(
  'purge-cron-history',
  '0 3 * * *',
  $$ delete from cron.job_run_details where end_time < now() - interval '7 days' $$
);
