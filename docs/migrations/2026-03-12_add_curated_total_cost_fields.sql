ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS cost_structure TEXT NULL;

ALTER TABLE public.site_data_programs
  DROP CONSTRAINT IF EXISTS site_data_programs_cost_structure_check;

ALTER TABLE public.site_data_programs
  ADD CONSTRAINT site_data_programs_cost_structure_check
  CHECK (cost_structure IN ('total_program', 'rate_only'));

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS total_cost NUMERIC(12,2) NULL;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS total_cost_note TEXT NULL;
