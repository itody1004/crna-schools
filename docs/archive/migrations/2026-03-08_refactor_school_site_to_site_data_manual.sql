BEGIN;

UPDATE public.program_aliases
SET source_system = 'site_data'
WHERE source_system = 'school_site';

ALTER TABLE public.program_aliases
  DROP CONSTRAINT IF EXISTS program_aliases_source_system_check;

ALTER TABLE public.program_aliases
  ADD CONSTRAINT program_aliases_source_system_check
  CHECK (source_system IN ('school_search', 'coa', 'manual', 'site_data'));

ALTER TABLE IF EXISTS public.school_site_pages_current
  RENAME TO site_data_pages_current;

ALTER TABLE IF EXISTS public.site_data_pages_current
  RENAME CONSTRAINT uq_school_site_pages_current_program_url TO uq_site_data_pages_current_program_url;

ALTER INDEX IF EXISTS idx_school_site_pages_current_program_id
  RENAME TO idx_site_data_pages_current_program_id;

ALTER INDEX IF EXISTS idx_school_site_pages_current_page_type
  RENAME TO idx_site_data_pages_current_page_type;

ALTER INDEX IF EXISTS idx_school_site_pages_current_fetch_status
  RENAME TO idx_site_data_pages_current_fetch_status;

ALTER TABLE IF EXISTS public.school_site_page_snapshots
  RENAME TO site_data_page_snapshots;

ALTER TABLE IF EXISTS public.site_data_page_snapshots
  RENAME CONSTRAINT uq_school_site_page_snapshots_hash TO uq_site_data_page_snapshots_hash;

ALTER INDEX IF EXISTS idx_school_site_page_snapshots_current_id
  RENAME TO idx_site_data_page_snapshots_current_id;

CREATE TABLE IF NOT EXISTS public.site_data_candidates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NOT NULL REFERENCES public.site_data_pages_current(id) ON DELETE CASCADE,
  candidate_group TEXT NOT NULL CHECK (
    candidate_group IN ('application', 'requirement', 'prerequisite', 'cost', 'outcome', 'link', 'other')
  ),
  candidate_key TEXT NOT NULL,
  candidate_value_raw TEXT NULL,
  candidate_value_json JSONB NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  confidence NUMERIC(4,3) NULL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  source_url TEXT NOT NULL,
  review_status TEXT NOT NULL DEFAULT 'unreviewed' CHECK (
    review_status IN ('unreviewed', 'accepted', 'rejected', 'needs_schema')
  ),
  review_note TEXT NULL,
  extracted_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_candidates_program_id
