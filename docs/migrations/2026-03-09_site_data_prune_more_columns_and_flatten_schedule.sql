ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS application_open_text TEXT NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_text TEXT NULL;

UPDATE public.site_data_programs
SET
  application_open_text = COALESCE(
    application_open_text,
    TO_CHAR(application_open_date, 'YYYY-MM-DD'),
    application_open_recurring_mmdd
  ),
  final_deadline_text = COALESCE(
    final_deadline_text,
    TO_CHAR(final_deadline_date, 'YYYY-MM-DD'),
    final_deadline_recurring_mmdd
  );

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS application_open_date,
  DROP COLUMN IF EXISTS application_open_recurring_mmdd,
  DROP COLUMN IF EXISTS priority_deadline_date,
  DROP COLUMN IF EXISTS priority_deadline_recurring_mmdd,
  DROP COLUMN IF EXISTS priority_deadline_note,
  DROP COLUMN IF EXISTS final_deadline_date,
  DROP COLUMN IF EXISTS final_deadline_recurring_mmdd,
  DROP COLUMN IF EXISTS supporting_documents_deadline_date,
  DROP COLUMN IF EXISTS supporting_documents_deadline_recurring_mmdd,
  DROP COLUMN IF EXISTS supporting_documents_deadline_note,
  DROP COLUMN IF EXISTS avg_clinical_hours_min_numeric,
  DROP COLUMN IF EXISTS avg_clinical_hours_max_numeric,
  DROP COLUMN IF EXISTS avg_clinical_hours_qualifier,
  DROP COLUMN IF EXISTS travel_required,
  DROP COLUMN IF EXISTS travel_note,
  DROP COLUMN IF EXISTS housing_support,
  DROP COLUMN IF EXISTS housing_note,
  DROP COLUMN IF EXISTS rural_rotation,
  DROP COLUMN IF EXISTS rural_rotation_note;
