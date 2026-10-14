ALTER TABLE public.site_data_programs
  DROP CONSTRAINT IF EXISTS site_data_programs_gre_requirement_level_check;

ALTER TABLE public.site_data_programs
  ADD CONSTRAINT site_data_programs_gre_requirement_level_check
  CHECK (
    gre_requirement_level IS NULL
    OR gre_requirement_level IN ('required', 'preferred', 'conditional', 'not_required', 'unknown')
  );

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS icu_requirement_note TEXT NULL;

UPDATE public.site_data_programs
SET gre_requirement_level = 'not_required'
WHERE gre_requirement_level = 'unknown'
  AND gre_requirement_note ILIKE '%not required%';

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS avg_cases_min_numeric,
  DROP COLUMN IF EXISTS avg_cases_max_numeric,
  DROP COLUMN IF EXISTS avg_cases_qualifier;
