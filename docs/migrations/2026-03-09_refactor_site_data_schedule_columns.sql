DROP VIEW IF EXISTS public.site_data_programs_schedule_view;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS application_open_month_day TEXT NULL,
  ADD COLUMN IF NOT EXISTS application_open_note TEXT NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_month_day TEXT NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_note TEXT NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_month_day TEXT NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_note TEXT NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_month_day TEXT NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_note TEXT NULL,
  ADD COLUMN IF NOT EXISTS cohort_start_note TEXT NULL;

UPDATE public.site_data_programs
SET
  application_open_month_day = CASE
    WHEN application_open_date IS NULL
      AND application_open_month IS NOT NULL
      AND application_open_day IS NOT NULL
    THEN LPAD(application_open_month::text, 2, '0') || '-' || LPAD(application_open_day::text, 2, '0')
    ELSE NULL
  END,
  application_open_note = CASE
    WHEN application_open_text IS NULL THEN NULL
    WHEN application_open_date IS NULL
      AND application_open_month IS NOT NULL
      AND application_open_day IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          REGEXP_REPLACE(
            application_open_text,
            '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\s*',
            '',
            'i'
          ),
          '(each year|every year|annually|annual)',
          '',
          'ig'
        ),
        ' ,;-'
      ),
      ''
    )
    WHEN application_open_date IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          application_open_text,
          '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s*\d{4}\s*',
          '',
          'i'
        ),
        ' ,;-'
      ),
      ''
    )
    ELSE application_open_text
  END,
  priority_deadline_month_day = CASE
    WHEN priority_deadline_date IS NULL
      AND priority_deadline_month IS NOT NULL
      AND priority_deadline_day IS NOT NULL
    THEN LPAD(priority_deadline_month::text, 2, '0') || '-' || LPAD(priority_deadline_day::text, 2, '0')
    ELSE NULL
  END,
  priority_deadline_note = CASE
    WHEN priority_deadline_text IS NULL THEN NULL
    WHEN priority_deadline_date IS NULL
      AND priority_deadline_month IS NOT NULL
      AND priority_deadline_day IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          REGEXP_REPLACE(
            priority_deadline_text,
            '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\s*',
            '',
            'i'
          ),
          '(each year|every year|annually|annual)',
          '',
          'ig'
        ),
        ' ,;-'
      ),
      ''
    )
    WHEN priority_deadline_date IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          priority_deadline_text,
          '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s*\d{4}\s*',
          '',
          'i'
        ),
        ' ,;-'
      ),
      ''
    )
    ELSE priority_deadline_text
  END,
  final_deadline_month_day = CASE
    WHEN final_deadline_date IS NULL
      AND final_deadline_month IS NOT NULL
      AND final_deadline_day IS NOT NULL
    THEN LPAD(final_deadline_month::text, 2, '0') || '-' || LPAD(final_deadline_day::text, 2, '0')
    ELSE NULL
  END,
  final_deadline_note = CASE
    WHEN final_deadline_text IS NULL THEN NULL
    WHEN final_deadline_date IS NULL
      AND final_deadline_month IS NOT NULL
      AND final_deadline_day IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          REGEXP_REPLACE(
            final_deadline_text,
            '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\s*',
            '',
            'i'
          ),
          '(each year|every year|annually|annual)',
          '',
          'ig'
        ),
        ' ,;-'
      ),
      ''
    )
    WHEN final_deadline_date IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          final_deadline_text,
          '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s*\d{4}\s*',
          '',
          'i'
        ),
        ' ,;-'
      ),
      ''
    )
    ELSE final_deadline_text
  END,
  supporting_documents_deadline_month_day = CASE
    WHEN supporting_documents_deadline_date IS NULL
      AND supporting_documents_deadline_month IS NOT NULL
      AND supporting_documents_deadline_day IS NOT NULL
    THEN LPAD(supporting_documents_deadline_month::text, 2, '0') || '-' || LPAD(supporting_documents_deadline_day::text, 2, '0')
    ELSE NULL
  END,
  supporting_documents_deadline_note = CASE
    WHEN supporting_documents_deadline_text IS NULL THEN NULL
    WHEN supporting_documents_deadline_date IS NULL
      AND supporting_documents_deadline_month IS NOT NULL
      AND supporting_documents_deadline_day IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          REGEXP_REPLACE(
            supporting_documents_deadline_text,
            '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\s*',
            '',
            'i'
          ),
          '(each year|every year|annually|annual)',
          '',
          'ig'
        ),
        ' ,;-'
      ),
      ''
    )
    WHEN supporting_documents_deadline_date IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          supporting_documents_deadline_text,
          '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s*\d{4}\s*',
          '',
          'i'
        ),
        ' ,;-'
      ),
      ''
    )
    ELSE supporting_documents_deadline_text
  END,
  cohort_start_note = CASE
    WHEN cohort_start_term_text IS NOT NULL AND cohort_start_month_text IS NOT NULL
      THEN cohort_start_month_text
    WHEN cohort_start_text IS NULL THEN NULL
    WHEN cohort_start_date IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          cohort_start_text,
          '^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s*\d{4}\s*',
          '',
          'i'
        ),
        ' ,;-'
      ),
      ''
    )
    WHEN cohort_start_term_text IS NOT NULL
    THEN NULLIF(
      BTRIM(
        REGEXP_REPLACE(
          cohort_start_text,
          '^(Spring|Summer|Fall|Winter)\s+(semester|term)\s*',
          '',
          'i'
        ),
        ' ()'
      ),
      ''
    )
    ELSE cohort_start_text
  END;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS application_open_text,
  DROP COLUMN IF EXISTS application_open_month,
  DROP COLUMN IF EXISTS application_open_day,
  DROP COLUMN IF EXISTS application_open_is_annual,
  DROP COLUMN IF EXISTS priority_deadline_text,
  DROP COLUMN IF EXISTS priority_deadline_month,
  DROP COLUMN IF EXISTS priority_deadline_day,
  DROP COLUMN IF EXISTS priority_deadline_is_annual,
  DROP COLUMN IF EXISTS final_deadline_text,
  DROP COLUMN IF EXISTS final_deadline_month,
  DROP COLUMN IF EXISTS final_deadline_day,
  DROP COLUMN IF EXISTS final_deadline_is_annual,
  DROP COLUMN IF EXISTS supporting_documents_deadline_text,
  DROP COLUMN IF EXISTS supporting_documents_deadline_month,
  DROP COLUMN IF EXISTS supporting_documents_deadline_day,
  DROP COLUMN IF EXISTS supporting_documents_deadline_is_annual,
  DROP COLUMN IF EXISTS cohort_start_text,
  DROP COLUMN IF EXISTS cohort_start_month_text,
  DROP COLUMN IF EXISTS cohort_start_month_numeric;

CREATE OR REPLACE VIEW public.site_data_programs_schedule_view AS
SELECT
  sp.id AS program_id,
  sdp.application_open_date,
  sdp.application_open_month_day,
  sdp.application_open_note,
  sdp.priority_deadline_date,
  sdp.priority_deadline_month_day,
  sdp.priority_deadline_note,
  sdp.final_deadline_date,
  sdp.final_deadline_month_day,
  sdp.final_deadline_note,
  sdp.supporting_documents_deadline_date,
  sdp.supporting_documents_deadline_month_day,
  sdp.supporting_documents_deadline_note,
  sdp.interview_start_date,
  sdp.interview_end_date,
  sdp.interview_note,
  sdp.cohort_start_date,
  sdp.cohort_start_term_text,
  sdp.cohort_start_note
FROM public.site_data_programs sdp
JOIN public.school_programs sp
  ON sp.id = sdp.program_id;
