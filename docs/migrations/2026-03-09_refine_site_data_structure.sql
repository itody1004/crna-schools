BEGIN;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'uq_site_data_pages_current_program_url'
  ) THEN
    ALTER TABLE public.site_data_pages_current
      RENAME CONSTRAINT uq_site_data_pages_current_program_url
      TO uq_site_data_pages_current_program_page_url;
  END IF;
END $$;

ALTER TABLE IF EXISTS public.site_data_english_scores
  RENAME TO site_detail_english_scores;

ALTER TABLE IF EXISTS public.site_data_prerequisites
  RENAME TO site_detail_prerequisites;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'uq_site_data_english_scores_program_exam_source'
  ) THEN
    ALTER TABLE public.site_detail_english_scores
      RENAME CONSTRAINT uq_site_data_english_scores_program_exam_source
      TO uq_site_detail_english_scores_program_exam_source;
  END IF;
END $$;

ALTER INDEX IF EXISTS public.idx_site_data_english_scores_program_id
  RENAME TO idx_site_detail_english_scores_program_id;
ALTER INDEX IF EXISTS public.idx_site_data_english_scores_exam_key
  RENAME TO idx_site_detail_english_scores_exam_key;
ALTER INDEX IF EXISTS public.idx_site_data_prerequisites_program_id
  RENAME TO idx_site_detail_prerequisites_program_id;
ALTER INDEX IF EXISTS public.idx_site_data_prerequisites_page_current_id
  RENAME TO idx_site_detail_prerequisites_page_current_id;
ALTER INDEX IF EXISTS public.idx_site_data_prerequisites_subject_key
  RENAME TO idx_site_detail_prerequisites_subject_key;

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_english_scores ON public.site_detail_english_scores;
DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_prerequisites ON public.site_detail_prerequisites;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS application_open_date DATE NULL,
  ADD COLUMN IF NOT EXISTS application_open_month SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS application_open_day SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS application_open_is_annual BOOLEAN NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_date DATE NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_month SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_day SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS priority_deadline_is_annual BOOLEAN NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_date DATE NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_month SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_day SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS final_deadline_is_annual BOOLEAN NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_date DATE NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_month SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_day SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS supporting_documents_deadline_is_annual BOOLEAN NULL,
  ADD COLUMN IF NOT EXISTS cohort_start_date DATE NULL,
  ADD COLUMN IF NOT EXISTS cohort_start_month_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS gpa_min_numeric NUMERIC(4,2) NULL,
  ADD COLUMN IF NOT EXISTS science_gpa_min_numeric NUMERIC(4,2) NULL,
  ADD COLUMN IF NOT EXISTS icu_years_min_numeric NUMERIC(4,2) NULL,
  ADD COLUMN IF NOT EXISTS recommendation_count_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS credits_numeric NUMERIC(6,2) NULL,
  ADD COLUMN IF NOT EXISTS duration_months_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS class_size_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS avg_cases_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS avg_clinical_hours_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS attrition_rate_numeric NUMERIC(5,2) NULL,
  ADD COLUMN IF NOT EXISTS employment_rate_numeric NUMERIC(5,2) NULL,
  ADD COLUMN IF NOT EXISTS nce_first_time_pass_rate_numeric NUMERIC(5,2) NULL,
  ADD COLUMN IF NOT EXISTS nce_overall_pass_rate_numeric NUMERIC(5,2) NULL;

CREATE TABLE IF NOT EXISTS public.site_detail_cost_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  amount_raw TEXT NULL,
  amount_numeric NUMERIC(12,2) NULL,
  currency TEXT NULL,
  cadence TEXT NULL,
  residency_scope TEXT NULL,
  delivery_scope TEXT NULL,
  location_scope TEXT NULL,
  track_scope TEXT NULL,
  applies_to TEXT NULL,
  effective_period_raw TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_detail_cost_items_source
    UNIQUE NULLS NOT DISTINCT (
      program_id, item_key, amount_raw, cadence, residency_scope, delivery_scope, location_scope, track_scope, source_url
    )
);

CREATE INDEX IF NOT EXISTS idx_site_detail_cost_items_program_id
ON public.site_detail_cost_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_cost_items_item_key
ON public.site_detail_cost_items (item_key);

