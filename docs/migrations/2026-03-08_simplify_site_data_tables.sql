BEGIN;

CREATE TABLE IF NOT EXISTS public.site_data_programs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL UNIQUE REFERENCES public.school_programs(id) ON DELETE CASCADE,
  program_url TEXT NULL,
  admissions_url TEXT NULL,
  apply_url TEXT NULL,
  tuition_url TEXT NULL,
  curriculum_url TEXT NULL,
  faq_url TEXT NULL,
  outcomes_url TEXT NULL,
  clinical_url TEXT NULL,
  faculty_url TEXT NULL,
  application_open_raw TEXT NULL,
  priority_deadline_raw TEXT NULL,
  final_deadline_raw TEXT NULL,
  supporting_documents_deadline_raw TEXT NULL,
  interview_period_raw TEXT NULL,
  cohort_start_raw TEXT NULL,
  cohort_start_month_raw TEXT NULL,
  cohort_start_term_raw TEXT NULL,
  gpa_min_raw TEXT NULL,
  science_gpa_min_raw TEXT NULL,
  gre_required BOOLEAN NULL,
  gre_min_raw TEXT NULL,
  gre_note TEXT NULL,
  icu_years_min_raw TEXT NULL,
  icu_note TEXT NULL,
  shadowing_required BOOLEAN NULL,
  shadowing_note TEXT NULL,
  recommendation_count_raw TEXT NULL,
  recommendation_note TEXT NULL,
  interview_required BOOLEAN NULL,
  interview_note TEXT NULL,
  rn_license_required BOOLEAN NULL,
  rn_license_note TEXT NULL,
  essay_required BOOLEAN NULL,
  essay_note TEXT NULL,
  resume_cv_required BOOLEAN NULL,
  resume_cv_note TEXT NULL,
  bls_required BOOLEAN NULL,
  acls_required BOOLEAN NULL,
  pals_required BOOLEAN NULL,
  ccrn_required BOOLEAN NULL,
  certification_note TEXT NULL,
  tuition_total_raw TEXT NULL,
  tuition_per_term_raw TEXT NULL,
  tuition_per_credit_raw TEXT NULL,
  mandatory_fees_raw TEXT NULL,
  travel_cost_raw TEXT NULL,
  housing_cost_raw TEXT NULL,
  cost_note TEXT NULL,
  credits_raw TEXT NULL,
  duration_months_raw TEXT NULL,
  class_size_raw TEXT NULL,
  avg_cases_raw TEXT NULL,
  avg_clinical_hours_raw TEXT NULL,
  attrition_rate_raw TEXT NULL,
  employment_rate_raw TEXT NULL,
  nce_first_time_pass_rate_raw TEXT NULL,
  nce_overall_pass_rate_raw TEXT NULL,
  travel_required BOOLEAN NULL,
  travel_note TEXT NULL,
  housing_support BOOLEAN NULL,
  housing_note TEXT NULL,
  rural_rotation BOOLEAN NULL,
  rural_rotation_note TEXT NULL,
  preferred_fetch_method TEXT NOT NULL DEFAULT 'http_simple' CHECK (
    preferred_fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  preferred_discovery_method TEXT NOT NULL DEFAULT 'seed_only' CHECK (
    preferred_discovery_method IN ('seed_only', 'seed_plus_search_manual', 'search_manual_only', 'manual_only')
  ),
  site_profile_status TEXT NOT NULL DEFAULT 'active' CHECK (
    site_profile_status IN ('active', 'needs_browser', 'blocked', 'manual_review')
  ),
  last_successful_fetch_method TEXT NULL CHECK (
    last_successful_fetch_method IS NULL OR last_successful_fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  last_http_status INTEGER NULL,
  site_search_query_hint TEXT NULL,
  site_profile_notes TEXT NULL,
  last_site_crawled_at TIMESTAMPTZ NULL,
  verified_by TEXT NULL,
  source_note TEXT NULL,
  verified_at TIMESTAMPTZ NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_programs_profile_status
ON public.site_data_programs (site_profile_status);

CREATE TABLE IF NOT EXISTS public.site_data_english_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  exam_key TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT 'application' CHECK (
    stage IN ('application', 'interview', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  ),
  applies_to TEXT NULL,
  overall_score_raw TEXT NULL,
  overall_score_numeric NUMERIC(8,2) NULL,
  speaking_score_raw TEXT NULL,
  speaking_score_numeric NUMERIC(8,2) NULL,
  writing_score_raw TEXT NULL,
  writing_score_numeric NUMERIC(8,2) NULL,
  reading_score_raw TEXT NULL,
  reading_score_numeric NUMERIC(8,2) NULL,
  listening_score_raw TEXT NULL,
  listening_score_numeric NUMERIC(8,2) NULL,
  note TEXT NULL,
  waiver_note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_data_english_scores_program_exam_source
    UNIQUE NULLS NOT DISTINCT (program_id, exam_key, applies_to, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_data_english_scores_program_id
ON public.site_data_english_scores (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_english_scores_exam_key
ON public.site_data_english_scores (exam_key);

INSERT INTO public.site_data_programs (program_id)
SELECT id
FROM public.school_programs
ON CONFLICT (program_id) DO NOTHING;

WITH page_rollup AS (
  SELECT
    program_id,
    COALESCE(
      MIN(page_url) FILTER (WHERE page_type = 'main_program'),
      MIN(page_url) FILTER (WHERE is_seed)
    ) AS program_url,
    MIN(page_url) FILTER (WHERE page_type = 'admissions') AS admissions_url,
    MIN(page_url) FILTER (WHERE page_type = 'apply') AS apply_url,
    MIN(page_url) FILTER (WHERE page_type = 'tuition') AS tuition_url,
    MIN(page_url) FILTER (WHERE page_type = 'curriculum') AS curriculum_url,
    MIN(page_url) FILTER (WHERE page_type = 'faq') AS faq_url,
    MIN(page_url) FILTER (WHERE page_type = 'outcomes') AS outcomes_url,
    MIN(page_url) FILTER (WHERE page_type = 'clinical') AS clinical_url,
    MIN(page_url) FILTER (WHERE page_type = 'faculty') AS faculty_url,
    MAX(fetched_at) AS last_site_crawled_at
  FROM public.site_data_pages_current
  GROUP BY program_id
)
UPDATE public.site_data_programs dst
SET
  program_url = COALESCE(dst.program_url, src.program_url),
  admissions_url = COALESCE(dst.admissions_url, src.admissions_url),
  apply_url = COALESCE(dst.apply_url, src.apply_url),
  tuition_url = COALESCE(dst.tuition_url, src.tuition_url),
  curriculum_url = COALESCE(dst.curriculum_url, src.curriculum_url),
  faq_url = COALESCE(dst.faq_url, src.faq_url),
  outcomes_url = COALESCE(dst.outcomes_url, src.outcomes_url),
  clinical_url = COALESCE(dst.clinical_url, src.clinical_url),
  faculty_url = COALESCE(dst.faculty_url, src.faculty_url),
  last_site_crawled_at = COALESCE(src.last_site_crawled_at, dst.last_site_crawled_at)
FROM page_rollup src
WHERE dst.program_id = src.program_id;

UPDATE public.site_data_programs dst
SET
  preferred_fetch_method = cp.preferred_fetch_method,
  preferred_discovery_method = cp.preferred_discovery_method,
  site_profile_status = cp.profile_status,
  last_successful_fetch_method = cp.last_successful_fetch_method,
  last_http_status = cp.last_http_status,
  site_search_query_hint = cp.search_query_hint,
  site_profile_notes = cp.notes
FROM public.site_data_crawl_profiles cp
WHERE dst.program_id = cp.program_id;

WITH app AS (
  SELECT
    program_id,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'application_open') AS application_open_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'priority_deadline') AS priority_deadline_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'final_deadline') AS final_deadline_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'supporting_documents_deadline') AS supporting_documents_deadline_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'interview_period') AS interview_period_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'cohort_start_date') AS cohort_start_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'cohort_start_month') AS cohort_start_month_raw,
    string_agg(DISTINCT COALESCE(value_text, value_date::text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'cohort_start_term') AS cohort_start_term_raw,
    MIN(value_text) FILTER (WHERE item_key = 'program_url') AS program_url,
    MIN(value_text) FILTER (WHERE item_key = 'admissions_url') AS admissions_url,
    MIN(value_text) FILTER (WHERE item_key = 'apply_url') AS apply_url,
    MIN(value_text) FILTER (WHERE item_key = 'tuition_url') AS tuition_url,
    MIN(value_text) FILTER (WHERE item_key = 'curriculum_url') AS curriculum_url,
    MIN(value_text) FILTER (WHERE item_key = 'faq_url') AS faq_url,
    MIN(value_text) FILTER (WHERE item_key = 'outcomes_url') AS outcomes_url,
    MIN(value_text) FILTER (WHERE item_key = 'clinical_url') AS clinical_url,
    MIN(value_text) FILTER (WHERE item_key = 'faculty_url') AS faculty_url,
    MAX(verified_at) AS verified_at
  FROM public.site_data_application_items
  GROUP BY program_id
)
UPDATE public.site_data_programs dst
SET
  application_open_raw = COALESCE(app.application_open_raw, dst.application_open_raw),
  priority_deadline_raw = COALESCE(app.priority_deadline_raw, dst.priority_deadline_raw),
  final_deadline_raw = COALESCE(app.final_deadline_raw, dst.final_deadline_raw),
  supporting_documents_deadline_raw = COALESCE(app.supporting_documents_deadline_raw, dst.supporting_documents_deadline_raw),
  interview_period_raw = COALESCE(app.interview_period_raw, dst.interview_period_raw),
  cohort_start_raw = COALESCE(app.cohort_start_raw, dst.cohort_start_raw),
  cohort_start_month_raw = COALESCE(app.cohort_start_month_raw, dst.cohort_start_month_raw),
  cohort_start_term_raw = COALESCE(app.cohort_start_term_raw, dst.cohort_start_term_raw),
  interview_required = CASE
    WHEN app.interview_period_raw IS NOT NULL THEN TRUE
    ELSE dst.interview_required
  END,
  program_url = COALESCE(dst.program_url, app.program_url),
  admissions_url = COALESCE(dst.admissions_url, app.admissions_url),
  apply_url = COALESCE(dst.apply_url, app.apply_url),
  tuition_url = COALESCE(dst.tuition_url, app.tuition_url),
  curriculum_url = COALESCE(dst.curriculum_url, app.curriculum_url),
  faq_url = COALESCE(dst.faq_url, app.faq_url),
  outcomes_url = COALESCE(dst.outcomes_url, app.outcomes_url),
  clinical_url = COALESCE(dst.clinical_url, app.clinical_url),
  faculty_url = COALESCE(dst.faculty_url, app.faculty_url),
  verified_at = COALESCE(GREATEST(dst.verified_at, app.verified_at), dst.verified_at, app.verified_at),
  verified_by = COALESCE(dst.verified_by, 'manual')