ON public.site_data_candidates (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_candidates_page_current_id
ON public.site_data_candidates (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_data_candidates_group_key
ON public.site_data_candidates (candidate_group, candidate_key);

CREATE INDEX IF NOT EXISTS idx_site_data_candidates_review_status
ON public.site_data_candidates (review_status);

INSERT INTO public.site_data_candidates
  (program_id, page_current_id, candidate_group, candidate_key, candidate_value_raw, candidate_value_json,
   note, evidence_snippet, confidence, source_url, review_status, extracted_at, created_at, updated_at)
SELECT
  program_id,
  page_current_id,
  CASE
    WHEN fact_key IN ('application_open', 'priority_deadline', 'final_deadline', 'interview_period', 'apply_url', 'faq_url', 'curriculum_url', 'tuition_url')
      THEN 'application'
    WHEN fact_key IN ('tuition_total', 'mandatory_fees')
      THEN 'cost'
    WHEN fact_key IN ('gre_required', 'english_required', 'english_min_score', 'gpa_min', 'icu_years_min', 'icu_type_note',
                      'shadowing_required', 'recommendation_count', 'bls_required', 'acls_required', 'pals_required', 'ccrn_required')
      THEN 'requirement'
    WHEN fact_key IN ('nce_first_time_pass_rate', 'attrition_rate', 'employment_rate', 'duration_months', 'credits', 'class_size')
      THEN 'outcome'
    ELSE 'other'
  END AS candidate_group,
  fact_key,
  COALESCE(
    value_text,
    value_number::text,
    value_bool::text,
    value_date::text
  ) AS candidate_value_raw,
  jsonb_strip_nulls(
    jsonb_build_object(
      'value_text', value_text,
      'value_number', value_number,
      'value_bool', value_bool,
      'value_date', value_date,
      'value_json', value_json
    )
  ) AS candidate_value_json,
  note,
  evidence_snippet,
  confidence,
  source_url,
  CASE
    WHEN fact_key IN ('english_required', 'english_min_score', 'icu_years_min', 'icu_type_note',
                      'bls_required', 'acls_required', 'pals_required', 'ccrn_required')
      THEN 'needs_schema'
    ELSE 'unreviewed'
  END AS review_status,
  extracted_at,
  created_at,
  NOW()
FROM public.school_site_facts;

INSERT INTO public.site_data_candidates
  (program_id, page_current_id, candidate_group, candidate_key, candidate_value_raw, candidate_value_json,
   note, evidence_snippet, confidence, source_url, review_status, extracted_at, created_at, updated_at)
SELECT
  program_id,
  page_current_id,
  'prerequisite' AS candidate_group,
  subject_key AS candidate_key,
  COALESCE(note, evidence_snippet) AS candidate_value_raw,
  jsonb_strip_nulls(
    jsonb_build_object(
      'subject_key', subject_key,
      'requirement_level', requirement_level,
      'min_credits', min_credits,
      'min_grade', min_grade,
      'lab_required', lab_required,
      'note', note
    )
  ) AS candidate_value_json,
  note,
  evidence_snippet,
  0.69,
  source_url,
  'unreviewed',
  extracted_at,
  created_at,
  NOW()
FROM public.school_site_prerequisites;

DROP TABLE IF EXISTS public.school_site_facts;
DROP TABLE IF EXISTS public.school_site_prerequisites;

CREATE TABLE IF NOT EXISTS public.site_data_application_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  value_text TEXT NULL,
  value_number NUMERIC(12,2) NULL,
  value_date DATE NULL,
  value_json JSONB NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_application_items_program_id
ON public.site_data_application_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_application_items_item_key
ON public.site_data_application_items (item_key);

CREATE TABLE IF NOT EXISTS public.site_data_requirement_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  requirement_level TEXT NOT NULL DEFAULT 'unknown' CHECK (
    requirement_level IN ('required', 'preferred', 'conditional', 'unknown')
  ),
  stage TEXT NOT NULL DEFAULT 'unknown' CHECK (
    stage IN ('application', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  ),
  value_text TEXT NULL,
  value_number NUMERIC(12,2) NULL,
  value_bool BOOLEAN NULL,
  value_json JSONB NULL,
  unit TEXT NULL,
  applies_to TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_requirement_items_program_id
ON public.site_data_requirement_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_requirement_items_item_key
ON public.site_data_requirement_items (item_key);

CREATE TABLE IF NOT EXISTS public.site_data_prerequisites (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  subject_key TEXT NOT NULL,
  requirement_level TEXT NOT NULL CHECK (
    requirement_level IN ('required', 'recommended', 'optional', 'not_required', 'unknown')
  ),
  min_credits NUMERIC(5,2) NULL,
  min_grade TEXT NULL,
  lab_required BOOLEAN NULL,
  recency_note TEXT NULL,
  equivalency_note TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_prerequisites_program_id
ON public.site_data_prerequisites (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_prerequisites_page_current_id
ON public.site_data_prerequisites (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_data_prerequisites_subject_key
ON public.site_data_prerequisites (subject_key);

CREATE TABLE IF NOT EXISTS public.site_data_cost_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  value_number NUMERIC(12,2) NULL,
  value_text TEXT NULL,
  currency TEXT NULL DEFAULT 'USD',
  cadence TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_cost_items_program_id
ON public.site_data_cost_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_cost_items_item_key
ON public.site_data_cost_items (item_key);

CREATE TABLE IF NOT EXISTS public.site_data_outcome_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  value_number NUMERIC(12,2) NULL,
  value_bool BOOLEAN NULL,
  value_text TEXT NULL,
  unit TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_outcome_items_program_id
ON public.site_data_outcome_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_outcome_items_item_key
ON public.site_data_outcome_items (item_key);

CREATE TABLE IF NOT EXISTS public.site_data_schema_gaps (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NULL REFERENCES public.school_programs(id) ON DELETE SET NULL,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  proposed_table TEXT NOT NULL,
  proposed_key TEXT NOT NULL,
  reason TEXT NOT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'accepted', 'rejected')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_data_schema_gaps_open UNIQUE NULLS NOT DISTINCT (program_id, page_current_id, proposed_table, proposed_key, reason)
);

CREATE INDEX IF NOT EXISTS idx_site_data_schema_gaps_status
ON public.site_data_schema_gaps (status);

DROP TRIGGER IF EXISTS trg_set_updated_at_school_site_pages_current ON public.site_data_pages_current;
DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_pages_current ON public.site_data_pages_current;
CREATE TRIGGER trg_set_updated_at_site_data_pages_current
BEFORE UPDATE ON public.site_data_pages_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_candidates ON public.site_data_candidates;
CREATE TRIGGER trg_set_updated_at_site_data_candidates
BEFORE UPDATE ON public.site_data_candidates
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_application_items ON public.site_data_application_items;
CREATE TRIGGER trg_set_updated_at_site_data_application_items
BEFORE UPDATE ON public.site_data_application_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_requirement_items ON public.site_data_requirement_items;
CREATE TRIGGER trg_set_updated_at_site_data_requirement_items
BEFORE UPDATE ON public.site_data_requirement_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_prerequisites ON public.site_data_prerequisites;
CREATE TRIGGER trg_set_updated_at_site_data_prerequisites
BEFORE UPDATE ON public.site_data_prerequisites
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_cost_items ON public.site_data_cost_items;
CREATE TRIGGER trg_set_updated_at_site_data_cost_items
BEFORE UPDATE ON public.site_data_cost_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_outcome_items ON public.site_data_outcome_items;
CREATE TRIGGER trg_set_updated_at_site_data_outcome_items
BEFORE UPDATE ON public.site_data_outcome_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_schema_gaps ON public.site_data_schema_gaps;
CREATE TRIGGER trg_set_updated_at_site_data_schema_gaps
BEFORE UPDATE ON public.site_data_schema_gaps
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
