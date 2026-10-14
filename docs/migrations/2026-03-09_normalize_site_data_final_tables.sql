BEGIN;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'application_open_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN application_open_raw TO application_open_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'priority_deadline_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN priority_deadline_raw TO priority_deadline_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'final_deadline_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN final_deadline_raw TO final_deadline_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'supporting_documents_deadline_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN supporting_documents_deadline_raw TO supporting_documents_deadline_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'interview_period_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN interview_period_raw TO interview_period_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'cohort_start_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN cohort_start_raw TO cohort_start_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'cohort_start_month_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN cohort_start_month_raw TO cohort_start_month_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'cohort_start_term_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN cohort_start_term_raw TO cohort_start_term_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'gpa_min_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN gpa_min_raw TO gpa_min_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'science_gpa_min_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN science_gpa_min_raw TO science_gpa_min_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'gre_min_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN gre_min_raw TO gre_requirement_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'icu_years_min_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN icu_years_min_raw TO icu_years_min_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'recommendation_count_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN recommendation_count_raw TO recommendation_count_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'credits_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN credits_raw TO credits_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'duration_months_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN duration_months_raw TO duration_months_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'class_size_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN class_size_raw TO class_size_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'avg_cases_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN avg_cases_raw TO avg_cases_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'avg_clinical_hours_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN avg_clinical_hours_raw TO avg_clinical_hours_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'attrition_rate_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN attrition_rate_raw TO attrition_rate_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'employment_rate_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN employment_rate_raw TO employment_rate_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'nce_first_time_pass_rate_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN nce_first_time_pass_rate_raw TO nce_first_time_pass_rate_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_data_programs'
      AND column_name = 'nce_overall_pass_rate_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_data_programs RENAME COLUMN nce_overall_pass_rate_raw TO nce_overall_pass_rate_text';
  END IF;
