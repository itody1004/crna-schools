BEGIN;

ALTER TABLE public.school_programs
  DROP COLUMN IF EXISTS display_name;

DROP INDEX IF EXISTS public.idx_coa_current_norm_state;

ALTER TABLE public.coa_current
  DROP COLUMN IF EXISTS state_code,
  DROP COLUMN IF EXISTS city_raw;

COMMIT;
