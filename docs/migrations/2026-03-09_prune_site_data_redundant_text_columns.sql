ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS icu_years_min_text,
  DROP COLUMN IF EXISTS shadowing_hours_text,
  DROP COLUMN IF EXISTS recommendation_count_text,
  DROP COLUMN IF EXISTS credits_text,
  DROP COLUMN IF EXISTS duration_months_text;