FROM app
WHERE dst.program_id = app.program_id;

WITH req AS (
  SELECT
    program_id,
    string_agg(DISTINCT COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'gpa_min') AS gpa_min_raw,
    string_agg(DISTINCT COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'science_gpa_min') AS science_gpa_min_raw,
    bool_or(CASE WHEN item_key = 'gre' THEN COALESCE(value_bool, TRUE) END) AS gre_required,
    string_agg(DISTINCT COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'gre') AS gre_min_raw,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'gre') AS gre_note,
    string_agg(DISTINCT COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'icu_years') AS icu_years_min_raw,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'icu_years') AS icu_note,
    bool_or(CASE WHEN item_key = 'shadowing' THEN COALESCE(value_bool, TRUE) END) AS shadowing_required,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'shadowing') AS shadowing_note,
    string_agg(DISTINCT COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), E'\n')
      FILTER (WHERE item_key = 'recommendation') AS recommendation_count_raw,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'recommendation') AS recommendation_note,
    bool_or(CASE WHEN item_key = 'interview' THEN COALESCE(value_bool, TRUE) END) AS interview_required,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'interview') AS interview_note,
    bool_or(CASE WHEN item_key = 'rn_license' THEN COALESCE(value_bool, TRUE) END) AS rn_license_required,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'rn_license') AS rn_license_note,
    bool_or(CASE WHEN item_key = 'essay' THEN COALESCE(value_bool, TRUE) END) AS essay_required,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'essay') AS essay_note,
    bool_or(CASE WHEN item_key = 'resume_cv' THEN COALESCE(value_bool, TRUE) END) AS resume_cv_required,
    string_agg(DISTINCT concat_ws(' | ', requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'resume_cv') AS resume_cv_note,
    bool_or(CASE WHEN item_key = 'bls' THEN COALESCE(value_bool, TRUE) END) AS bls_required,
    bool_or(CASE WHEN item_key = 'acls' THEN COALESCE(value_bool, TRUE) END) AS acls_required,
    bool_or(CASE WHEN item_key = 'pals' THEN COALESCE(value_bool, TRUE) END) AS pals_required,
    bool_or(CASE WHEN item_key = 'ccrn' THEN COALESCE(value_bool, TRUE) END) AS ccrn_required,
    string_agg(DISTINCT concat_ws(' | ', item_key, requirement_level, stage, applies_to, unit, note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key IN ('bls', 'acls', 'pals', 'ccrn')) AS certification_note,
    MAX(verified_at) AS verified_at
  FROM public.site_data_requirement_items
  GROUP BY program_id
)
UPDATE public.site_data_programs dst
SET
  gpa_min_raw = COALESCE(req.gpa_min_raw, dst.gpa_min_raw),
  science_gpa_min_raw = COALESCE(req.science_gpa_min_raw, dst.science_gpa_min_raw),
  gre_required = COALESCE(req.gre_required, dst.gre_required),
  gre_min_raw = COALESCE(req.gre_min_raw, dst.gre_min_raw),
  gre_note = COALESCE(req.gre_note, dst.gre_note),
  icu_years_min_raw = COALESCE(req.icu_years_min_raw, dst.icu_years_min_raw),
  icu_note = COALESCE(req.icu_note, dst.icu_note),
  shadowing_required = COALESCE(req.shadowing_required, dst.shadowing_required),
  shadowing_note = COALESCE(req.shadowing_note, dst.shadowing_note),
  recommendation_count_raw = COALESCE(req.recommendation_count_raw, dst.recommendation_count_raw),
  recommendation_note = COALESCE(req.recommendation_note, dst.recommendation_note),
  interview_required = COALESCE(req.interview_required, dst.interview_required),
  interview_note = COALESCE(req.interview_note, dst.interview_note),
  rn_license_required = COALESCE(req.rn_license_required, dst.rn_license_required),
  rn_license_note = COALESCE(req.rn_license_note, dst.rn_license_note),
  essay_required = COALESCE(req.essay_required, dst.essay_required),
  essay_note = COALESCE(req.essay_note, dst.essay_note),
  resume_cv_required = COALESCE(req.resume_cv_required, dst.resume_cv_required),
  resume_cv_note = COALESCE(req.resume_cv_note, dst.resume_cv_note),
  bls_required = COALESCE(req.bls_required, dst.bls_required),
  acls_required = COALESCE(req.acls_required, dst.acls_required),
  pals_required = COALESCE(req.pals_required, dst.pals_required),
  ccrn_required = COALESCE(req.ccrn_required, dst.ccrn_required),
  certification_note = COALESCE(req.certification_note, dst.certification_note),
  verified_at = COALESCE(GREATEST(dst.verified_at, req.verified_at), dst.verified_at, req.verified_at),
  verified_by = COALESCE(dst.verified_by, 'manual')
FROM req
WHERE dst.program_id = req.program_id;

WITH cost AS (
  SELECT
    program_id,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key = 'tuition_total') AS tuition_total_raw,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key = 'tuition_per_term') AS tuition_per_term_raw,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key = 'tuition_per_credit') AS tuition_per_credit_raw,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key = 'mandatory_fees') AS mandatory_fees_raw,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key IN ('travel_cost', 'travel_cost_estimate')) AS travel_cost_raw,
    string_agg(DISTINCT concat_ws(' | ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), currency, cadence, applies_to), E'\n')
      FILTER (WHERE item_key IN ('housing_cost', 'housing_cost_estimate')) AS housing_cost_raw,
    string_agg(DISTINCT concat_ws(' | ', note, evidence_snippet, source_url), E'\n') AS cost_note,
    MAX(verified_at) AS verified_at
  FROM public.site_data_cost_items
  GROUP BY program_id
)
UPDATE public.site_data_programs dst
SET
  tuition_total_raw = COALESCE(cost.tuition_total_raw, dst.tuition_total_raw),
  tuition_per_term_raw = COALESCE(cost.tuition_per_term_raw, dst.tuition_per_term_raw),
  tuition_per_credit_raw = COALESCE(cost.tuition_per_credit_raw, dst.tuition_per_credit_raw),
  mandatory_fees_raw = COALESCE(cost.mandatory_fees_raw, dst.mandatory_fees_raw),
  travel_cost_raw = COALESCE(cost.travel_cost_raw, dst.travel_cost_raw),
  housing_cost_raw = COALESCE(cost.housing_cost_raw, dst.housing_cost_raw),
  cost_note = COALESCE(cost.cost_note, dst.cost_note),
  verified_at = COALESCE(GREATEST(dst.verified_at, cost.verified_at), dst.verified_at, cost.verified_at),
  verified_by = COALESCE(dst.verified_by, 'manual')
FROM cost
WHERE dst.program_id = cost.program_id;

WITH outcome AS (
  SELECT
    program_id,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'credits') AS credits_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'duration_months') AS duration_months_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'class_size') AS class_size_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'avg_cases') AS avg_cases_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'avg_clinical_hours') AS avg_clinical_hours_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'attrition_rate') AS attrition_rate_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'employment_rate') AS employment_rate_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'nce_first_time_pass_rate') AS nce_first_time_pass_rate_raw,
    string_agg(DISTINCT concat_ws(' ', COALESCE(value_text, trim(to_char(value_number, 'FM999999999990.##'))), unit), E'\n')
      FILTER (WHERE item_key = 'nce_overall_pass_rate') AS nce_overall_pass_rate_raw,
    bool_or(CASE WHEN item_key = 'travel_required' THEN COALESCE(value_bool, TRUE) END) AS travel_required,
    string_agg(DISTINCT concat_ws(' | ', note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'travel_required') AS travel_note,
    bool_or(CASE WHEN item_key = 'housing_support' THEN COALESCE(value_bool, TRUE) END) AS housing_support,
    string_agg(DISTINCT concat_ws(' | ', note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'housing_support') AS housing_note,
    bool_or(CASE WHEN item_key = 'rural_rotation' THEN COALESCE(value_bool, TRUE) END) AS rural_rotation,
    string_agg(DISTINCT concat_ws(' | ', note, evidence_snippet, source_url), E'\n')
      FILTER (WHERE item_key = 'rural_rotation') AS rural_rotation_note,
    MAX(verified_at) AS verified_at
  FROM public.site_data_outcome_items
  GROUP BY program_id
)
UPDATE public.site_data_programs dst
SET
  credits_raw = COALESCE(outcome.credits_raw, dst.credits_raw),
  duration_months_raw = COALESCE(outcome.duration_months_raw, dst.duration_months_raw),
  class_size_raw = COALESCE(outcome.class_size_raw, dst.class_size_raw),
  avg_cases_raw = COALESCE(outcome.avg_cases_raw, dst.avg_cases_raw),
  avg_clinical_hours_raw = COALESCE(outcome.avg_clinical_hours_raw, dst.avg_clinical_hours_raw),
  attrition_rate_raw = COALESCE(outcome.attrition_rate_raw, dst.attrition_rate_raw),
  employment_rate_raw = COALESCE(outcome.employment_rate_raw, dst.employment_rate_raw),
  nce_first_time_pass_rate_raw = COALESCE(outcome.nce_first_time_pass_rate_raw, dst.nce_first_time_pass_rate_raw),
  nce_overall_pass_rate_raw = COALESCE(outcome.nce_overall_pass_rate_raw, dst.nce_overall_pass_rate_raw),
  travel_required = COALESCE(outcome.travel_required, dst.travel_required),
  travel_note = COALESCE(outcome.travel_note, dst.travel_note),
  housing_support = COALESCE(outcome.housing_support, dst.housing_support),
  housing_note = COALESCE(outcome.housing_note, dst.housing_note),
  rural_rotation = COALESCE(outcome.rural_rotation, dst.rural_rotation),
  rural_rotation_note = COALESCE(outcome.rural_rotation_note, dst.rural_rotation_note),
  verified_at = COALESCE(GREATEST(dst.verified_at, outcome.verified_at), dst.verified_at, outcome.verified_at),
  verified_by = COALESCE(dst.verified_by, 'manual')
FROM outcome
WHERE dst.program_id = outcome.program_id;

INSERT INTO public.site_data_english_scores (
  program_id,
  page_current_id,
  exam_key,
  stage,
  applies_to,
  overall_score_raw,
  overall_score_numeric,
  speaking_score_raw,
  speaking_score_numeric,
  writing_score_raw,
  writing_score_numeric,
  reading_score_raw,
  reading_score_numeric,
  listening_score_raw,
  listening_score_numeric,
  note,
  waiver_note,
  evidence_snippet,
  source_url,
  verified_at
)
SELECT
  program_id,
  page_current_id,
  exam_key,
  stage,
  applies_to,
  CASE WHEN overall_min_score IS NULL THEN NULL ELSE trim(to_char(overall_min_score, 'FM999999999990.##')) END,
  overall_min_score,
  CASE WHEN speaking_min_score IS NULL THEN NULL ELSE trim(to_char(speaking_min_score, 'FM999999999990.##')) END,
  speaking_min_score,
  CASE WHEN writing_min_score IS NULL THEN NULL ELSE trim(to_char(writing_min_score, 'FM999999999990.##')) END,
  writing_min_score,
  CASE WHEN reading_min_score IS NULL THEN NULL ELSE trim(to_char(reading_min_score, 'FM999999999990.##')) END,
  reading_min_score,
  CASE WHEN listening_min_score IS NULL THEN NULL ELSE trim(to_char(listening_min_score, 'FM999999999990.##')) END,
  listening_min_score,
  score_note,
  waiver_note,
  evidence_snippet,
  source_url,
  verified_at
FROM public.site_data_english_requirements
ON CONFLICT (program_id, exam_key, applies_to, source_url)
DO NOTHING;

DROP TABLE IF EXISTS public.site_data_candidates;
DROP TABLE IF EXISTS public.site_data_crawl_profiles;
DROP TABLE IF EXISTS public.site_data_application_items;
DROP TABLE IF EXISTS public.site_data_requirement_items;
DROP TABLE IF EXISTS public.site_data_english_requirements;
DROP TABLE IF EXISTS public.site_data_cost_items;
DROP TABLE IF EXISTS public.site_data_outcome_items;
DROP TABLE IF EXISTS public.site_data_schema_gaps;

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_programs ON public.site_data_programs;
CREATE TRIGGER trg_set_updated_at_site_data_programs
BEFORE UPDATE ON public.site_data_programs
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_english_scores ON public.site_data_english_scores;
CREATE TRIGGER trg_set_updated_at_site_data_english_scores
BEFORE UPDATE ON public.site_data_english_scores
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