WITH page_sources AS (
  SELECT
    program_id,
    COALESCE(
      MIN(page_url) FILTER (WHERE page_type = 'tuition'),
      MIN(page_url) FILTER (WHERE page_type = 'main_program'),
      MIN(page_url) FILTER (WHERE is_seed)
    ) AS source_url
  FROM public.site_data_pages_current
  GROUP BY program_id
),
source_rows AS (
  SELECT
    sdp.program_id,
    COALESCE(ps.source_url, '') AS source_url,
    tuition_total_raw,
    tuition_per_term_raw,
    tuition_per_credit_raw,
    mandatory_fees_raw,
    travel_cost_raw,
    housing_cost_raw,
    cost_note
  FROM public.site_data_programs sdp
  LEFT JOIN page_sources ps
    ON ps.program_id = sdp.program_id
),
expanded_rows AS (
  SELECT program_id, source_url, cost_note, 'tuition_total'::text AS item_key, tuition_total_raw AS raw_line
  FROM source_rows
  WHERE tuition_total_raw IS NOT NULL
  UNION ALL
  SELECT program_id, source_url, cost_note, 'tuition_per_term'::text AS item_key, line AS raw_line
  FROM source_rows, regexp_split_to_table(COALESCE(tuition_per_term_raw, ''), E'\\n+') AS line
  WHERE tuition_per_term_raw IS NOT NULL AND trim(line) <> ''
  UNION ALL
  SELECT program_id, source_url, cost_note, 'tuition_per_credit'::text AS item_key, line AS raw_line
  FROM source_rows, regexp_split_to_table(COALESCE(tuition_per_credit_raw, ''), E'\\n+') AS line
  WHERE tuition_per_credit_raw IS NOT NULL AND trim(line) <> ''
  UNION ALL
  SELECT program_id, source_url, cost_note, 'mandatory_fees'::text AS item_key, mandatory_fees_raw AS raw_line
  FROM source_rows
  WHERE mandatory_fees_raw IS NOT NULL
  UNION ALL
  SELECT program_id, source_url, cost_note, 'travel_cost'::text AS item_key, travel_cost_raw AS raw_line
  FROM source_rows
  WHERE travel_cost_raw IS NOT NULL
  UNION ALL
  SELECT program_id, source_url, cost_note, 'housing_cost'::text AS item_key, housing_cost_raw AS raw_line
  FROM source_rows
  WHERE housing_cost_raw IS NOT NULL
),
parsed_rows AS (
  SELECT
    program_id,
    item_key,
    NULLIF(trim(split_part(raw_line, '|', 1)), '') AS amount_raw,
    NULLIF(regexp_replace(trim(split_part(raw_line, '|', 1)), '[^0-9.]', '', 'g'), '')::NUMERIC(12,2) AS amount_numeric,
    NULLIF(trim(split_part(raw_line, '|', 2)), '') AS currency,
    NULLIF(trim(split_part(raw_line, '|', 3)), '') AS cadence,
    NULLIF(trim(split_part(raw_line, '|', 4)), '') AS applies_to,
    cost_note AS note,
    source_url
  FROM expanded_rows
)
INSERT INTO public.site_detail_cost_items (
  program_id,
  item_key,
  amount_raw,
  amount_numeric,
  currency,
  cadence,
  applies_to,
  note,
  source_url
)
SELECT
  program_id,
  item_key,
  amount_raw,
  amount_numeric,
  currency,
  cadence,
  applies_to,
  note,
  source_url
FROM parsed_rows
ON CONFLICT DO NOTHING;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS program_url,
  DROP COLUMN IF EXISTS admissions_url,
  DROP COLUMN IF EXISTS apply_url,
  DROP COLUMN IF EXISTS tuition_url,
  DROP COLUMN IF EXISTS curriculum_url,
  DROP COLUMN IF EXISTS faq_url,
  DROP COLUMN IF EXISTS outcomes_url,
  DROP COLUMN IF EXISTS clinical_url,
  DROP COLUMN IF EXISTS faculty_url,
  DROP COLUMN IF EXISTS tuition_total_raw,
  DROP COLUMN IF EXISTS tuition_per_term_raw,
  DROP COLUMN IF EXISTS tuition_per_credit_raw,
  DROP COLUMN IF EXISTS mandatory_fees_raw,
  DROP COLUMN IF EXISTS travel_cost_raw,
  DROP COLUMN IF EXISTS housing_cost_raw,
  DROP COLUMN IF EXISTS cost_note;

CREATE TRIGGER trg_set_updated_at_site_detail_english_scores
BEFORE UPDATE ON public.site_detail_english_scores
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_set_updated_at_site_detail_prerequisites
BEFORE UPDATE ON public.site_detail_prerequisites
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_cost_items ON public.site_detail_cost_items;
CREATE TRIGGER trg_set_updated_at_site_detail_cost_items
BEFORE UPDATE ON public.site_detail_cost_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
