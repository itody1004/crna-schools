-- CRNA Platform DDL (source-specific public schema)
-- Target DB: Supabase Postgres (session pooler / managed Postgres)
-- PostgreSQL 16+

BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$;

-- =========================
-- public canonical + source tables
-- =========================

CREATE TABLE IF NOT EXISTS public.school_programs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  state TEXT NOT NULL,
  location TEXT NOT NULL,
  school_name TEXT NOT NULL,
  slug TEXT NOT NULL,
  latitude NUMERIC(9,6) NULL CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
  longitude NUMERIC(9,6) NULL CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180)),
  geo_source TEXT NULL,
  geo_confidence TEXT NULL CHECK (
    geo_confidence IS NULL OR geo_confidence IN ('high', 'medium', 'low', 'unknown')
  ),
  geo_query TEXT NULL,
  geo_last_error TEXT NULL,
  geo_updated_at TIMESTAMPTZ NULL,
  crna_lifecycle_status TEXT NOT NULL DEFAULT 'active'
    CHECK (crna_lifecycle_status IN ('active', 'inactive', 'closing_announced')),
  status_reason TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_school_programs_identity UNIQUE (state, location, school_name),
  CONSTRAINT uq_school_programs_slug UNIQUE (slug)
);

CREATE INDEX IF NOT EXISTS idx_school_programs_state
ON public.school_programs (state);

CREATE INDEX IF NOT EXISTS idx_school_programs_lifecycle_status
ON public.school_programs (crna_lifecycle_status);

CREATE TABLE IF NOT EXISTS public.school_search_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL UNIQUE REFERENCES public.school_programs(id) ON DELETE CASCADE,
  school_search_id TEXT NOT NULL UNIQUE,
  program_name_raw TEXT NOT NULL,
  program_name_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  city_raw TEXT NOT NULL DEFAULT '',
  detail_url TEXT NOT NULL,
  source_url TEXT NOT NULL,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_school_search_current_norm_state
ON public.school_search_current (program_name_norm, state_code);

CREATE TABLE IF NOT EXISTS public.school_search_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  school_search_current_id UUID NOT NULL REFERENCES public.school_search_current(id) ON DELETE CASCADE,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_school_search_snapshots_hash UNIQUE (school_search_current_id, payload_hash)
);

CREATE INDEX IF NOT EXISTS idx_school_search_snapshots_current_id
ON public.school_search_snapshots (school_search_current_id);

CREATE TABLE IF NOT EXISTS public.coa_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NULL REFERENCES public.school_programs(id) ON DELETE SET NULL,
  coa_program_name_raw TEXT NOT NULL,
  coa_program_name_norm TEXT NOT NULL UNIQUE,
  source_url TEXT NOT NULL,
  decision_pdf_url TEXT NULL,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  match_method TEXT NULL CHECK (match_method IS NULL OR match_method IN ('bootstrap', 'auto_exact', 'auto_fuzzy', 'manual')),
  confidence NUMERIC(4,3) NULL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  manual_locked BOOLEAN NOT NULL DEFAULT FALSE,
  note TEXT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_coa_current_program_id
ON public.coa_current (program_id)
WHERE program_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS public.coa_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  coa_current_id UUID NOT NULL REFERENCES public.coa_current(id) ON DELETE CASCADE,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_coa_snapshots_hash UNIQUE (coa_current_id, payload_hash)
);

CREATE INDEX IF NOT EXISTS idx_coa_snapshots_current_id
ON public.coa_snapshots (coa_current_id);

