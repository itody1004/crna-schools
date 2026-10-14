ALTER TABLE public.site_data_programs
ADD COLUMN IF NOT EXISTS closure_effective_date DATE NULL;

UPDATE public.site_data_programs
SET closure_effective_date = DATE '2026-08-31'
WHERE program_id = 'd00a730e-20d8-42b1-ab54-48de7783ef22';
