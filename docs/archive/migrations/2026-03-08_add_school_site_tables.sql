BEGIN;

CREATE TABLE IF NOT EXISTS public.school_site_pages_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_url TEXT NOT NULL,
  page_type TEXT NOT NULL CHECK (
    page_type IN ('main_program', 'admissions', 'apply', 'tuition', 'curriculum', 'faq', 'outcomes', 'clinical', 'faculty', 'other')
  ),
  is_seed BOOLEAN NOT NULL DEFAULT FALSE,
  discovered_from_page_id UUID NULL REFERENCES public.school_site_pages_current(id) ON DELETE SET NULL,
  discovery_method TEXT NOT NULL DEFAULT 'seed',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  fetch_status TEXT NOT NULL DEFAULT 'queued' CHECK (
    fetch_status IN ('queued', 'fetched', 'failed', 'ignored')
  ),
  title TEXT NULL,
  http_status INTEGER NULL,
  content_type TEXT NULL,
  html_hash TEXT NULL,
  text_hash TEXT NULL,
  raw_html TEXT NULL,
  normalized_text TEXT NULL,
  page_meta_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  fetched_at TIMESTAMPTZ NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_school_site_pages_current_program_url UNIQUE (program_id, page_url)
);

CREATE INDEX IF NOT EXISTS idx_school_site_pages_current_program_id
ON public.school_site_pages_current (program_id);

CREATE INDEX IF NOT EXISTS idx_school_site_pages_current_page_type
ON public.school_site_pages_current (page_type);

CREATE INDEX IF NOT EXISTS idx_school_site_pages_current_fetch_status
ON public.school_site_pages_current (fetch_status);

CREATE TABLE IF NOT EXISTS public.school_site_page_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  page_current_id UUID NOT NULL REFERENCES public.school_site_pages_current(id) ON DELETE CASCADE,
  page_url TEXT NOT NULL,
  http_status INTEGER NULL,
  html_hash TEXT NULL,
  text_hash TEXT NULL,
  raw_html TEXT NULL,
  normalized_text TEXT NULL,
  page_meta_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_school_site_page_snapshots_hash UNIQUE (page_current_id, html_hash, text_hash)
);

CREATE INDEX IF NOT EXISTS idx_school_site_page_snapshots_current_id
ON public.school_site_page_snapshots (page_current_id);

CREATE TABLE IF NOT EXISTS public.school_site_facts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NOT NULL REFERENCES public.school_site_pages_current(id) ON DELETE CASCADE,
  fact_key TEXT NOT NULL,
  value_text TEXT NULL,
  value_number NUMERIC(12,2) NULL,
  value_bool BOOLEAN NULL,
  value_date DATE NULL,
  value_json JSONB NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  confidence NUMERIC(4,3) NULL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  source_url TEXT NOT NULL,
  extracted_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_school_site_facts_program_id
ON public.school_site_facts (program_id);

CREATE INDEX IF NOT EXISTS idx_school_site_facts_page_current_id
ON public.school_site_facts (page_current_id);

CREATE INDEX IF NOT EXISTS idx_school_site_facts_fact_key
ON public.school_site_facts (fact_key);

CREATE TABLE IF NOT EXISTS public.school_site_prerequisites (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NOT NULL REFERENCES public.school_site_pages_current(id) ON DELETE CASCADE,
  subject_key TEXT NOT NULL,
  requirement_level TEXT NOT NULL CHECK (
    requirement_level IN ('required', 'recommended', 'optional', 'not_required', 'unknown')
  ),
  min_credits NUMERIC(5,2) NULL,
  min_grade TEXT NULL,
  lab_required BOOLEAN NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  extracted_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_school_site_prerequisites_program_id
ON public.school_site_prerequisites (program_id);

CREATE INDEX IF NOT EXISTS idx_school_site_prerequisites_page_current_id
ON public.school_site_prerequisites (page_current_id);

CREATE INDEX IF NOT EXISTS idx_school_site_prerequisites_subject_key
ON public.school_site_prerequisites (subject_key);

DROP TRIGGER IF EXISTS trg_set_updated_at_school_site_pages_current ON public.school_site_pages_current;
CREATE TRIGGER trg_set_updated_at_school_site_pages_current
BEFORE UPDATE ON public.school_site_pages_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
