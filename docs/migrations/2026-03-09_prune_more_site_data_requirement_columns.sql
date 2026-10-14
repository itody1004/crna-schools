DROP VIEW IF EXISTS public.site_data_programs_requirements_view;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS icu_requirement_level,
  DROP COLUMN IF EXISTS shadowing_required,
  DROP COLUMN IF EXISTS recommendation_requirement_level;

CREATE OR REPLACE VIEW public.site_data_programs_requirements_view AS
SELECT
  sdp.program_id,
  sdp.gpa_min_numeric,
  sdp.science_gpa_min_numeric,
  sdp.gre_requirement_level,
  sdp.gre_min_total_numeric,
  sdp.gre_min_verbal_numeric,
  sdp.gre_min_quantitative_numeric,
  sdp.gre_min_writing_numeric,
  sdp.gre_valid_within_years_numeric,
  sdp.gre_condition_note,
  sdp.icu_years_min_numeric,
  sdp.shadowing_requirement_level,
  sdp.shadowing_hours_numeric,
  sdp.shadowing_note,
  sdp.recommendation_count_numeric,
  sdp.recommendation_note,
  sdp.interview_note,
  sdp.rn_license_note,
  sdp.essay_note,
  sdp.resume_cv_note
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;
