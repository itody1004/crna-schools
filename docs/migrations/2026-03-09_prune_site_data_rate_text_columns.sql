ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS attrition_rate_text,
  DROP COLUMN IF EXISTS employment_rate_text,
  DROP COLUMN IF EXISTS nce_first_time_pass_rate_text,
  DROP COLUMN IF EXISTS nce_overall_pass_rate_text;
