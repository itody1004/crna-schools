DROP VIEW IF EXISTS public.site_data_programs_requirements_view;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS gre_min_total_numeric NUMERIC(6,2) NULL,
  ADD COLUMN IF NOT EXISTS gre_min_verbal_numeric NUMERIC(6,2) NULL,
  ADD COLUMN IF NOT EXISTS gre_min_quantitative_numeric NUMERIC(6,2) NULL,
  ADD COLUMN IF NOT EXISTS gre_min_writing_numeric NUMERIC(4,2) NULL,
  ADD COLUMN IF NOT EXISTS gre_valid_within_years_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS gre_condition_note TEXT NULL;

UPDATE public.site_data_programs AS sdp
SET
  gre_valid_within_years_numeric = 4
FROM public.school_programs sp
WHERE sp.id = sdp.program_id
  AND sp.school_name = 'Baylor College of Medicine Doctor of Nursing Practice Program-Nurse Anesthesia';

UPDATE public.site_data_programs AS sdp
SET
  gre_min_total_numeric = 300,
  gre_min_verbal_numeric = 150,
  gre_min_quantitative_numeric = 150,
  gre_min_writing_numeric = 4.0
FROM public.school_programs sp
WHERE sp.id = sdp.program_id
  AND sp.school_name = 'Old Dominion University Ellmer School of Nursing Nurse Anesthesia Program';

UPDATE public.site_data_programs AS sdp
SET
  gre_condition_note = 'GRE is required only for applicants with an overall GPA below 3.6 or a prelicensure degree from a pass/fail institution.'
FROM public.school_programs sp
WHERE sp.id = sdp.program_id
  AND sp.school_name = 'Augusta University Nursing Anesthesia Program';

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS gpa_min_text,
  DROP COLUMN IF EXISTS science_gpa_min_text,
  DROP COLUMN IF EXISTS gre_required,
  DROP COLUMN IF EXISTS gre_stage_text,
  DROP COLUMN IF EXISTS gre_requirement_text,
  DROP COLUMN IF EXISTS gre_note,
  DROP COLUMN IF EXISTS icu_stage_text,
  DROP COLUMN IF EXISTS icu_note,
  DROP COLUMN IF EXISTS shadowing_stage_text,
  DROP COLUMN IF EXISTS recommendation_stage_text,
  DROP COLUMN IF EXISTS interview_required,
  DROP COLUMN IF EXISTS interview_requirement_level,
  DROP COLUMN IF EXISTS interview_stage_text,
  DROP COLUMN IF EXISTS essay_required,
  DROP COLUMN IF EXISTS essay_requirement_level,
  DROP COLUMN IF EXISTS essay_stage_text,
  DROP COLUMN IF EXISTS resume_cv_required,
  DROP COLUMN IF EXISTS resume_cv_requirement_level,
  DROP COLUMN IF EXISTS resume_cv_stage_text;

CREATE OR REPLACE VIEW public.site_data_programs_requirements_view AS
SELECT
  sp.id AS program_id,
  sdp.gpa_min_numeric,
  sdp.science_gpa_min_numeric,
  sdp.gre_requirement_level,
  sdp.gre_min_total_numeric,
  sdp.gre_min_verbal_numeric,
  sdp.gre_min_quantitative_numeric,
  sdp.gre_min_writing_numeric,
  sdp.gre_valid_within_years_numeric,
  sdp.gre_condition_note,
  sdp.icu_requirement_level,
  sdp.icu_years_min_numeric,
  sdp.shadowing_required,
  sdp.shadowing_requirement_level,
  sdp.shadowing_hours_numeric,
  sdp.shadowing_note,
  sdp.recommendation_requirement_level,
  sdp.recommendation_count_numeric,
  sdp.recommendation_note,
  sdp.interview_note,
  sdp.rn_license_note,
  sdp.essay_note,
  sdp.resume_cv_note
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;
