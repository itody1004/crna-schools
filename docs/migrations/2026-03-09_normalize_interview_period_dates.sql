DROP VIEW IF EXISTS public.site_data_programs_schedule_view;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS interview_start_date DATE NULL,
  ADD COLUMN IF NOT EXISTS interview_end_date DATE NULL;

UPDATE public.site_data_programs
SET
  interview_start_date = DATE '2026-08-11',
  interview_end_date = DATE '2026-08-15'
WHERE interview_period_text = 'Aug. 11, Aug. 13 and Aug. 15, 2026 (in-person)';

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS interview_period_text;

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
  sdp.interview_start_date,
  sdp.interview_end_date,
  sdp.cohort_start_text,
  sdp.cohort_start_date,
  sdp.cohort_start_month_text,
  sdp.cohort_start_month_numeric,
  sdp.cohort_start_term_text
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;
