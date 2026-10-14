ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS verified_by,
  DROP COLUMN IF EXISTS verified_at;

ALTER TABLE public.site_detail_english_scores
  DROP COLUMN IF EXISTS verified_at;

ALTER TABLE public.site_detail_certifications
  DROP COLUMN IF EXISTS verified_at;

ALTER TABLE public.site_detail_prerequisites
  DROP COLUMN IF EXISTS verified_at;

ALTER TABLE public.site_detail_cost_items
  DROP COLUMN IF EXISTS verified_at;

CREATE OR REPLACE VIEW public.site_data_programs_schedule_view AS
SELECT
  sp.id AS program_id,
  sdp.application_open_text,
  sdp.application_open_date,
  sdp.application_open_month,
  sdp.application_open_day,
  sdp.application_open_is_annual,
  sdp.priority_deadline_text,
  sdp.priority_deadline_date,
  sdp.priority_deadline_month,
  sdp.priority_deadline_day,
  sdp.priority_deadline_is_annual,
  sdp.final_deadline_text,
  sdp.final_deadline_date,
  sdp.final_deadline_month,
  sdp.final_deadline_day,
  sdp.final_deadline_is_annual,
  sdp.supporting_documents_deadline_text,
  sdp.supporting_documents_deadline_date,
  sdp.supporting_documents_deadline_month,
  sdp.supporting_documents_deadline_day,
  sdp.supporting_documents_deadline_is_annual,
  sdp.interview_period_text,
  sdp.cohort_start_text,
  sdp.cohort_start_date,
  sdp.cohort_start_month_text,
  sdp.cohort_start_month_numeric,
  sdp.cohort_start_term_text
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;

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
  sdp.rn_license_required,
  sdp.rn_license_requirement_level,
  sdp.rn_license_stage_text,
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

CREATE OR REPLACE VIEW public.site_data_programs_outcomes_view AS
SELECT
  sp.id AS program_id,
  sdp.credits_numeric,
  sdp.duration_months_numeric,
  sdp.class_size_min_numeric,
  sdp.class_size_max_numeric,
  sdp.avg_cases_min_numeric,
  sdp.avg_cases_max_numeric,
  sdp.avg_cases_qualifier,
  sdp.avg_clinical_hours_min_numeric,
  sdp.avg_clinical_hours_max_numeric,
  sdp.avg_clinical_hours_qualifier,
  sdp.attrition_rate_numeric,
  sdp.employment_rate_numeric,
  sdp.nce_first_time_pass_rate_numeric,
  sdp.nce_overall_pass_rate_numeric,
  sdp.travel_required,
  sdp.travel_note,
  sdp.housing_support,
  sdp.housing_note,
  sdp.rural_rotation,
  sdp.rural_rotation_note
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;

CREATE OR REPLACE VIEW public.site_data_programs_review_view AS
SELECT
  sp.id AS program_id,
  sdp.source_note,
  COALESCE(page_counts.page_rows, 0) AS page_rows,
  COALESCE(page_counts.fetched_page_rows, 0) AS fetched_page_rows,
  COALESCE(page_counts.active_page_rows, 0) AS active_page_rows,
  page_counts.latest_page_fetched_at,
  COALESCE(detail_counts.certification_rows, 0) AS certification_rows,
  COALESCE(detail_counts.english_score_rows, 0) AS english_score_rows,
  COALESCE(detail_counts.prerequisite_rows, 0) AS prerequisite_rows,
  COALESCE(detail_counts.cost_rows, 0) AS cost_rows
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id
LEFT JOIN (
  SELECT
    program_id,
    COUNT(*) AS page_rows,
    COUNT(*) FILTER (WHERE fetch_status = 'fetched') AS fetched_page_rows,
    COUNT(*) FILTER (WHERE is_active) AS active_page_rows,
    MAX(fetched_at) AS latest_page_fetched_at
  FROM public.site_data_pages_current
  GROUP BY program_id
) AS page_counts
  ON page_counts.program_id = sdp.program_id
LEFT JOIN (
  SELECT
    program_id,
    COUNT(*) FILTER (WHERE detail_type = 'certification') AS certification_rows,
    COUNT(*) FILTER (WHERE detail_type = 'english_score') AS english_score_rows,
    COUNT(*) FILTER (WHERE detail_type = 'prerequisite') AS prerequisite_rows,
    COUNT(*) FILTER (WHERE detail_type = 'cost_item') AS cost_rows
  FROM (
    SELECT program_id, 'certification'::text AS detail_type FROM public.site_detail_certifications
    UNION ALL
    SELECT program_id, 'english_score'::text AS detail_type FROM public.site_detail_english_scores
    UNION ALL
    SELECT program_id, 'prerequisite'::text AS detail_type FROM public.site_detail_prerequisites
    UNION ALL
    SELECT program_id, 'cost_item'::text AS detail_type FROM public.site_detail_cost_items
  ) AS detail_rows
  GROUP BY program_id
) AS detail_counts
  ON detail_counts.program_id = sdp.program_id;
