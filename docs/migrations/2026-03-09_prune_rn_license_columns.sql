ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS rn_license_required,
  DROP COLUMN IF EXISTS rn_license_requirement_level,
  DROP COLUMN IF EXISTS rn_license_stage_text;

CREATE OR REPLACE VIEW public.site_data_programs_requirements_view AS
SELECT
  sp.id AS program_id,
  sdp.gpa_min_text,
  sdp.gpa_min_numeric,
  sdp.science_gpa_min_text,
  sdp.science_gpa_min_numeric,
  sdp.gre_required,
  sdp.gre_requirement_level,
  sdp.gre_stage_text,
  sdp.gre_requirement_text,
  sdp.gre_note,
  sdp.icu_requirement_level,
  sdp.icu_stage_text,
  sdp.icu_years_min_numeric,
  sdp.icu_note,
  sdp.shadowing_required,
  sdp.shadowing_requirement_level,
  sdp.shadowing_stage_text,
  sdp.shadowing_hours_numeric,
  sdp.shadowing_note,
  sdp.recommendation_requirement_level,
  sdp.recommendation_stage_text,
  sdp.recommendation_count_numeric,
  sdp.recommendation_note,
  sdp.interview_required,
  sdp.interview_requirement_level,
  sdp.interview_stage_text,
  sdp.interview_note,
  sdp.rn_license_note,
  sdp.essay_required,
  sdp.essay_requirement_level,
  sdp.essay_stage_text,
  sdp.essay_note,
  sdp.resume_cv_required,
  sdp.resume_cv_requirement_level,
  sdp.resume_cv_stage_text,
  sdp.resume_cv_note
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;
