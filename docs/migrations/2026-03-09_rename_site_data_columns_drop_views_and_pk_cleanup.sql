DROP VIEW IF EXISTS public.site_data_programs_schedule_view;
DROP VIEW IF EXISTS public.site_data_programs_requirements_view;
DROP VIEW IF EXISTS public.site_data_programs_outcomes_view;

ALTER TABLE public.site_data_programs
  RENAME COLUMN application_open_month_day TO application_open_recurring_mmdd;

ALTER TABLE public.site_data_programs
  RENAME COLUMN priority_deadline_month_day TO priority_deadline_recurring_mmdd;

ALTER TABLE public.site_data_programs
  RENAME COLUMN final_deadline_month_day TO final_deadline_recurring_mmdd;

ALTER TABLE public.site_data_programs
  RENAME COLUMN supporting_documents_deadline_month_day TO supporting_documents_deadline_recurring_mmdd;

ALTER TABLE public.site_data_programs
  RENAME COLUMN cohort_start_term_text TO cohort_start_term;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_condition_note TO gre_requirement_note;

ALTER TABLE public.site_data_programs
  DROP CONSTRAINT IF EXISTS site_data_programs_pkey;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS id,
  DROP COLUMN IF EXISTS created_at;

ALTER TABLE public.site_data_programs
  DROP CONSTRAINT IF EXISTS site_data_programs_program_id_key;

ALTER TABLE public.site_data_programs
  ADD CONSTRAINT site_data_programs_pkey PRIMARY KEY (program_id);