END $$;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS gre_requirement_level TEXT NULL CHECK (gre_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS gre_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS icu_requirement_level TEXT NULL CHECK (icu_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS icu_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS shadowing_requirement_level TEXT NULL CHECK (shadowing_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS shadowing_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS shadowing_hours_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS shadowing_hours_numeric NUMERIC(6,2) NULL,
  ADD COLUMN IF NOT EXISTS recommendation_requirement_level TEXT NULL CHECK (recommendation_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS recommendation_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS interview_requirement_level TEXT NULL CHECK (interview_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS interview_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS rn_license_requirement_level TEXT NULL CHECK (rn_license_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS rn_license_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS essay_requirement_level TEXT NULL CHECK (essay_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS essay_stage_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS resume_cv_requirement_level TEXT NULL CHECK (resume_cv_requirement_level IN ('required', 'preferred', 'conditional', 'unknown')),
  ADD COLUMN IF NOT EXISTS resume_cv_stage_text TEXT NULL;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_english_scores'
      AND column_name = 'overall_score_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_english_scores RENAME COLUMN overall_score_raw TO overall_score_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_english_scores'
      AND column_name = 'speaking_score_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_english_scores RENAME COLUMN speaking_score_raw TO speaking_score_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_english_scores'
      AND column_name = 'writing_score_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_english_scores RENAME COLUMN writing_score_raw TO writing_score_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_english_scores'
      AND column_name = 'reading_score_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_english_scores RENAME COLUMN reading_score_raw TO reading_score_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_english_scores'
      AND column_name = 'listening_score_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_english_scores RENAME COLUMN listening_score_raw TO listening_score_text';
  END IF;
END $$;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_cost_items'
      AND column_name = 'amount_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_cost_items RENAME COLUMN amount_raw TO amount_text';
  END IF;
  IF EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'site_detail_cost_items'
      AND column_name = 'effective_period_raw'
  ) THEN
    EXECUTE 'ALTER TABLE public.site_detail_cost_items RENAME COLUMN effective_period_raw TO effective_period_text';
  END IF;
END $$;

ALTER TABLE public.site_detail_certifications
  DROP COLUMN IF EXISTS required_bool;

UPDATE public.site_data_programs
SET cohort_start_month_numeric = EXTRACT(MONTH FROM cohort_start_date)::SMALLINT
WHERE cohort_start_date IS NOT NULL
  AND cohort_start_month_numeric IS NULL;

UPDATE public.site_data_programs
SET
  gre_requirement_level = 'required',
  gre_stage_text = 'application',
  gre_requirement_text = 'GRE verbal, quantitative, and analytical writing sections completed within the past four years',
  gre_note = 'GRE verbal, quantitative, and analytical writing sections must have been completed within the past four years.',
  icu_requirement_level = 'required',
  icu_stage_text = 'application',
  icu_note = 'A minimum of one year of intensive care nursing experience is required at application; two years are preferred. Experience must be in an area of intensive care nursing after successful completion of NCLEX-RN.',
  recommendation_requirement_level = 'required',
  recommendation_stage_text = 'application',
  recommendation_note = 'Two evaluations are required: one from the current critical care nursing supervisor and one from an RN, CRNA, or physician.',
  rn_license_requirement_level = 'required',
  rn_license_stage_text = 'application',
  rn_license_note = 'Current eligibility for unencumbered licensure to practice professional nursing in Texas is required.',
  cohort_start_month_numeric = COALESCE(cohort_start_month_numeric, 1)
WHERE program_id = '9ffc2a37-53a9-4520-b80c-9f570d5d0b9a';

UPDATE public.site_data_programs
SET
  icu_requirement_level = 'required',
  icu_stage_text = 'application',
  icu_note = 'A minimum of one year of ICU experience is required at application, and applicants must be currently working in an intensive or critical care unit.',
  recommendation_requirement_level = 'required',
  recommendation_stage_text = 'application',
  recommendation_note = 'Three professional references are required, including one from the current direct supervisor.',
  rn_license_requirement_level = 'required',
  rn_license_stage_text = 'application',
  rn_license_note = 'A current, active, unencumbered US registered nurse license is required.',
  shadowing_required = NULL,
  shadowing_requirement_level = 'conditional',
  shadowing_stage_text = 'interview',
  shadowing_hours_text = '8',
  shadowing_hours_numeric = 8,
  shadowing_note = 'Eight CRNA shadowing hours are required only for applicants invited to interview.'
WHERE program_id = 'ec03cbc3-97c7-4e72-b986-f72ab44aff89';

UPDATE public.site_data_programs
SET
  gre_required = NULL,
  gre_requirement_level = 'conditional',
  gre_stage_text = 'application',
  gre_requirement_text = 'GRE required for applicants with an overall GPA below 3.6 or a prelicensure degree from a pass/fail institution',
  gre_note = 'GRE is required only for applicants with an overall GPA below 3.6 or a prelicensure degree from a pass/fail institution.',
  icu_requirement_level = 'required',
  icu_stage_text = 'application_and_matriculation',
  icu_note = 'One year of full-time critical care experience within the past three years is preferred at application and required by matriculation. Step-down, pre-operative, and post-operative care do not qualify.',
  recommendation_requirement_level = 'required',
  recommendation_stage_text = 'application',
  recommendation_note = 'Three letters of recommendation are required, and one must come from a supervisor.',
  rn_license_requirement_level = 'required',
  rn_license_stage_text = 'application_and_matriculation',
  rn_license_note = 'Applicants must provide proof of an unencumbered RN license in their current state of practice at application and hold an unencumbered Georgia or multistate RN license before enrollment.',
  shadowing_required = NULL,
  shadowing_requirement_level = 'conditional',
  shadowing_stage_text = 'interview',
  shadowing_hours_text = '24',
  shadowing_hours_numeric = 24,
  shadowing_note = 'A minimum of 24 CRNA shadowing hours is required before the interview.'
WHERE program_id = 'd24bb751-15c6-496b-b911-33eaf35803dc';

UPDATE public.site_data_programs
SET
  gre_required = NULL,
  gre_requirement_level = 'preferred',
  gre_stage_text = 'application',
  gre_requirement_text = 'GRE total score above 300, including at least 150 verbal, 150 quantitative, and 4.0 analytical writing, is preferred',
  gre_note = 'GRE scores above 300 total, including at least 150 verbal, 150 quantitative, and 4.0 analytical writing, are preferred.',
  icu_requirement_level = 'required',
  icu_stage_text = 'application',
  icu_note = 'A minimum of two years of full-time critical care nursing experience is required at application. Experience must be direct patient care in a qualifying critical care area; emergency room, recovery room, operating room, labor and delivery, and step-down units do not satisfy the requirement.',
  recommendation_requirement_level = 'required',
  recommendation_stage_text = 'application',
  recommendation_note = 'Three professional references are required, including one from the immediate supervisor with contact number.',
  cohort_start_month_numeric = COALESCE(cohort_start_month_numeric, 5)
WHERE program_id = '4701c258-e7ad-4421-9d93-8d8b7366b681';

UPDATE public.site_detail_english_scores
SET exam_key = 'toefl_cbt'
WHERE exam_key = 'toefl_computer';

UPDATE public.site_detail_english_scores
SET
  overall_score_text = '6.5',
  overall_score_numeric = 6.50
WHERE id = '341cc1c6-8489-408f-afdd-fe3c6a8841b4';

WITH src AS (
  SELECT *
  FROM public.site_detail_prerequisites
  WHERE id = '570f1321-d087-4690-aeeb-8f6eb7b41b6a'
)
INSERT INTO public.site_detail_prerequisites
  (program_id, page_current_id, subject_key, requirement_level, min_credits, min_grade, lab_required,
   recency_note, equivalency_note, note, evidence_snippet, source_url, verified_at)
SELECT
  program_id,
  page_current_id,
  'anatomy',
  requirement_level,
  min_credits,
  min_grade,
  lab_required,
  recency_note,
  equivalency_note,
  note,
  'Undergraduate courses: You must have completed the following courses with a “B” or better: Anatomy',
  source_url,
  verified_at
FROM src
ON CONFLICT DO NOTHING;

WITH src AS (
  SELECT *
  FROM public.site_detail_prerequisites
  WHERE id = '570f1321-d087-4690-aeeb-8f6eb7b41b6a'
)
INSERT INTO public.site_detail_prerequisites
  (program_id, page_current_id, subject_key, requirement_level, min_credits, min_grade, lab_required,
   recency_note, equivalency_note, note, evidence_snippet, source_url, verified_at)
SELECT
  program_id,
  page_current_id,
  'physiology',
  requirement_level,
  min_credits,
  min_grade,
  lab_required,
  recency_note,
  equivalency_note,
  note,
  'Undergraduate courses: You must have completed the following courses with a “B” or better: Physiology',
  source_url,
  verified_at
FROM src
ON CONFLICT DO NOTHING;

DELETE FROM public.site_detail_prerequisites
WHERE id = '570f1321-d087-4690-aeeb-8f6eb7b41b6a';

UPDATE public.site_detail_cost_items
SET
  page_current_id = '9f98049d-aa1c-47cd-9580-7a923d848128',
  source_url = 'https://www.odu.edu/academics/programs/doctoral/nurse-anesthesia',
  amount_text = '486',
  amount_numeric = 486.00,
  note = 'Virginia resident tuition is $486 per credit.',
  evidence_snippet = 'Virginia Resident Cost Per-Credit $486'
WHERE id = '13d16b21-b622-4a78-978f-f14f6f6473be';

UPDATE public.site_detail_cost_items
SET
  page_current_id = '9f98049d-aa1c-47cd-9580-7a923d848128',
  source_url = 'https://www.odu.edu/academics/programs/doctoral/nurse-anesthesia',
  amount_text = '649',
  amount_numeric = 649.00,
  note = 'Technology-delivered courses outside Virginia and/or the United States cost $649 per credit.',
  evidence_snippet = 'Technology Delivered Courses Outside Virginia and/or the United States Cost Per-Credit $649'
WHERE id = '90940b3a-bd2c-40a4-a08a-f1e02c3f59ef';

UPDATE public.site_detail_cost_items
SET
  page_current_id = '9f98049d-aa1c-47cd-9580-7a923d848128',
  source_url = 'https://www.odu.edu/academics/programs/doctoral/nurse-anesthesia',
  amount_text = '1334.50',
  amount_numeric = 1334.50,
  note = 'Non-resident tuition is $1,334.50 per credit.',
  evidence_snippet = 'Non-Resident Cost Per-Credit $1,334.50'
WHERE id = 'b13948cb-6eec-4c67-9242-659ff0df0582';

COMMIT;
