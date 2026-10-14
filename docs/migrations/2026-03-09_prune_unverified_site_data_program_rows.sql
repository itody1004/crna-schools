BEGIN;

DELETE FROM public.site_data_programs
WHERE verified_at IS NULL;

COMMIT;