CREATE TABLE IF NOT EXISTS public.program_aliases (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  source_system TEXT NOT NULL CHECK (source_system IN ('school_search', 'coa', 'manual', 'site_data')),
  alias_raw TEXT NOT NULL,
  alias_norm TEXT NOT NULL,
  alias_type TEXT NOT NULL CHECK (alias_type IN ('official', 'historical', 'manual', 'brand_rename')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_program_aliases_program_source_norm UNIQUE (program_id, source_system, alias_norm)
);

CREATE INDEX IF NOT EXISTS idx_program_aliases_norm
ON public.program_aliases (alias_norm);

CREATE INDEX IF NOT EXISTS idx_program_aliases_program_id
ON public.program_aliases (program_id);

CREATE TABLE IF NOT EXISTS public.site_data_pages_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_url TEXT NOT NULL,
  page_type TEXT NOT NULL CHECK (
    page_type IN ('main_program', 'admissions', 'apply', 'tuition', 'curriculum', 'faq', 'outcomes', 'clinical', 'faculty', 'other')
  ),
  is_seed BOOLEAN NOT NULL DEFAULT FALSE,
  discovered_from_page_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  discovery_method TEXT NOT NULL DEFAULT 'seed',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  fetch_status TEXT NOT NULL DEFAULT 'queued' CHECK (
    fetch_status IN ('queued', 'fetched', 'failed', 'ignored')
  ),
  title TEXT NULL,
  http_status INTEGER NULL,
  content_type TEXT NULL,
  fetch_method TEXT NULL CHECK (
    fetch_method IS NULL OR fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  crawl_note TEXT NULL,
  html_hash TEXT NULL,
  text_hash TEXT NULL,
  source_file_path TEXT NULL,
  source_file_url TEXT NULL,
  source_file_sha256 TEXT NULL,
  raw_html TEXT NULL,
  normalized_text TEXT NULL,
  page_meta_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  fetched_at TIMESTAMPTZ NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_data_pages_current_program_page_url UNIQUE (program_id, page_url)
);

CREATE INDEX IF NOT EXISTS idx_site_data_pages_current_program_id
ON public.site_data_pages_current (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_pages_current_page_type
ON public.site_data_pages_current (page_type);

CREATE INDEX IF NOT EXISTS idx_site_data_pages_current_fetch_status
ON public.site_data_pages_current (fetch_status);

CREATE TABLE IF NOT EXISTS public.site_data_page_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  page_current_id UUID NOT NULL REFERENCES public.site_data_pages_current(id) ON DELETE CASCADE,
  page_url TEXT NOT NULL,
  http_status INTEGER NULL,
  fetch_method TEXT NULL CHECK (
    fetch_method IS NULL OR fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  crawl_note TEXT NULL,
  html_hash TEXT NULL,
  text_hash TEXT NULL,
  source_file_path TEXT NULL,
  source_file_url TEXT NULL,
  source_file_sha256 TEXT NULL,
  raw_html TEXT NULL,
  normalized_text TEXT NULL,
  page_meta_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_data_page_snapshots_hash UNIQUE (page_current_id, html_hash, text_hash)
);

CREATE INDEX IF NOT EXISTS idx_site_data_page_snapshots_current_id
ON public.site_data_page_snapshots (page_current_id);

CREATE TABLE IF NOT EXISTS public.site_data_programs (
  program_id UUID PRIMARY KEY REFERENCES public.school_programs(id) ON DELETE CASCADE,
  program_name TEXT NOT NULL,
  site_followup_status TEXT NOT NULL DEFAULT 'ready' CHECK (
    site_followup_status IN ('ready', 'needs_browser', 'parse_failed', 'json_only', 'needs_followup')
  ),
  application_open DATE NULL,
  application_open_note TEXT NULL,
  final_deadline DATE NULL,
  final_deadline_note TEXT NULL,
  closure_effective_date DATE NULL,
  interview_start_date DATE NULL,
  interview_end_date DATE NULL,
  interview_note TEXT NULL,
  cohort_start_date DATE NULL,
  cohort_start_term TEXT NULL,
  cohort_start_note TEXT NULL,
  gpa_min NUMERIC(4,2) NULL,
  science_gpa_min NUMERIC(4,2) NULL,
  has_prerequisite_coursework BOOLEAN NULL,
  prerequisite_policy_note TEXT NULL,
  english_requirement TEXT NULL CHECK (
    english_requirement IN ('required', 'preferred', 'conditional', 'not_required', 'unknown')
  ),
  gre_requirement TEXT NULL CHECK (
    gre_requirement IN ('required', 'preferred', 'conditional', 'not_required', 'unknown')
  ),
  gre_min_total NUMERIC(6,2) NULL,
  gre_min_verbal NUMERIC(6,2) NULL,
  gre_min_quantitative NUMERIC(6,2) NULL,
  gre_min_writing NUMERIC(4,2) NULL,
  gre_valid_within_years SMALLINT NULL,
  gre_requirement_note TEXT NULL,
  icu_years_min NUMERIC(4,2) NULL,
  icu_requirement_note TEXT NULL,
  shadowing_requirement TEXT NULL CHECK (
    shadowing_requirement IN ('required', 'preferred', 'conditional', 'unknown')
  ),
  shadowing_hours NUMERIC(6,2) NULL,
  shadowing_note TEXT NULL,
  recommendation_count SMALLINT NULL,
  recommendation_note TEXT NULL,
  rn_license_note TEXT NULL,
  essay_note TEXT NULL,
  resume_cv_note TEXT NULL,
  credits NUMERIC(6,2) NULL,
  duration_months SMALLINT NULL,
  cost_structure TEXT NULL CHECK (
    cost_structure IN ('total_program', 'rate_only')
  ),
  total_cost NUMERIC(12,2) NULL,
  total_cost_note TEXT NULL,
  class_size_min SMALLINT NULL,
  class_size_max SMALLINT NULL,
  attrition_rate NUMERIC(5,2) NULL,
  employment_rate NUMERIC(5,2) NULL,
  nce_first_time_pass_rate NUMERIC(5,2) NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION public.set_site_data_program_name()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  SELECT sp.school_name
  INTO NEW.program_name
  FROM public.school_programs sp
  WHERE sp.id = NEW.program_id;

  IF NEW.program_name IS NULL THEN
    RAISE EXCEPTION 'Missing school_programs row for program_id %', NEW.program_id;
  END IF;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_set_site_data_program_name
ON public.site_data_programs;

CREATE TRIGGER trg_set_site_data_program_name
BEFORE INSERT OR UPDATE
ON public.site_data_programs
FOR EACH ROW
EXECUTE FUNCTION public.set_site_data_program_name();

CREATE OR REPLACE FUNCTION public.sync_site_data_program_name_from_school_programs()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  UPDATE public.site_data_programs
  SET program_name = NEW.school_name
  WHERE program_id = NEW.id;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_sync_site_data_program_name_from_school_programs
ON public.school_programs;

CREATE TRIGGER trg_sync_site_data_program_name_from_school_programs
AFTER UPDATE OF school_name
ON public.school_programs
FOR EACH ROW
EXECUTE FUNCTION public.sync_site_data_program_name_from_school_programs();

CREATE TABLE IF NOT EXISTS public.site_detail_english_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  exam_key TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT 'application' CHECK (
    stage IN ('application', 'interview', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  ),
  applies_to TEXT NULL,
  overall_score_text TEXT NULL,
  overall_score_numeric NUMERIC(8,2) NULL,
  speaking_score_text TEXT NULL,
  speaking_score_numeric NUMERIC(8,2) NULL,
  writing_score_text TEXT NULL,
  writing_score_numeric NUMERIC(8,2) NULL,
  reading_score_text TEXT NULL,
  reading_score_numeric NUMERIC(8,2) NULL,
  listening_score_text TEXT NULL,
  listening_score_numeric NUMERIC(8,2) NULL,
  note TEXT NULL,
  waiver_note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_detail_english_scores_program_exam_source
    UNIQUE NULLS NOT DISTINCT (program_id, exam_key, applies_to, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_detail_english_scores_program_id
ON public.site_detail_english_scores (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_english_scores_exam_key
ON public.site_detail_english_scores (exam_key);

CREATE TABLE IF NOT EXISTS public.site_detail_certifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  cert_key TEXT NOT NULL CHECK (
    cert_key IN ('bls', 'acls', 'pals', 'ccrn', 'other')
  ),
  requirement_level TEXT NOT NULL DEFAULT 'unknown' CHECK (
    requirement_level IN ('required', 'preferred', 'conditional', 'unknown')
  ),
  stage_raw TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_detail_certifications_program_cert_source
    UNIQUE NULLS NOT DISTINCT (program_id, cert_key, stage_raw, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_detail_certifications_program_id
ON public.site_detail_certifications (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_certifications_cert_key
ON public.site_detail_certifications (cert_key);

CREATE TABLE IF NOT EXISTS public.site_detail_prerequisites (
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
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_program_id
ON public.site_detail_prerequisites (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_page_current_id
ON public.site_detail_prerequisites (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_subject_key
ON public.site_detail_prerequisites (subject_key);

CREATE TABLE IF NOT EXISTS public.site_detail_prerequisites_v2 (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  rule_no SMALLINT NOT NULL CHECK (rule_no >= 1),
  branch_no SMALLINT NOT NULL DEFAULT 1 CHECK (branch_no >= 1),
  row_no SMALLINT NOT NULL DEFAULT 1 CHECK (row_no >= 1),
  subject_key TEXT NULL,
  subject_form TEXT NULL CHECK (
    subject_form IN ('atomic_course', 'combined_course', 'combined_sequence', 'broad_requirement')
  ),
  display_label TEXT NOT NULL,
  tooltip_note TEXT NULL,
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
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT ck_site_detail_prerequisites_v2_subject_presence CHECK (
    subject_key IS NOT NULL OR length(trim(display_label)) > 0
  ),
  CONSTRAINT uq_site_detail_prerequisites_v2_row
    UNIQUE NULLS NOT DISTINCT (program_id, rule_no, branch_no, row_no, subject_key, display_label, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_program_id
ON public.site_detail_prerequisites_v2 (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_page_current_id
ON public.site_detail_prerequisites_v2 (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_subject_key
ON public.site_detail_prerequisites_v2 (subject_key);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_rule_branch
ON public.site_detail_prerequisites_v2 (program_id, rule_no, branch_no, row_no);

CREATE TABLE IF NOT EXISTS public.site_detail_cost_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  item_key TEXT NOT NULL,
  amount_text TEXT NULL,
  amount_numeric NUMERIC(12,2) NULL,
  currency TEXT NULL,
  cadence TEXT NULL,
  residency_scope TEXT NULL,
  delivery_scope TEXT NULL,
  location_scope TEXT NULL,
  track_scope TEXT NULL,
  applies_to TEXT NULL,
  effective_period_text TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_detail_cost_items_source
    UNIQUE NULLS NOT DISTINCT (
      program_id, item_key, amount_text, cadence, residency_scope, delivery_scope, location_scope, track_scope, source_url
    )
);

CREATE INDEX IF NOT EXISTS idx_site_detail_cost_items_program_id
ON public.site_detail_cost_items (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_cost_items_item_key
ON public.site_detail_cost_items (item_key);

CREATE TABLE IF NOT EXISTS public.match_review_queue (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system TEXT NOT NULL CHECK (source_system IN ('school_search', 'coa')),
  source_record_id UUID NOT NULL,
  source_name_raw TEXT NOT NULL,
  source_name_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  candidate_program_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  candidate_scores JSONB NOT NULL DEFAULT '{}'::jsonb,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'rejected')),
  resolution_program_id UUID NULL REFERENCES public.school_programs(id) ON DELETE SET NULL,
  note TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  resolved_at TIMESTAMPTZ NULL,
  CONSTRAINT uq_match_review_queue_source_record UNIQUE (source_system, source_record_id)
);

CREATE INDEX IF NOT EXISTS idx_match_review_queue_status
ON public.match_review_queue (status);

DROP TRIGGER IF EXISTS trg_set_updated_at_school_programs ON public.school_programs;
CREATE TRIGGER trg_set_updated_at_school_programs
BEFORE UPDATE ON public.school_programs
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_school_search_current ON public.school_search_current;
CREATE TRIGGER trg_set_updated_at_school_search_current
BEFORE UPDATE ON public.school_search_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_coa_current ON public.coa_current;
CREATE TRIGGER trg_set_updated_at_coa_current
BEFORE UPDATE ON public.coa_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_program_aliases ON public.program_aliases;
CREATE TRIGGER trg_set_updated_at_program_aliases
BEFORE UPDATE ON public.program_aliases
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_pages_current ON public.site_data_pages_current;
CREATE TRIGGER trg_set_updated_at_site_data_pages_current
BEFORE UPDATE ON public.site_data_pages_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_programs ON public.site_data_programs;
CREATE TRIGGER trg_set_updated_at_site_data_programs
BEFORE UPDATE ON public.site_data_programs
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_english_scores ON public.site_detail_english_scores;
CREATE TRIGGER trg_set_updated_at_site_detail_english_scores
BEFORE UPDATE ON public.site_detail_english_scores
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_certifications ON public.site_detail_certifications;
CREATE TRIGGER trg_set_updated_at_site_detail_certifications
BEFORE UPDATE ON public.site_detail_certifications
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_prerequisites ON public.site_detail_prerequisites;
CREATE TRIGGER trg_set_updated_at_site_detail_prerequisites
BEFORE UPDATE ON public.site_detail_prerequisites
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_prerequisites_v2 ON public.site_detail_prerequisites_v2;
CREATE TRIGGER trg_set_updated_at_site_detail_prerequisites_v2
BEFORE UPDATE ON public.site_detail_prerequisites_v2
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_cost_items ON public.site_detail_cost_items;
CREATE TRIGGER trg_set_updated_at_site_detail_cost_items
BEFORE UPDATE ON public.site_detail_cost_items
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_match_review_queue ON public.match_review_queue;
CREATE TRIGGER trg_set_updated_at_match_review_queue
BEFORE UPDATE ON public.match_review_queue
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
